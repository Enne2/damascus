# 🎨 Damascus

**Modern Wallpaper Manager for GNOME Desktop**

Damascus is a beautiful and intuitive wallpaper manager that brings fresh, stunning wallpapers to your GNOME desktop automatically. Choose from multiple curated sources and let Damascus keep your desktop looking amazing. It's a Fork and enhancement of the original [Damask](https://gitlab.gnome.org/subpop/damask) application, rewritten in Python with added features and improvements.

![Damascus Screenshot](screenshots/main_screen.png)

---

## ✨ Features

### 🖼️ Multiple Wallpaper Sources
- **Bing Daily Photos** - Microsoft's daily featured images from around the world
- **NASA APOD** - Astronomy Picture of the Day with breathtaking space imagery
- **Google Earth View** - Stunning satellite imagery of Earth's landscapes
- **Wallhaven** - High-quality community-curated wallpapers
- **Local Slideshow** - Rotate through your personal wallpaper collection

### ⏰ Automatic Rotation
- **Configurable Intervals** - Choose from 30 seconds to 24 hours
- **Smart Refresh** - Automatically updates at your preferred schedule
- **Background Mode** - Runs silently in the background
- **Autostart Support** - Launch automatically on system startup

### 📚 Wallpaper History
- **Recent Wallpapers** - Quick access to previously displayed wallpapers
- **Preview Thumbnails** - Visual carousel of your wallpaper history
- **One-Click Apply** - Click any thumbnail to instantly set it as wallpaper
- **Persistent Storage** - History saved across sessions

### 🎨 Beautiful Interface
- **Native GNOME Design** - Built with Libadwaita for perfect GNOME integration
- **Responsive Layout** - Adapts to different window sizes
- **Dark Mode Support** - Automatically follows your system theme
- **Smooth Animations** - Polished user experience with fluid transitions

---

## 📦 Installation

### Method 1: Debian Package (Recommended)

Download and install the latest `.deb` package:

```bash
# Install the package
sudo dpkg -i damascus_1.0.0-1_all.deb

# Fix dependencies if needed
sudo apt-get install -f
```

### Method 2: From Source

#### Prerequisites

```bash
sudo apt install \
    python3-gi \
    gir1.2-gtk-4.0 \
    gir1.2-adw-1 \
    gir1.2-gdkpixbuf-2.0 \
    python3-requests
```

#### Build & Install

```bash
# Clone repository
git clone https://github.com/Enne2/damascus.git
cd damascus

# Run directly
python3 damascus.py

# Or build package
dpkg-buildpackage -us -uc -b
sudo dpkg -i ../damascus_*.deb
```

---

## 🚀 Usage

### Launch Application

```bash
# From terminal
damascus

# Or from Applications menu
Applications → Utilities → Damascus
```

### Quick Start Guide

1. **Select Source**
   - Open Damascus
   - Choose a wallpaper source from the dropdown menu
   - The current wallpaper will be displayed

2. **Refresh Wallpaper**
   - Click the refresh button (🔄) to fetch a new wallpaper
   - Preview the wallpaper before applying

3. **Apply Wallpaper**
   - Click "✓" button to set current wallpaper as desktop background
   - Or click any thumbnail in history to apply it directly

4. **Configure Auto-Refresh**
   - Open menu (☰) → Preferences
   - Set your preferred refresh interval
   - Enable "Auto-refresh wallpaper"
   - Optionally enable "Run in background" and "Autostart"

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl + R` | Refresh wallpaper |
| `Ctrl + ,` | Open Preferences |
| `Ctrl + Q` | Quit application |

---

## ⚙️ Configuration

### Settings Location

Damascus stores settings using GSettings:
- **Schema**: `net.enne2.damascus`
- **Path**: `/net/enne2/damascus/`

### Available Settings

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `active-source` | string | "none" | Currently selected wallpaper source |
| `enable-automatic-refresh` | boolean | true | Enable/disable automatic refresh |
| `refresh-interval` | integer | 900 | Refresh interval in seconds (15 min) |
| `run-in-background` | boolean | false | Keep app running in background |
| `autostart` | boolean | false | Launch on system startup |

### Manual Configuration

```bash
# View all settings
gsettings list-recursively net.enne2.damascus

# Change refresh interval (in seconds)
gsettings set net.enne2.damascus refresh-interval 1800

