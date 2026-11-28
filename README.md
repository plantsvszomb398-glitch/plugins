# Steam Studio

A Windows desktop utility for customizing the Steam client and managing local plugins.

## Appearance
- Static PNG, JPG, WEBP and BMP wallpapers.
- Animated GIF wallpapers and looping MP4 / WEBM video backgrounds.
- Individual colors for Steam text, panels, cards, tiles, buttons, links, navigation, tooltips, notifications, badges, borders, progress bars, inputs, overlays and more.
- UI scale, panel opacity, wallpaper dimming and blur, corner radius, saturation, font selection and compact layout.
- Settings saved locally in `steam_studio.json`.

## GOD MODE
- One-click Cyberpunk, OLED Black, Arctic, Emerald, Sunset and Classic Steam presets.
- Toggle visibility of selected Steam page sections.
- Animated page entrance effect.
- Live custom CSS editor.
- Per-game CSS rules selected by Steam App ID.
- Add a custom shortcut link inside Steam.
- Export and import theme settings as JSON.
- Back up and restore the Steam `config` folder.

## Setup
1. Install Python 3.10 or newer.
2. Run `install.bat` or `one_click_install.bat`.
3. In Steam Studio, open **Steam Setup** and create the debugging launcher.
4. Start Steam using **Start Steam with Studio Debugging.bat**.
5. Open Steam Studio and apply a preset or customize the Appearance / GOD MODE tabs.

Steam must expose its Chromium remote debugging endpoint on port 8080. Some Steam pages use independent web views or changing CSS class names; a customization may need selector adjustments after a Steam update. Custom CSS and per-game CSS are advanced options and are applied to matching debug targets.

## Plugins
Plugins live under `plugins/`. Each plugin has a `plugin.json` manifest and a `plugin.py` module.

## Notes
Steam Studio changes the local Steam client appearance and local presentation only. It does not grant game ownership, bypass purchases, or add paid licenses to a Steam account. GIFs animate as browser backgrounds; MP4 and WEBM files are played as muted, looping video backgrounds. Theme exports do not bundle wallpaper media; transfer the wallpaper file separately.
