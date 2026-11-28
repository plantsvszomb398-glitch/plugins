# Steam Studio

A Windows desktop utility for customizing the Steam client and managing local plugins.

## Features
- Choose a background image and accent color.
- Apply CSS to the Steam client through its Chromium remote-debugging endpoint.
- Import local plugins from folders containing `plugin.json` and `plugin.py`.
- Configure Steam's CEF debugging launch options.
- Includes the Game Library Copier plugin.

## Setup
1. Install Python 3.10 or newer.
2. Run `install.bat`.
3. Launch Steam with the CEF debugging option from the Steam Setup tab.
4. Open Steam Studio and use **Apply to Steam**.

Install dependencies with `python -m pip install -r requirements.txt`.

## Plugins
Plugins live under `plugins/`. Each plugin has a `plugin.json` manifest and a `plugin.py` module. See `plugins/game_library_copier/` for an example.

## Notes
Steam Studio modifies the local Steam client appearance only. It does not grant ownership of games or add paid licenses to a Steam account. The copier can copy a local game folder and register it as a non-Steam shortcut.
