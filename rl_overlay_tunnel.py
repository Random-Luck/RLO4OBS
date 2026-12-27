import obspython as obs
import socket
import threading
import hashlib
import base64
import time

# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 RLO4OBS contributors

RL_PORT = 49123
WS_PORT = 49125
connected_clients = []

def script_description():
    return "RL Tunnel: Schiebt Daten von RL (49123) sauber zum Browser (49125)."

def broadcast(msg):
    global connected_clients
    payload = msg.encode('utf-8')
    header = bytearray([129])
    if len(payload) <= 125:
        header.append(len(payload))
    elif len(payload) <= 65535:
        header.append(126)
        header.extend(len(payload).to_bytes(2, byteorder='big'))
    frame = bytes(header) + payload
    
    for i in range(len(connected_clients) - 1, -1, -1):
        try: connected_clients[i].sendall(frame)
        except: connected_clients.pop(i)

def rl_listener():
    while True:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.connect(('127.0.0.1', RL_PORT))
            buffer = ""
            while True:
                chunk = s.recv(8192).decode('utf-8', errors='ignore')
                if not chunk: break
                buffer += chunk
                while "}{" in buffer:
                    packet, buffer = buffer.split("}{", 1)
                    broadcast(packet + "}")
                if buffer.startswith("{") and buffer.endswith("}"):
                    broadcast(buffer)
                    buffer = ""
        except: pass
        time.sleep(2)

def ws_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(('127.0.0.1', WS_PORT))
    server.listen(5)
    while True:
        sock, _ = server.accept()
        req = sock.recv(2048).decode('utf-8', errors='ignore')
        if "Sec-WebSocket-Key" in req:
            key = [l.split(": ")[1].strip() for l in req.split("\r\n") if "sec-websocket-key" in l.lower()][0]
            accept = base64.b64encode(hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5ABDC25D713").encode('utf-8')).digest()).decode('utf-8')
            sock.sendall(f"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: {accept}\r\n\r\n".encode('utf-8'))
            connected_clients.append(sock)

def script_load(settings):
    threading.Thread(target=rl_listener, daemon=True).start()
    threading.Thread(target=ws_server, daemon=True).start()