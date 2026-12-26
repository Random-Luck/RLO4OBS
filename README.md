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

![RLO4OBS live overlay](assets/screenshots/overlay-main.png)

### Settings Menu

![RLO4OBS settings menu](assets/screenshots/overlay-settings.png)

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

No license is currently specified. A license should be added before third-party reuse or redistribution.
