import obspython as obs
import socket
import json
import threading
import asyncio
import time
import websockets

# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 RLO4OBS contributors

# Local Rocket League TCP feed and browser-overlay WebSocket endpoints.
RL_IP = "127.0.0.1"
RL_PORT = 49123
WS_PORT = 49126

connected_clients = {}
client_lock = threading.Lock()
loop = None
last_send_time = 0
shutdown_event = threading.Event()
MAX_PENDING_WS_MESSAGES = 16


def script_description():
    """Describe this bridge in OBS's script settings."""
    return "RL-Stats-Bridge"


# Give each overlay client a bounded queue so slow clients do not block the TCP reader.
async def ws_handler(websocket):
    send_queue = asyncio.Queue(maxsize=MAX_PENDING_WS_MESSAGES)
    with client_lock:
        connected_clients[websocket] = send_queue
    print("[RL-Bridge] WebSocket client connected")

    async def send_messages():
        while True:
            message = await send_queue.get()
            try:
                await websocket.send(message)
            except Exception as e:
                print(f"[RL-Bridge] Failed to send to WebSocket: {e}")
                return
            finally:
                send_queue.task_done()

    sender_task = asyncio.create_task(send_messages())
    try:
        async for message in websocket:
            pass
    except Exception as e:
        print(f"[RL-Bridge] WebSocket error: {e}")
    finally:
        sender_task.cancel()
        with client_lock:
            connected_clients.pop(websocket, None)
        print("[RL-Bridge] WebSocket client disconnected")


# Keep the local WebSocket server alive until OBS unloads the script.
async def start_ws_server():
    async with websockets.serve(
        ws_handler,
        "127.0.0.1",
        WS_PORT,
        reuse_address=True,
    ):
        while not shutdown_event.is_set():
            await asyncio.sleep(0.1)


# Run the WebSocket server on its own asyncio event loop.
def run_async_loop(async_loop):
    asyncio.set_event_loop(async_loop)
    try:
        async_loop.run_until_complete(start_ws_server())
    except RuntimeError as e:
        if "Event loop stopped before Future completed" not in str(e):
            raise


# Extract complete, balanced JSON objects from arbitrary TCP chunks while preserving
# incomplete trailing data for the next read.
def extract_json_messages(buffer):
    messages = []
    cursor = 0
    n = len(buffer)

    while cursor < n:
        while cursor < n and buffer[cursor:cursor + 1] in b' \t\r\n':
            cursor += 1
        if cursor >= n:
            break
        if buffer[cursor:cursor + 1] != b'{':
            cursor += 1
            continue

        depth = 0
        in_string = False
        escaped = False
        start = cursor
        found = False

        for idx in range(cursor, n):
            ch = buffer[idx:idx + 1]
            if in_string:
                # Braces inside JSON strings do not affect object depth; honor escapes.
                if escaped:
                    escaped = False
                elif ch == b'\\':
                    escaped = True
                elif ch == b'"':
                    in_string = False
                continue

            if ch == b'"':
                in_string = True
            elif ch == b'{':
                depth += 1
            elif ch == b'}':
                depth -= 1
                if depth == 0:
                    messages.append(
                        bytes(buffer[start:idx + 1]).decode(
                            'utf-8',
                            errors='ignore',
                        )
                    )
                    cursor = idx + 1
                    found = True
                    break

        if not found:
            if isinstance(buffer, bytearray):
                del buffer[:start]
            else:
                buffer = buffer[start:]
            return messages, buffer

    if isinstance(buffer, bytearray):
        del buffer[:cursor]
    else:
        buffer = buffer[cursor:]
    return messages, buffer


# Schedule packets for the matching client's queue without blocking the TCP thread.
def enqueue_ws_packet(websocket, raw_packet):
    with client_lock:
        send_queue = connected_clients.get(websocket)
    if send_queue is None:
        return
    try:
        send_queue.put_nowait(raw_packet)
    except asyncio.QueueFull:
        pass


# Maintain the Rocket League TCP connection and forward event packets at a capped rate.
def rl_tcp_listener():
    global loop, last_send_time
    while not shutdown_event.is_set():
        s = None
        buffer = bytearray()
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            s.settimeout(2.0)
            s.connect((RL_IP, RL_PORT))
            print("[RL-Bridge] Successfully connected to Rocket League via TCP")

            while not shutdown_event.is_set():
                try:
                    chunk = s.recv(4096)
                except socket.timeout:
                    continue

                if not chunk:
                    break

                buffer.extend(chunk)
                messages, buffer = extract_json_messages(buffer)
                for raw_packet in messages:
                    raw_packet = raw_packet.strip()
                    if not raw_packet:
                        continue

                    if '"Event"' in raw_packet and '"Data"' in raw_packet:
                        try:
                            now = time.monotonic()
                            if now - last_send_time >= 0.033:
                                last_send_time = now
                                active_loop = loop
                                if active_loop is not None:
                                    with client_lock:
                                        clients = list(connected_clients)
                                    if clients:
                                        for ws in clients:
                                            active_loop.call_soon_threadsafe(
                                                enqueue_ws_packet,
                                                ws,
                                                raw_packet,
                                            )
                        except Exception:
                            pass
        except Exception as e:
            if not shutdown_event.is_set():
                print(f"[RL-Bridge] TCP connection lost or error: {e}")
        finally:
            if s:
                s.close()
        shutdown_event.wait(2.0)


# OBS starts the networking workers when the script is loaded.
def script_load(settings):
    global loop
    shutdown_event.clear()
    loop = asyncio.new_event_loop()
    threading.Thread(
        target=run_async_loop,
        args=(loop,),
        daemon=True,
    ).start()
    threading.Thread(target=rl_tcp_listener, daemon=True).start()


# Stop both workers cleanly when OBS unloads the script.
def script_unload():
    global loop
    shutdown_event.set()
    if loop is not None:
        try:
            loop.call_soon_threadsafe(loop.stop)
        except Exception:
            pass
        loop = None