# Enable auto-refresh
gsettings set net.enne2.damascus enable-automatic-refresh true
```

---

## 📁 File Locations

### Application Files
- **Executable**: `/usr/bin/damascus`
- **Application data**: `/usr/share/damascus/`
- **Desktop entry**: `/usr/share/applications/net.enne2.damascus.desktop`
- **Icons**: `/usr/share/icons/hicolor/*/apps/net.enne2.damascus.png`

### User Data
- **Configuration**: `~/.config/glib-2.0/settings/net.enne2.damascus`
- **Wallpapers cache**: `~/.damascus/wallpapers/`
- **History**: `~/.damascus/history.json`

---

## 🛠️ Development

### Project Structure

```
damascus/
├── damascus.py              # Main entry point
├── src/
│   ├── main.py              # Application initialization
│   ├── application.py       # Core application logic
│   ├── window.py            # Main window UI
│   ├── preferences.py       # Preferences dialog
│   ├── wallpaper_source.py  # Base wallpaper source class
│   ├── wallpaper_preview.py # Wallpaper preview widget
│   └── sources/             # Wallpaper source implementations
│       ├── apod.py          # NASA APOD source
│       ├── bing.py          # Bing daily photo
│       ├── earthview.py     # Google Earth View
│       ├── wallhaven.py     # Wallhaven source
│       └── none_source.py   # Disabled source
├── data/
│   ├── net.enne2.damascus.desktop       # Desktop entry
│   ├── net.enne2.damascus.gschema.xml   # GSettings schema
│   └── net.enne2.damascus.metainfo.xml  # AppStream metadata
├── debian/                  # Debian packaging
├── icons/                   # Application icons
├── screenshots/             # Application screenshots
├── Makefile                 # Build automation
└── README.md               # This file
```

### Running from Source

```bash
# Install dependencies
pip install -r requirements.txt

# Compile and install GSettings schema (for development)
sudo mkdir -p /usr/share/glib-2.0/schemas/
sudo cp data/net.enne2.damascus.gschema.xml /usr/share/glib-2.0/schemas/
sudo glib-compile-schemas /usr/share/glib-2.0/schemas/

# Run application
python3 damascus.py
```

### Adding New Wallpaper Sources

1. Create new source file in `src/sources/`:

```python
from wallpaper_source import WallpaperSource, Wallpaper

class MySource(WallpaperSource):
    @property
    def id(self) -> str:
        return "mysource"
    
    @property
    def title(self) -> str:
        return "My Wallpaper Source"
    
    @property
    def can_refresh(self) -> bool:
        return True
    
    async def refresh_async(self) -> Wallpaper:
        # Fetch wallpaper from your source
        return Wallpaper(
            title="My Wallpaper",
            url="https://example.com/wallpaper.jpg",
            thumbnail_url="https://example.com/thumb.jpg"
        )
```

2. Register in `src/application.py`:

```python
from sources.mysource import MySource

def init_sources(self):
    # ... existing sources ...
    self.sources['mysource'] = MySource()
```

### Building Debian Package

```bash
# Clean previous builds
make clean

# Build package
dpkg-buildpackage -us -uc -b

# Package will be created in parent directory
ls -lh ../damascus_*.deb
```

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. **Fork the repository**
   ```bash
   git clone https://github.com/Enne2/damascus.git
   cd damascus
   ```

2. **Create feature branch**
   ```bash
   git checkout -b feature/amazing-feature
   ```

3. **Make your changes**
   - Follow existing code style
   - Add comments for complex logic
   - Test your changes thoroughly

4. **Commit and push**
   ```bash
   git commit -m 'Add amazing feature'
   git push origin feature/amazing-feature
   ```

5. **Open Pull Request**
   - Describe your changes clearly
   - Reference any related issues

### Development Guidelines

- **Code Style**: Follow PEP 8 for Python code
- **Commits**: Use clear, descriptive commit messages
- **Testing**: Test on GNOME 40+ before submitting
- **Documentation**: Update README for new features

---

## 🐛 Troubleshooting

### Common Issues

#### Wallpaper not changing
- **Check auto-refresh is enabled**: Menu → Auto-refresh
- **Verify internet connection**: Sources need network access
- **Check permissions**: Ensure write access to `~/.damascus/`

#### Application won't start
```bash
# Check dependencies
dpkg -l | grep -E 'python3-gi|gir1.2-gtk-4.0|gir1.2-adw-1'

# Check GSettings schema
gsettings list-schemas | grep damascus

# Reinstall schema
sudo cp data/net.enne2.damascus.gschema.xml /usr/share/glib-2.0/schemas/
sudo glib-compile-schemas /usr/share/glib-2.0/schemas/
```

#### Icons not showing
```bash
# Update icon cache
sudo gtk-update-icon-cache -f -t /usr/share/icons/hicolor/

# Verify icon installation
ls /usr/share/icons/hicolor/*/apps/net.enne2.damascus.png
```

### Debug Mode

Run with verbose logging:

```bash
# Enable debug output
G_MESSAGES_DEBUG=all damascus

