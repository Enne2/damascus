# Damascus Build & Distribution System

This directory contains all the build, packaging, and distribution infrastructure for Damascus.

## 📋 Overview

The `dist/` directory provides a complete build system using:
- **PyInstaller**: Bundles Python scripts and interpreter into a single binary
- **Makefile**: Automates building, packaging, and installation
- **Debian Packaging**: Creates `.deb` packages for easy distribution
- **Version Management**: Centralized version tracking from `../VERSION`

## 🏗️ Structure

```
dist/
├── Makefile          # Main build automation
├── README.md         # This file
└── build/            # Generated during build (gitignored)
    ├── pyinstaller/  # PyInstaller output
    ├── deb/          # Debian package files
    └── dist/         # Final distribution files
```

## 🚀 Quick Start

### Build Everything

```bash
cd dist
make all
```

This will:
1. Generate `version.py` from `../VERSION`
2. Build binary with PyInstaller
3. Create Debian package

### Common Tasks

```bash
# Show all available targets
make help

# Build binary only
make build

# Create .deb package
make deb

# Install system-wide
make install

# Test from source
make test

# Clean build artifacts
make clean

# Show build info
make info
```

## 📦 Makefile Targets

### Primary Targets

- **`all`** (default) - Build everything
- **`help`** - Show help message with all targets
- **`build`** - Build binary with PyInstaller
- **`deb`** - Create Debian package
- **`install`** - Install Damascus system-wide
- **`uninstall`** - Remove Damascus from system
- **`test`** - Run application from source
- **`clean`** - Remove all build artifacts
- **`info`** - Display build configuration

### Internal Targets

- **`version`** - Generate `src/version.py` from `VERSION` file
- **`pyinstaller`** - Build with PyInstaller (alias for `build`)

## 🔧 Build Process

### 1. Version Generation

The Makefile reads `../VERSION` and generates `../src/version.py`:

```python
__version__ = '1.0.0'
__app_name__ = 'damascus'
__app_id__ = 'net.enne2.damascus'
```

This ensures version consistency across:
- Application runtime
- Debian package metadata
- About dialog
- Build system

### 2. PyInstaller Build

Creates a standalone binary that includes:
- All Python scripts
- Python interpreter
- GTK/Adwaita bindings
- Application resources (icons, CSS, schemas)
- Dependencies (requests, etc.)

**Output**: `build/pyinstaller/dist/damascus/damascus`

### 3. Debian Package

Creates a complete `.deb` package with:
- Binary at `/usr/share/damascus/damascus`
- Launcher script at `/usr/bin/damascus`
- Desktop entry
- GSettings schema
- AppStream metadata
- Icons
- Post-install/remove scripts

**Output**: `build/deb/damascus_VERSION-1_all.deb`

## 📝 Version Management

### Centralized Version

Version is stored in a single file: `../VERSION`

```bash
# Current version
cat ../VERSION
# 1.0.0

# Update version
echo "1.1.0" > ../VERSION

# Rebuild with new version
make clean
make deb
```

### Version Flow

```
VERSION file
    ↓
src/version.py (auto-generated)
    ↓
application.py imports version
    ↓
About dialog shows version
    ↓
Debian package metadata
```

### Automatic Integration

When you run `make`, the version is automatically:
1. Read from `VERSION` file
2. Written to `src/version.py`
3. Used in About dialog
4. Embedded in .deb package
5. Displayed in build output

## 🛠️ Requirements

### Build Dependencies

```bash
# Install PyInstaller
pip install pyinstaller

# Install development tools
sudo apt install build-essential debhelper

# Install runtime dependencies (for testing)
sudo apt install \
    python3-gi \
    gir1.2-gtk-4.0 \
    gir1.2-adw-1 \
    gir1.2-gdkpixbuf-2.0 \
    python3-requests
```

### Runtime Dependencies (in .deb)

The generated package depends on:
- `gir1.2-gtk-4.0` (>= 4.0.0)
- `gir1.2-adw-1` (>= 1.0.0)
- `gir1.2-gdkpixbuf-2.0`

Recommended:
- `imagemagick` (for image processing)

## 📦 Debian Package Details

### Package Structure

```
damascus_1.0.0-1_all.deb
├── usr/
│   ├── bin/
│   │   └── damascus                    # Launcher script
│   └── share/
│       ├── damascus/                   # Application files
│       │   ├── damascus                # Main binary
│       │   ├── _internal/              # PyInstaller dependencies
│       │   └── ...
│       ├── applications/
│       │   └── net.enne2.damascus.desktop
│       ├── glib-2.0/schemas/
│       │   └── net.enne2.damascus.gschema.xml
│       ├── metainfo/
│       │   └── net.enne2.damascus.metainfo.xml
│       └── icons/hicolor/
│           ├── scalable/apps/
│           └── symbolic/apps/
└── DEBIAN/
    ├── control                         # Package metadata
    ├── postinst                        # Post-install script
    └── postrm                          # Post-remove script
```

### Control File

Generated automatically from `Makefile` variables:

```
Package: damascus
Version: 1.0.0-1
Section: gnome
Priority: optional
Architecture: all
Maintainer: Matteo Benedetto <me@enne2.net>
Depends: gir1.2-gtk-4.0 (>= 4.0.0), gir1.2-adw-1 (>= 1.0.0), ...
Homepage: https://github.com/Enne2/damascus
Description: Wallpaper manager for GNOME
 ...
```

