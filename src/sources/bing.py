"""
Bing Wallpaper of the Day source
"""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
gi.require_version('Soup', '3.0')

from gi.repository import Gtk, Adw, GLib, Gio, Soup
import json
from typing import Optional, Callable
from wallpaper_source import WallpaperSource, Wallpaper


class BingSource(WallpaperSource):
    """Bing Wallpaper of the Day source"""
    
    MARKETS = [
        ("en-US", "English (United States)"),
        ("en-GB", "English (United Kingdom)"),
        ("de-DE", "German (Germany)"),
        ("fr-FR", "French (France)"),
        ("es-ES", "Spanish (Spain)"),
        ("it-IT", "Italian (Italy)"),
        ("ja-JP", "Japanese (Japan)"),
        ("zh-CN", "Chinese (China)"),
        ("pt-BR", "Portuguese (Brazil)"),
    ]
    
    RESOLUTIONS = [
        ("1920x1080", "Full HD (1920x1080)"),
        ("1920x1200", "WUXGA (1920x1200)"),
        ("UHD", "UHD (3840x2160)"),
    ]
    
    def __init__(self):
        super().__init__()
        self.market = "en-US"
        self.resolution = "1920x1080"
        
    @property
    def id(self) -> str:
        return "bing"
        
    @property
    def title(self) -> str:
        return "Bing Wallpaper"
        
    @property
    def can_refresh(self) -> bool:
        return False  # Bing only has daily image
        
    def refresh_async(self, callback: Callable):
        """Fetch wallpaper from Bing API"""
        def on_request_complete(session, result):
            try:
                # Get response
                response = session.send_and_read_finish(result)
                data = response.get_data()
                
                if data:
                    # Parse JSON response
                    response_json = json.loads(data.decode('utf-8'))
                    
                    if 'images' in response_json and len(response_json['images']) > 0:
                        image = response_json['images'][0]
                        
                        # Build image URL
                        urlbase = image['urlbase']
                        resolution = self.resolution
                        if resolution == "UHD (3840x2160)":
                            resolution = "UHD"
                            
                        image_url = f"https://www.bing.com{urlbase}_{resolution}.jpg"
                        thumbnail_url = f"https://www.bing.com{urlbase}_320x240.jpg"
                        
                        # Create wallpaper object
                        wallpaper = Wallpaper(
                            url=image_url,
                            thumbnail_url=thumbnail_url,
                            title=image.get('title', ''),
                            description=image.get('copyright', ''),
                            web_url=image.get('copyrightlink', '')
                        )
                        
                        self.set_current_wallpaper(wallpaper)
                        GLib.idle_add(lambda: callback(self, wallpaper))
                    else:
                        print("No images in Bing response")
                        GLib.idle_add(lambda: callback(self, None))
                else:
                    print("Empty response from Bing")
                    GLib.idle_add(lambda: callback(self, None))
                    
            except Exception as e:
                print(f"Error fetching Bing wallpaper: {e}")
                self.show_toast(f"Failed to get wallpaper: {e}")
                GLib.idle_add(lambda: callback(self, None))
        
        # Create HTTP session and request
        session = Soup.Session()
        url = f"https://www.bing.com/HPImageArchive.aspx?format=js&idx=0&n=1&mkt={self.market}"
        message = Soup.Message.new("GET", url)
        
        # Send request asynchronously
        session.send_and_read_async(message, GLib.PRIORITY_DEFAULT, None, on_request_complete)
        
    def get_preferences_widget(self) -> Optional[Gtk.Widget]:
        """Create preferences widget"""
        page = Adw.PreferencesPage()
        page.set_title("Bing Wallpaper")
        page.set_icon_name("globe-symbolic")
        
        group = Adw.PreferencesGroup()
        group.set_title("Bing Settings")
        group.set_description("Configure Bing Wallpaper of the Day")
        
        # Market selection
        market_row = Adw.ComboRow()
        market_row.set_title("Market")
        market_row.set_subtitle("Select your preferred market")
        
        market_model = Gtk.StringList()
        for code, name in self.MARKETS:
            market_model.append(name)
        market_row.set_model(market_model)
        
        # Set current selection
        for i, (code, name) in enumerate(self.MARKETS):
            if code == self.market:
                market_row.set_selected(i)
                break
                
        def on_market_changed(row, param):
            selected = row.get_selected()
            if selected < len(self.MARKETS):
                self.market = self.MARKETS[selected][0]
                self.request_refresh()
                
        market_row.connect("notify::selected", on_market_changed)
        group.add(market_row)
        
        # Resolution selection
        resolution_row = Adw.ComboRow()
        resolution_row.set_title("Resolution")
        resolution_row.set_subtitle("Select image resolution")
        
        resolution_model = Gtk.StringList()
        for res, name in self.RESOLUTIONS:
            resolution_model.append(name)
        resolution_row.set_model(resolution_model)
        
        # Set current selection
        for i, (res, name) in enumerate(self.RESOLUTIONS):
            if res == self.resolution:
                resolution_row.set_selected(i)
                break
                
        def on_resolution_changed(row, param):
            selected = row.get_selected()
            if selected < len(self.RESOLUTIONS):
                self.resolution = self.RESOLUTIONS[selected][0]
                self.request_refresh()
                
        resolution_row.connect("notify::selected", on_resolution_changed)
        group.add(resolution_row)
        
        page.add(group)
        return page
