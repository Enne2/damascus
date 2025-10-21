# Damascus Build System
# Author: Matteo Benedetto (Enne2)
# License: GPL-3.0-or-later

# Read version from VERSION file
VERSION := $(shell cat ../VERSION)
PKG_NAME := damascus
APP_ID := net.enne2.damascus

# Directories
ROOT_DIR := $(shell dirname $(realpath $(lastword $(MAKEFILE_LIST))))
PROJECT_ROOT := $(shell dirname $(ROOT_DIR))
SRC_DIR := $(PROJECT_ROOT)/src
DATA_DIR := $(PROJECT_ROOT)/data
ICONS_DIR := $(PROJECT_ROOT)/icons
BUILD_DIR := build
PYINSTALLER_DIR := $(BUILD_DIR)/pyinstaller
DEB_DIR := $(BUILD_DIR)/deb
DIST_DIR := $(BUILD_DIR)/dist

# PyInstaller settings
PYINSTALLER_OPTS := --clean --noconfirm
BINARY_NAME := damascus

# Debian package info
DEB_ARCH := all
DEB_PACKAGE := $(PKG_NAME)_$(VERSION)-1_$(DEB_ARCH).deb
MAINTAINER := Matteo Benedetto <me@enne2.net>

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

.PHONY: all clean version build pyinstaller deb install uninstall test help

# Default target
all: build

help:
	@echo "$(BLUE)Damascus Build System$(NC)"
	@echo "$(YELLOW)Version:$(NC) $(VERSION)"
	@echo ""
	@echo "$(GREEN)Available targets:$(NC)"
	@echo "  $(YELLOW)all$(NC)         - Build everything (default)"
	@echo "  $(YELLOW)version$(NC)     - Generate version.py file"
	@echo "  $(YELLOW)build$(NC)       - Build binary with PyInstaller"
	@echo "  $(YELLOW)pyinstaller$(NC) - Build binary with PyInstaller (alias)"
	@echo "  $(YELLOW)deb$(NC)         - Create Debian package"
	@echo "  $(YELLOW)install$(NC)     - Install Damascus system-wide"
	@echo "  $(YELLOW)uninstall$(NC)   - Uninstall Damascus"
	@echo "  $(YELLOW)test$(NC)        - Run application from source"
	@echo "  $(YELLOW)clean$(NC)       - Clean build artifacts"
	@echo "  $(YELLOW)help$(NC)        - Show this help message"
	@echo ""
	@echo "$(GREEN)Examples:$(NC)"
	@echo "  make build      # Build binary"
	@echo "  make deb        # Create .deb package"
	@echo "  make install    # Install system-wide"

# Generate version.py file
version:
	@echo "$(BLUE)Generating version.py...$(NC)"
	@mkdir -p $(SRC_DIR)
	@echo "# Auto-generated version file" > $(SRC_DIR)/version.py
	@echo "# DO NOT EDIT MANUALLY - Edit VERSION file instead" >> $(SRC_DIR)/version.py
	@echo "" >> $(SRC_DIR)/version.py
	@echo "__version__ = '$(VERSION)'" >> $(SRC_DIR)/version.py
	@echo "__app_name__ = '$(PKG_NAME)'" >> $(SRC_DIR)/version.py
	@echo "__app_id__ = '$(APP_ID)'" >> $(SRC_DIR)/version.py
	@echo "$(GREEN)✓ Version file generated: $(VERSION)$(NC)"

# Build binary with PyInstaller
build: version pyinstaller

