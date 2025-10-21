# Changelog

All notable changes to Damascus will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2025-10-21

### Added
- **System tray integration** using trayer library
  - Tray icon in system notification area
  - Left-click to toggle window visibility
  - Right-click context menu with quick actions
  - Hide to tray when closing main window
  - Graceful fallback when tray not available

### Fixed
- Icon installation in .deb package for GNOME Software
  - Now installs PNG icons at all required sizes (48x48, 64x64, 128x128, 256x256, scalable)
  - Fixed icon theme integration for proper display in app stores
  - Removed broken screenshot URL from AppStream metadata

### Changed
- Window close button now hides to tray instead of closing when tray is available
- Improved Makefile icon installation process

## [1.0.0] - 2025-10-20

### Added
- Initial release of Damascus wallpaper manager
- Multiple wallpaper sources:
  - Astronomy Picture of the Day (APOD)
  - Bing Daily Wallpaper
  - Google Earth View
  - Unsplash
  - Wallhaven
  - Local Slideshow
  - None (disable wallpaper changes)
- Automatic wallpaper changing at configurable intervals
- Manual wallpaper refresh
- Wallpaper preview before applying
- GTK4/Libadwaita modern UI
- PyInstaller-based .deb packaging
- Automated build system with Makefile
