# Changelog

All notable changes to this project will be documented in this file.

## [1.1.0] - 2025-10-21
- Add system tray integration using the `trayer` Python library (hide-to-tray, tray menu, left-click toggles window).
- Close button now hides the main window when the tray is available.
- Fix icon installation in packaging: copy PNG icons for all hicolor sizes so GNOME Software shows the app icon.
- Remove broken screenshot URL from AppStream metainfo.

## [1.0.0] - prior
- Initial packaged release.
