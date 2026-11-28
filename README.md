# Steam Studio

A Windows desktop utility for customizing the Steam client and managing local plugins.

## Appearance features
- Set static image wallpapers (PNG, JPG, WEBP, BMP).
- Use animated GIF wallpapers.
- Use looping MP4 and WEBM video wallpapers.
- Choose separate colors for the page background, panels, cards, game tiles, main and secondary text, headers, buttons, button text, button hover, links, sliders, borders, hover highlights, and scrollbars.
- Save appearance settings locally in `steam_studio.json`.
- Apply appearance CSS to the Steam pages exposed by Chromium remote debugging.

## Setup
1. Install Python 3.10 or newer.
2. Run `install.bat`.
3. In Steam Studio, open **Steam Setup** and create the debugging launcher.
4. Start Steam using **Start Steam with Studio Debugging.bat**.
5. Open Steam Studio, choose a wallpaper and colors, then click **Apply to Steam**.

The Steam client must expose its CEF debugging endpoint on port 8080. Some Steam UI panels use their own styling and may need a UI reload before all changes appear.

## Plugins
Plugins live under `plugins/`. Each plugin has a `plugin.json` manifest and a `plugin.py` module.

## Notes
Steam Studio changes the local Steam client appearance only. It does not grant ownership of games or add paid licenses to a Steam account. Animated GIFs animate as browser backgrounds; MP4 and WEBM files are played as muted, looping video backgrounds.
