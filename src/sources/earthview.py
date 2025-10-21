"""
Google Earth View wallpaper source
"""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
gi.require_version('Soup', '3.0')

from gi.repository import Gtk, Adw, GLib, Gio, Soup
import json
import random
from typing import Optional, Callable
from wallpaper_source import WallpaperSource, Wallpaper


class EarthviewSource(WallpaperSource):
    """Google Earth View wallpaper source"""
    
    SORT_OPTIONS = [
        ("random", "Random"),
        ("sequential", "Sequential"),
    ]
    
    def __init__(self):
        super().__init__()
        self.sort_by = "random"
        self.current_index = 0
        self.earthview_data = None
        
    @property
    def id(self) -> str:
        return "earthview"
        
    @property
    def title(self) -> str:
        return "Google Earth View"
        
    @property
    def can_refresh(self) -> bool:
        return False  # One per day from the collection
        
    def refresh_async(self, callback: Callable):
        """Fetch wallpaper from Google Earth View collection"""
        def on_request_complete(session, result):
            try:
                # Get response
                response = session.send_and_read_finish(result)
                data = response.get_data()
                
                if data:
                    # Parse JSON response
                    response_json = json.loads(data.decode('utf-8'))
                    
                    if isinstance(response_json, list) and len(response_json) > 0:
                        self.earthview_data = response_json
                        
                        # Select image based on sort mode
                        if self.sort_by == "random":
                            index = random.randint(0, len(response_json) - 1)
                        else:  # sequential
                            index = self.current_index
                            self.current_index = (self.current_index + 1) % len(response_json)
                        
                        image_data = response_json[index]
                        
                        # Create wallpaper object
                        wallpaper = Wallpaper(
                            url=image_data.get('image', ''),
                            thumbnail_url=image_data.get('image', ''),
                            web_url=image_data.get('map', ''),
                            description=image_data.get('attribution', '')
                        )
                        
                        self.set_current_wallpaper(wallpaper)
                        GLib.idle_add(lambda: callback(self, wallpaper))
                    else:
                        print("No images in Earth View response")
                        self.show_toast("No images found")
                        GLib.idle_add(lambda: callback(self, None))
                else:
                    print("Empty response from Earth View")
                    GLib.idle_add(lambda: callback(self, None))
                    
            except Exception as e:
                print(f"Error fetching Earth View wallpaper: {e}")
                self.show_toast(f"Failed to get wallpaper: {e}")
                GLib.idle_add(lambda: callback(self, None))
        
        # Create HTTP session and request
        session = Soup.Session()
        url = "https://github.com/alexpersian/earthview/raw/master/earthview.json"
        message = Soup.Message.new("GET", url)
        
        # Send request asynchronously
        session.send_and_read_async(message, GLib.PRIORITY_DEFAULT, None, on_request_complete)
        
    def get_preferences_widget(self) -> Optional[Gtk.Widget]:
        """Create preferences widget"""
        page = Adw.PreferencesPage()
        page.set_title("Google Earth View")
        page.set_icon_name("globe-symbolic")
        
        # Info group
        info_group = Adw.PreferencesGroup()
        info_group.set_title("Google Earth View")
        info_group.set_description("Stunning satellite imagery from Google Earth")
        
        # Sort by
        sort_row = Adw.ComboRow()
        sort_row.set_title("Sort By")
        
        sort_model = Gtk.StringList()
        for code, name in self.SORT_OPTIONS:
            sort_model.append(name)
        sort_row.set_model(sort_model)
        
        for i, (code, name) in enumerate(self.SORT_OPTIONS):
            if code == self.sort_by:
                sort_row.set_selected(i)
                break
                
        def on_sort_changed(row, param):
            selected = row.get_selected()
            if selected < len(self.SORT_OPTIONS):
                self.sort_by = self.SORT_OPTIONS[selected][0]
                self.current_index = 0
                self.request_refresh()
                
        sort_row.connect("notify::selected", on_sort_changed)
        info_group.add(sort_row)
        
        page.add(info_group)
        return page