# Check logs
journalctl --user -f | grep damascus
```

---

## 📄 License

This project is licensed under the **GNU General Public License v3.0 or later** (GPL-3.0-or-later).

```
Damascus - Automatic Wallpaper Manager for GNOME
Copyright © 2025 Matteo Benedetto

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
GNU General Public License for more details.
```

See [COPYING](COPYING) for the full license text.

### What this means:
- ✅ Free to use, modify, and distribute
- ✅ Can be used commercially
- ⚠️ Modified versions must also be GPL-3.0-or-later
- ⚠️ Must include original copyright and license
- ⚠️ Source code must be disclosed for distributed versions

---

## 👨‍💻 Author

**Matteo Benedetto (Enne2)**

- 🎓 **Education**: Computer Engineer
- 💼 **Profession**: System Engineer in the Aerospace Industry
- 🏢 **Specialization**: Aerospace Systems Engineering
- 🇮🇹 **Location**: Italy
- 🐙 **GitHub**: [@Enne2](https://github.com/Enne2)
- 📧 **Email**: me@enne2.net

### About the Author

I'm a computer engineer working as a system engineer in the aerospace industry, where I focus on complex aerospace systems integration and development. I'm passionate about creating beautiful, functional applications for the Linux desktop, particularly for the GNOME ecosystem.

Damascus represents my vision for how wallpaper management should work on Linux - simple, elegant, and seamlessly integrated with the desktop environment. I built it using modern GNOME technologies (GTK4 and Libadwaita) to provide the best possible user experience.

When I'm not working on aerospace systems or coding open-source projects, I enjoy exploring new technologies and contributing to the Linux community.

---

## 🙏 Acknowledgments

### Inspiration
- Original [Damask](https://gitlab.gnome.org/subpop/damask) by Link Dupont - Inspiration for Damascus
- GNOME Design Team - For the excellent [Human Interface Guidelines](https://developer.gnome.org/hig/)

### Technologies
- **[GTK 4](https://gtk.org/)** - Modern UI toolkit
- **[Libadwaita](https://gnome.pages.gitlab.gnome.org/libadwaita/)** - GNOME adaptive widgets
- **[Python](https://python.org/)** - Programming language
- **[PyGObject](https://pygobject.readthedocs.io/)** - Python bindings for GTK

### Wallpaper Sources
- **[Microsoft Bing](https://www.bing.com)** - Daily featured photographs
- **[NASA APOD](https://apod.nasa.gov/apod/)** - Astronomy Picture of the Day
- **[Google Earth View](https://earthview.withgoogle.com/)** - Satellite imagery
- **[Wallhaven](https://wallhaven.cc/)** - Community wallpaper collection

### Community
- GNOME Community - For creating an amazing desktop environment
- Debian Community - For excellent packaging tools and documentation
- Open Source Community - For making projects like this possible

---

## 📊 Stats

- **Lines of Code**: ~3,500
- **Supported Sources**: 5
- **Supported Refresh Intervals**: 9 (30s to 24h)
- **Maximum History Items**: 20
- **Package Size**: 387 KB
- **Languages**: Python (100%)
- **License**: GPL-3.0-or-later
- **GNOME Version**: 40+
- **GTK Version**: 4.0+
- **Libadwaita Version**: 1.0+

---

## 🔗 Links

- **Homepage**: https://github.com/Enne2/damascus
- **Issues**: https://github.com/Enne2/damascus/issues
- **Releases**: https://github.com/Enne2/damascus/releases
- **License**: https://www.gnu.org/licenses/gpl-3.0.html

---

## 📋 Changelog

### Version 1.0.0 (2025-10-19)

**Initial Release**

Features:
- ✨ Multiple wallpaper sources (Bing, NASA APOD, Earth View, Wallhaven)
- ⏰ Automatic wallpaper rotation with configurable intervals
- 📚 Wallpaper history with thumbnail carousel
- 🎨 Beautiful Libadwaita interface
- ⚙️ Comprehensive preferences dialog
- 🚀 Background mode and autostart support
- 📦 Debian package distribution
- 🐧 Full GNOME integration

---

**Made with ❤️ in Italy**

**Enjoy beautiful wallpapers with Damascus!** 🎨

---

*Damascus - Bringing the world's most beautiful images to your desktop.*