pyinstaller: version
	@echo "$(BLUE)Building binary with PyInstaller...$(NC)"
	@mkdir -p $(PYINSTALLER_DIR)
	
	@echo "$(YELLOW)Creating PyInstaller spec...$(NC)"
	@echo "# -*- mode: python ; coding: utf-8 -*-" > $(PYINSTALLER_DIR)/damascus.spec
	@echo "import os" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "import sys" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "# Add src directory to path" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "src_dir = '$(SRC_DIR)'" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "sys.path.insert(0, src_dir)" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "block_cipher = None" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "a = Analysis(" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    ['$(PROJECT_ROOT)/damascus.py']," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    pathex=[src_dir]," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    binaries=[]," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    datas=[" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "        ('$(SRC_DIR)/*.py', 'src')," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "        ('$(SRC_DIR)/sources/*.py', 'src/sources')," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "        ('$(SRC_DIR)/style.css', 'src')," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "        ('$(SRC_DIR)/version.py', 'src')," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "        ('$(DATA_DIR)/*.xml', 'data')," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "        ('$(DATA_DIR)/*.desktop', 'data')," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "        ('$(ICONS_DIR)', 'icons')," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    ]," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    hiddenimports=[" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "        'gi'," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "        'gi.repository.Gtk'," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "        'gi.repository.Adw'," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "        'gi.repository.GLib'," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "        'gi.repository.Gio'," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "        'gi.repository.GdkPixbuf'," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "        'requests'," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "        'json'," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "        'threading'," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    ]," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    hookspath=[]," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    hooksconfig={}," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    runtime_hooks=[]," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    excludes=[]," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    win_no_prefer_redirects=False," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    win_private_assemblies=False," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    cipher=block_cipher," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    noarchive=False," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo ")" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "exe = EXE(" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    pyz," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    a.scripts," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    []," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    exclude_binaries=True," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    name='damascus'," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    debug=False," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    bootloader_ignore_signals=False," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    strip=False," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    upx=True," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    console=False," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    disable_windowed_traceback=False," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    argv_emulation=False," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    target_arch=None," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    codesign_identity=None," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    entitlements_file=None," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo ")" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "coll = COLLECT(" >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    exe," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    a.binaries," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    a.zipfiles," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    a.datas," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    strip=False," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    upx=True," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    upx_exclude=[]," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo "    name='damascus'," >> $(PYINSTALLER_DIR)/damascus.spec
	@echo ")" >> $(PYINSTALLER_DIR)/damascus.spec
	
	@echo "$(YELLOW)Running PyInstaller...$(NC)"
	cd $(PYINSTALLER_DIR) && python3 -m PyInstaller --noconfirm damascus.spec
	
	@if [ -f $(PYINSTALLER_DIR)/dist/damascus/damascus ]; then \
		echo "$(GREEN)✓ Binary built successfully!$(NC)"; \
		echo "$(YELLOW)Location:$(NC) $(PYINSTALLER_DIR)/dist/damascus/"; \
		ls -lh $(PYINSTALLER_DIR)/dist/damascus/damascus; \
	else \
		echo "$(RED)✗ Binary build failed!$(NC)"; \
		exit 1; \
	fi

# Create Debian package
deb: build
	@echo "$(BLUE)Creating Debian package...$(NC)"
	@mkdir -p $(DEB_DIR)
	
	# Create package structure
	@echo "$(YELLOW)Creating package structure...$(NC)"
	@rm -rf $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1
	@mkdir -p $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN
	@mkdir -p $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/bin
	@mkdir -p $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/$(PKG_NAME)
	@mkdir -p $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/applications
	@mkdir -p $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/glib-2.0/schemas
	@mkdir -p $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/metainfo
	@mkdir -p $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/icons/hicolor/48x48/apps
	@mkdir -p $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/icons/hicolor/64x64/apps
	@mkdir -p $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/icons/hicolor/128x128/apps
	@mkdir -p $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/icons/hicolor/256x256/apps
	@mkdir -p $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/icons/hicolor/scalable/apps
	
	# Copy binary and resources
	@echo "$(YELLOW)Copying files...$(NC)"
	@cp -r $(PYINSTALLER_DIR)/dist/damascus/* $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/$(PKG_NAME)/
	
	# Create launcher script
	@echo '#!/bin/bash' > $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/bin/damascus
	@echo 'exec /usr/share/damascus/damascus "$$@"' >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/bin/damascus
	@chmod +x $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/bin/damascus
	
	# Copy data files
	@cp $(DATA_DIR)/$(APP_ID).gschema.xml $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/glib-2.0/schemas/
	@cp $(DATA_DIR)/$(APP_ID).desktop $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/applications/
	@cp $(DATA_DIR)/$(APP_ID).metainfo.xml $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/metainfo/
	
	# Copy icons (all sizes)
	@echo "$(YELLOW)Copying icons...$(NC)"
	@if [ -d $(ICONS_DIR)/hicolor/48x48/apps ]; then \
		cp $(ICONS_DIR)/hicolor/48x48/apps/*.png $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/icons/hicolor/48x48/apps/ 2>/dev/null || true; \
	fi
	@if [ -d $(ICONS_DIR)/hicolor/64x64/apps ]; then \
		cp $(ICONS_DIR)/hicolor/64x64/apps/*.png $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/icons/hicolor/64x64/apps/ 2>/dev/null || true; \
	fi
	@if [ -d $(ICONS_DIR)/hicolor/128x128/apps ]; then \
		cp $(ICONS_DIR)/hicolor/128x128/apps/*.png $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/icons/hicolor/128x128/apps/ 2>/dev/null || true; \
	fi
	@if [ -d $(ICONS_DIR)/hicolor/256x256/apps ]; then \
		cp $(ICONS_DIR)/hicolor/256x256/apps/*.png $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/icons/hicolor/256x256/apps/ 2>/dev/null || true; \
	fi
	@if [ -d $(ICONS_DIR)/hicolor/scalable/apps ]; then \
		cp $(ICONS_DIR)/hicolor/scalable/apps/*.svg $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/icons/hicolor/scalable/apps/ 2>/dev/null || true; \
		cp $(ICONS_DIR)/hicolor/scalable/apps/*.png $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/usr/share/icons/hicolor/scalable/apps/ 2>/dev/null || true; \
	fi
	
	# Create control file
	@echo "$(YELLOW)Creating control file...$(NC)"
	@echo "Package: $(PKG_NAME)" > $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo "Version: $(VERSION)-1" >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo "Section: gnome" >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo "Priority: optional" >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo "Architecture: $(DEB_ARCH)" >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo "Maintainer: $(MAINTAINER)" >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo "Depends: gir1.2-gtk-4.0 (>= 4.0.0), gir1.2-adw-1 (>= 1.0.0), gir1.2-gdkpixbuf-2.0" >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo "Recommends: imagemagick" >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo "Homepage: https://github.com/Enne2/damascus" >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo "Description: Wallpaper manager for GNOME" >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo " Damascus is a wallpaper manager application that allows you to" >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo " automatically rotate wallpapers from various sources." >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo " ." >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo " Features:" >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo "  - Multiple wallpaper sources (Bing, NASA APOD, Google Earth View, etc.)" >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo "  - Automatic wallpaper rotation at configurable intervals" >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo "  - Wallpaper history and preview" >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo "  - Integration with GNOME desktop" >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	@echo "  - Beautiful Libadwaita interface" >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/control
	
	# Create postinst script
	@echo "$(YELLOW)Creating postinst script...$(NC)"
	@echo '#!/bin/bash' > $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postinst
	@echo 'set -e' >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postinst
	@echo 'if [ "$$1" = "configure" ]; then' >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postinst
	@echo '    glib-compile-schemas /usr/share/glib-2.0/schemas || true' >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postinst
	@echo '    gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || true' >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postinst
	@echo '    update-desktop-database -q || true' >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postinst
	@echo 'fi' >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postinst
	@echo 'exit 0' >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postinst
	@chmod 755 $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postinst
	
	# Create postrm script
	@echo "$(YELLOW)Creating postrm script...$(NC)"
	@echo '#!/bin/bash' > $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postrm
	@echo 'set -e' >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postrm
	@echo 'if [ "$$1" = "remove" ] || [ "$$1" = "purge" ]; then' >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postrm
	@echo '    glib-compile-schemas /usr/share/glib-2.0/schemas || true' >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postrm
	@echo '    gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || true' >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postrm
	@echo '    update-desktop-database -q || true' >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postrm
	@echo 'fi' >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postrm
	@echo 'exit 0' >> $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postrm
	@chmod 755 $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1/DEBIAN/postrm
	
	# Build package
	@echo "$(YELLOW)Building .deb package...$(NC)"
	@dpkg-deb --build --root-owner-group $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1
	@mv $(DEB_DIR)/$(PKG_NAME)_$(VERSION)-1.deb $(DEB_DIR)/$(DEB_PACKAGE)
	
	@if [ -f $(DEB_DIR)/$(DEB_PACKAGE) ]; then \
		echo "$(GREEN)✓ Debian package created successfully!$(NC)"; \
		echo "$(YELLOW)Package:$(NC) $(DEB_DIR)/$(DEB_PACKAGE)"; \
		ls -lh $(DEB_DIR)/$(DEB_PACKAGE); \
		echo ""; \
		echo "$(GREEN)Install with:$(NC)"; \
		echo "  sudo dpkg -i $(DEB_DIR)/$(DEB_PACKAGE)"; \
		echo "  sudo apt-get install -f"; \
	else \
		echo "$(RED)✗ Package build failed!$(NC)"; \
		exit 1; \
	fi

# Install Damascus system-wide
install: deb
	@echo "$(BLUE)Installing Damascus...$(NC)"
	@if [ ! -f $(DEB_DIR)/$(DEB_PACKAGE) ]; then \
		echo "$(RED)✗ Package not found. Run 'make deb' first.$(NC)"; \
		exit 1; \
	fi
	@echo "$(YELLOW)Installing package...$(NC)"
	@sudo dpkg -i $(DEB_DIR)/$(DEB_PACKAGE)
	@echo "$(YELLOW)Fixing dependencies...$(NC)"
	@sudo apt-get install -f -y
	@echo "$(GREEN)✓ Damascus installed successfully!$(NC)"
	@echo ""
	@echo "$(GREEN)Run with:$(NC) damascus"

# Uninstall Damascus
uninstall:
	@echo "$(BLUE)Uninstalling Damascus...$(NC)"
	@sudo apt-get remove -y damascus || sudo dpkg -r damascus
	@echo "$(GREEN)✓ Damascus uninstalled$(NC)"

# Test application from source
test: version
	@echo "$(BLUE)Running Damascus from source...$(NC)"
	cd .. && python3 damascus.py

# Clean build artifacts
clean:
	@echo "$(BLUE)Cleaning build artifacts...$(NC)"
	@rm -rf $(BUILD_DIR)
	@rm -f $(SRC_DIR)/version.py
	@rm -f $(SRC_DIR)/version.pyc
	@rm -rf $(SRC_DIR)/__pycache__
	@rm -rf $(SRC_DIR)/sources/__pycache__
	@find .. -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find .. -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "$(GREEN)✓ Build artifacts cleaned$(NC)"

# Info target
info:
	@echo "$(BLUE)Damascus Build Information$(NC)"
	@echo "$(YELLOW)Version:$(NC)     $(VERSION)"
	@echo "$(YELLOW)App Name:$(NC)    $(PKG_NAME)"
	@echo "$(YELLOW)App ID:$(NC)      $(APP_ID)"
	@echo "$(YELLOW)Package:$(NC)     $(DEB_PACKAGE)"
	@echo "$(YELLOW)Maintainer:$(NC)  $(MAINTAINER)"
	@echo "$(YELLOW)Build Dir:$(NC)   $(BUILD_DIR)"
	@echo ""
	@echo "$(BLUE)Python Version:$(NC)"
	@python3 --version
	@echo ""
	@echo "$(BLUE)Dependencies:$(NC)"
	@which pyinstaller >/dev/null && echo "  $(GREEN)✓$(NC) PyInstaller: $$(pyinstaller --version)" || echo "  $(RED)✗$(NC) PyInstaller not found"
	@which dpkg-deb >/dev/null && echo "  $(GREEN)✓$(NC) dpkg-deb available" || echo "  $(RED)✗$(NC) dpkg-deb not found"
	@python3 -c "import gi" 2>/dev/null && echo "  $(GREEN)✓$(NC) PyGObject available" || echo "  $(RED)✗$(NC) PyGObject not found"