### Post-Install Scripts

**postinst** (runs after installation):
- Compiles GSettings schemas
- Updates icon cache
- Updates desktop database

**postrm** (runs after removal):
- Cleans up compiled schemas
- Updates icon cache
- Updates desktop database

## 🔍 PyInstaller Configuration

### Spec File

The Makefile auto-generates `damascus.spec`:

```python
Analysis(
    ['../damascus.py'],
    pathex=[src_dir],
    datas=[
        ('../src/*.py', 'src'),
        ('../src/sources/*.py', 'src/sources'),
        ('../data/*.xml', 'data'),
        # ... more resources
    ],
    hiddenimports=[
        'gi.repository.Gtk',
        'gi.repository.Adw',
        # ... more imports
    ],
    # ...
)
```

### Included Files

- All Python sources (`src/`, `src/sources/`)
- CSS styles
- Version file
- Data files (schemas, desktop entry)
- Icons

### Bundle Mode

Uses **one-folder mode** (not one-file):
- Faster startup time
- Better compatibility with GTK resources
- Easier to debug

## 🧪 Testing

### Test from Source

```bash
make test
```

Runs Damascus directly from Python sources (no build required).

### Test Binary

```bash
make build
./build/pyinstaller/dist/damascus/damascus
```

### Test Package

```bash
make deb
sudo dpkg -i build/deb/damascus_*.deb
damascus
```

## 🚀 Release Workflow

### 1. Update Version

```bash
# Edit VERSION file
echo "1.1.0" > ../VERSION

# Update changelog if using standard debian/changelog
dch -v 1.1.0-1 "New release"
```

### 2. Build Package

```bash
cd dist
make clean
make deb
```

### 3. Test Package

```bash
sudo dpkg -i build/deb/damascus_1.1.0-1_all.deb
damascus --version
```

### 4. Distribute

```bash
# Copy to distribution location
cp build/deb/damascus_*.deb ~/releases/

# Upload to GitHub releases, PPA, etc.
```

## 📊 Build Output

### Successful Build

```
$ make deb

Damascus Build System
Version: 1.0.0

Generating version.py...
✓ Version file generated: 1.0.0

Building binary with PyInstaller...
Creating PyInstaller spec...
Running PyInstaller...
✓ Binary built successfully!
Location: build/pyinstaller/dist/damascus/
-rwxr-xr-x 1 user user 12M Oct 19 12:00 build/pyinstaller/dist/damascus/damascus

Creating Debian package...
Creating package structure...
Copying files...
Creating control file...
Creating postinst script...
Creating postrm script...
Building .deb package...
✓ Debian package created successfully!
Package: build/deb/damascus_1.0.0-1_all.deb
-rw-r--r-- 1 user user 8.5M Oct 19 12:01 build/deb/damascus_1.0.0-1_all.deb

Install with:
  sudo dpkg -i build/deb/damascus_1.0.0-1_all.deb
  sudo apt-get install -f
```

## 🐛 Troubleshooting

### PyInstaller Not Found

```bash
pip install pyinstaller
# or
pip3 install pyinstaller
```

### Build Fails

```bash
# Check dependencies
make info

# Clean and retry
make clean
make build
```

### Package Install Fails

```bash
# Fix dependencies
sudo apt-get install -f

# Check dependencies manually
dpkg -I damascus_*.deb
```

### Version Not Updated

```bash
# Clean cached version
make clean
rm -f ../src/version.py

# Rebuild
make version
make build
```

## 📖 Advanced Usage

### Custom Build Options

Edit `Makefile` variables:

```makefile
# Change package architecture
DEB_ARCH := amd64

# Add PyInstaller options
PYINSTALLER_OPTS := --clean --noconfirm --onefile

# Change binary name
BINARY_NAME := damascus-wallpaper
```

### Parallel Builds

```bash
# Build in parallel (if multiple packages)
make -j4 deb
```

### Debug Build

```bash
# Enable PyInstaller debug mode
cd dist/build/pyinstaller
pyinstaller --debug all damascus.spec
```

### Install to Custom Location

```bash
# Edit Makefile or use checkinstall
sudo checkinstall make deb
```

## 🔐 Security

### Binary Security

- PyInstaller bundles are extractable (not encrypted)
- Code is still bytecode compiled (.pyc)
- Not obfuscated - open source project

### Package Security

- Packages built locally (not PPA)
- No external dependencies during build
- Checksums: `md5sum damascus_*.deb`

## 📚 References

- [PyInstaller Documentation](https://pyinstaller.org/)
- [Debian Packaging Guide](https://www.debian.org/doc/manuals/maint-guide/)
- [Makefile Tutorial](https://makefiletutorial.com/)

## 💡 Tips

1. **Always clean before release**: `make clean && make deb`
2. **Test package before distributing**: Install on clean system
3. **Update VERSION file**: Single source of truth
4. **Check dependencies**: `make info` shows missing tools
5. **Use git tags**: Match VERSION file (`git tag v1.0.0`)

## 🤝 Contributing

When contributing build system changes:

1. Test on clean system
2. Update this README
3. Maintain backward compatibility
4. Document new Makefile targets

---

**Built with ❤️ by Matteo Benedetto (Enne2)**

*Damascus Build System - Making distribution easy!*
