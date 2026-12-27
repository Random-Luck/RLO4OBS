# RLO4OBS

RLO4OBS is an OBS overlay for Rocket League. It reads live match data from Rocket League, forwards it through a local WebSocket bridge, and displays the HUD in an OBS Browser Source.

## Features

- Split blue and orange team leaderboards
- Configurable player columns and column order
- Own-player goals, assists, saves, shots, demos, touches, and car touches
- Speed and boost display
- Configurable team colors
- Small, medium, and large own-player statistics
- Automatic reconnect and match-inactivity handling

## Screenshots

### Live Overlay

<img src="assets/screenshots/overlay-main.png" alt="RLO4OBS live overlay" width="640">

### Settings Menu

<img src="assets/screenshots/overlay-settings.png" alt="RLO4OBS settings menu" width="640">

## Project Files

- `rlo4obs_logic.py` - active OBS Python bridge for Rocket League and the overlay
- `overlay.html` - OBS Browser Source overlay and settings interface
- `rl_overlay_tunnel.py` - legacy tunnel implementation, retained for reference

## Requirements

- Windows
- OBS Studio
- Rocket League
- Python 3.9 or newer
- The Python `websockets` package

## Installation

1. Install OBS Studio.
2. Install Python 3.9 or newer and enable Python on the OBS **Tools > Scripts** page.
3. Install the required Python package:

   ```powershell
   py -m pip install websockets
   ```

4. Copy the `RLO4OBS` folder to:

   ```text
   C:\Program Files\obs-studio\obs-plugins\RLO4OBS
   ```

5. In OBS, open **Tools > Scripts**.
6. Select the Python version used for package installation.
7. Add `rlo4obs_logic.py` in the Scripts window.
8. Add a new **Browser** source in OBS.
9. Set the browser source URL to:

   ```text
   file:///C:/Program%20Files/obs-studio/obs-plugins/RLO4OBS/overlay.html
   ```

10. Set the browser source width and height to match the overlay area, for example `1920x1080`.
11. Start Rocket League and a match.

The bridge uses these local ports:

- Rocket League TCP data: `127.0.0.1:49123`
- Overlay WebSocket: `127.0.0.1:49126`

## Rocket League Settings

RLO4OBS uses Rocket League's local Stats API. No overlay data is sent to an external server.

RLO4OBS expects the Stats API to run on TCP port `49123`. The standard configuration is:

```ini
[TAGame.MatchStatsExporter_TA]
Port=49123
PacketSendRate=30
```

Create or edit this file:

```text
C:\Users\<USERNAME>\Documents\My Games\Rocket League\TAGame\Config\TAStatsAPI.ini
```

After changing or creating the file, fully close and restart Rocket League.

The configuration can also be created automatically with the community Python package `rlstatsapi`:

```powershell
py -m pip install rlstatsapi
py -c "from rlstatsapi import configure_stats_api; configure_stats_api(enabled=True, port=49123, packet_send_rate=30)"
```

Restart Rocket League after running the command.

Additional requirements:

- Keep Rocket League and OBS running on the same Windows computer.
- Start an online or offline match, exhibition, training session, or replay that provides match-player data.
- The match must be active for live players and statistics to appear. The overlay is hidden in the main menu and during inactive match phases.
- Open **Rocket League > Settings > Interface** and enable player name display if you want to verify the exact own-player name in the scoreboard.
- Do not expose ports `49123` or `49126` to the internet. Both ports are intended for local connections only.

## Usage

### Open and Close Settings

Click anywhere outside the settings menu to open or close it.

### Team and Match Options

Use the switches to show or hide:

- Blue team leaderboard
- Orange team leaderboard
- Boost circle
- Boost number
- Speed
- Own-player statistics
- Connection debug log

### Team Colors

Choose a team color with the color picker or enter a hexadecimal value.

### Own-Player Name

Enter the exact in-game player name. The overlay uses this name to identify the own player. If it does not match, the first player in the match data is used as a fallback.

### Own-Player Statistic Size

Select **Small**, **Medium**, or **Large** for the lower own-player statistics panel.

### Leaderboard Columns

Use the checkboxes to show or hide leaderboard columns. The player-name column is always visible and cannot be moved.

Use the arrow buttons to change the order of the remaining columns. Column values and header icons update with the same order.

Click **Save** to store the settings in the Browser Source. The settings menu closes automatically.

## Troubleshooting

### No live data appears

- Make sure Rocket League is running.
- Make sure you are in an active match.
- Reload the Browser Source.
- Check OBS Script logs for connection errors.
- Confirm that TCP port `49123` and WebSocket port `49126` are available.
- Make sure `rlo4obs_logic.py` is active in **Tools > Scripts**.

### Own player is identified incorrectly

- Enter the exact Rocket League player name in **Own Player** settings.
- Reload or reopen the Browser Source after changing the name.

### Python dependency is missing

Install the package from a terminal using the same Python installation selected in OBS:

```powershell
py -m pip install websockets
```

Restart OBS after installation.

## License

RLO4OBS is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version.

RLO4OBS is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the [GNU General Public License v3](LICENSE) for the full license text.
