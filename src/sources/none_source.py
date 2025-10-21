"""
"None" source - no automatic wallpaper
"""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

from gi.repository import Gtk, Adw, GLib
from typing import Optional, Callable
from wallpaper_source import WallpaperSource, Wallpaper


class NoneSource(WallpaperSource):
    """Source that doesn't set any wallpaper"""
    
    @property
    def id(self) -> str:
        return "none"
        
    @property
    def title(self) -> str:
        return "None"
        
    @property
    def can_refresh(self) -> bool:
        return False
        
    def refresh_async(self, callback: Callable):
        """No wallpaper to refresh"""
        # Return None immediately
        GLib.idle_add(lambda: callback(self, None))
        
    def get_preferences_widget(self) -> Optional[Gtk.Widget]:
        """Create preferences widget"""
        page = Adw.PreferencesPage()
        page.set_title("None")
        page.set_icon_name("image-x-generic-symbolic")
        
        group = Adw.PreferencesGroup()
        group.set_title("No Wallpaper")
        group.set_description("Wallpapers will not be automatically changed")
        
        page.add(group)
        return page
