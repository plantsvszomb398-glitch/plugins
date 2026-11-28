# Steam Studio Library Hub (Millennium plugin)

A Steam-embedded Store search panel inspired by the layout of game-library plugins.

## Features
- Search the live Steam Store catalog.
- Display game names, thumbnails, and AppIDs.
- Check the Steam Store app-details response before opening the install flow.
- For verified free-to-play titles, open Steam's normal `steam://install/<appid>` flow.
- For paid titles or uncertain results, open the official Store page.

This plugin does not grant ownership, provide paid game files, bypass Steam licensing, or unlock paid DLC. Steam remains responsible for entitlement checks and downloads.

## Build
1. Install Millennium for the Steam desktop client.
2. Install Bun (or use the package manager supported by your Millennium Starlight setup).
3. Open this directory in PowerShell.
4. Run:
   `bun install`
   `bun run build`
5. The Starlight compiler uses `output_path = "auto"` to install the plugin into Millennium.
6. Enable **Steam Studio Library Hub** in Steam > Millennium > Plugins, then reload Steam's UI.

If the compiler reports a missing Millennium toolchain, follow the current Starlight quick-start guide: https://docs.steambrew.app/plugins/quick-start
