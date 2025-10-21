"""
NASA Astronomy Picture of the Day (APOD) source
"""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
gi.require_version('Soup', '3.0')

from gi.repository import Gtk, Adw, GLib, Gio, Soup, Gdk
import json
from typing import Optional, Callable
from wallpaper_source import WallpaperSource, Wallpaper


class ApodSource(WallpaperSource):
    """NASA APOD source"""
    
    # Demo API key - replace with your own for production
    API_KEY = "DEMO_KEY"
    
    def __init__(self):
        super().__init__()
        
    @property
    def id(self) -> str:
        return "apod"
        
    @property
    def title(self) -> str:
        return "NASA Astronomy"
        
    @property
    def can_refresh(self) -> bool:
        return False  # APOD is daily
        
    def refresh_async(self, callback: Callable):
        """Fetch wallpaper from NASA APOD API"""
        def on_request_complete(session, result):
            try:
                # Get response
                response = session.send_and_read_finish(result)
                data = response.get_data()
                
                if data:
                    # Parse JSON response
                    response_json = json.loads(data.decode('utf-8'))
                    
                    # Check if it's an image (not video)
                    if response_json.get('media_type') == 'image':
                        # Determine which resolution to use based on screen size
                        min_width = self.get_min_screen_width()
                        
                        image_url = response_json.get('url', '')
                        if min_width > 1097 and 'hdurl' in response_json:
                            image_url = response_json.get('hdurl', image_url)
                        
                        # Create wallpaper object
                        wallpaper = Wallpaper(
                            url=image_url,
                            thumbnail_url=response_json.get('url', ''),
                            title=response_json.get('title', ''),
                            description=response_json.get('explanation', ''),
                            web_url="https://apod.nasa.gov/apod/"
                        )
                        
                        self.set_current_wallpaper(wallpaper)
                        GLib.idle_add(lambda: callback(self, wallpaper))
                    else:
                        print("APOD today is not an image")
                        self.show_toast("Today's APOD is a video, not an image")
                        GLib.idle_add(lambda: callback(self, None))
                else:
                    print("Empty response from NASA APOD")
                    GLib.idle_add(lambda: callback(self, None))
                    
            except Exception as e:
                print(f"Error fetching NASA APOD: {e}")
                self.show_toast(f"Failed to get image: {e}")
                GLib.idle_add(lambda: callback(self, None))
        
        # Create HTTP session and request
        session = Soup.Session()
        url = f"https://api.nasa.gov/planetary/apod?api_key={self.API_KEY}"
        message = Soup.Message.new("GET", url)
        
        # Send request asynchronously
        session.send_and_read_async(message, GLib.PRIORITY_DEFAULT, None, on_request_complete)
        
    def get_min_screen_width(self) -> int:
        """Get the minimum width across all monitors"""
        min_width = 0
        display = Gdk.Display.get_default()
        if display:
            monitors = display.get_monitors()
            for i in range(monitors.get_n_items()):
                monitor = monitors.get_item(i)
                if monitor:
                    geometry = monitor.get_geometry()
                    if geometry.width > min_width:
                        min_width = geometry.width
        return min_width
        
    def get_preferences_widget(self) -> Optional[Gtk.Widget]:
        """Create preferences widget"""
        page = Adw.PreferencesPage()
        page.set_title("NASA Astronomy")
        page.set_icon_name("night-light-symbolic")
        
        group = Adw.PreferencesGroup()
        group.set_title("NASA Astronomy Picture of the Day")
        group.set_description("Daily astronomical images from NASA")
        
        # Info row
        info_row = Adw.ActionRow()
        info_row.set_title("About APOD")
        info_row.set_subtitle("Each day a different image or photograph of our universe is featured")
        group.add(info_row)
        
        page.add(group)
        return page
