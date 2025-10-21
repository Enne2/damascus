#!/usr/bin/env python3
"""
Damascus - Automatic Wallpaper Application
GNOME wallpaper manager with multiple sources

Copyright 2025 Matteo Benedetto
SPDX-License-Identifier: GPL-3.0-or-later
"""

import sys
import gi
import logging

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

from gi.repository import Gio
from application import Application


def main():
    """Main entry point for the application"""
    logger = logging.getLogger(__name__)
    logger.info("Starting Damascus")
    app = Application()
    return app.run(sys.argv)


if __name__ == '__main__':
    sys.exit(main())
