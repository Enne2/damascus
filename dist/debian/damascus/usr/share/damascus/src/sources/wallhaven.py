"""
Wallhaven.cc wallpaper source
"""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
gi.require_version('Soup', '3.0')

from gi.repository import Gtk, Adw, GLib, Gio, Soup, Gdk
import json
from typing import Optional, Callable
from wallpaper_source import WallpaperSource, Wallpaper


class WallhavenSource(WallpaperSource):
    """Wallhaven.cc wallpaper source"""
    
    SORT_OPTIONS = [
        ("date_added", "Date Added"),
        ("relevance", "Relevance"),
        ("random", "Random"),
        ("views", "Views"),
        ("favorites", "Favorites"),
        ("toplist", "Top List"),
    ]
    
    def __init__(self):
        super().__init__()
        self.api_key = ""
        self.query = ""
        self.category_general = True
        self.category_anime = False
        self.category_people = True
        self.purity_sfw = True
        self.purity_sketchy = False
        self.purity_nsfw = False
        self.sort_by = "random"
        self.current_index = 0
        self.current_page = 1
        self.seed = ""
        
    @property
    def id(self) -> str:
        return "wallhaven"
        
    @property
    def title(self) -> str:
        return "Wallhaven"
        
    @property
    def can_refresh(self) -> bool:
        return True
        
    def refresh_async(self, callback: Callable):
        """Fetch wallpaper from Wallhaven API"""
        def on_request_complete(session, result):
            try:
                # Get response
                response = session.send_and_read_finish(result)
                data = response.get_data()
                
                if data:
                    # Parse JSON response
                    response_json = json.loads(data.decode('utf-8'))
                    
                    if 'data' in response_json and len(response_json['data']) > 0:
                        wallpapers = response_json['data']
                        meta = response_json.get('meta', {})
                        
                        # Update seed if provided
                        if 'seed' in meta:
                            self.seed = meta['seed']
                        
                        # Get wallpaper based on sort mode
                        if self.sort_by == "random":
                            wp_data = wallpapers[0]
                        else:
                            # Cycle through results
                            if self.current_index >= len(wallpapers):
                                self.current_index = 0
                                self.current_page += 1
                            wp_data = wallpapers[self.current_index]
                            self.current_index += 1
                        
                        # Create wallpaper object
                        wallpaper = Wallpaper(
                            url=wp_data.get('path', ''),
                            thumbnail_url=wp_data.get('thumbs', {}).get('small', ''),
                            web_url=wp_data.get('url', ''),
                            resolution=wp_data.get('resolution', '')
                        )
                        
                        self.set_current_wallpaper(wallpaper)
                        GLib.idle_add(lambda: callback(self, wallpaper))
                    else:
                        print("No wallpapers found in Wallhaven response")
                        self.show_toast("No wallpapers found")
                        GLib.idle_add(lambda: callback(self, None))
                else:
                    print("Empty response from Wallhaven")
                    GLib.idle_add(lambda: callback(self, None))
                    
            except Exception as e:
                print(f"Error fetching Wallhaven wallpaper: {e}")
                self.show_toast(f"Failed to get wallpaper: {e}")
                GLib.idle_add(lambda: callback(self, None))
        
        # Build query parameters
        params = []
        
        # Categories
        categories = ""
        categories += "1" if self.category_general else "0"
        categories += "1" if self.category_anime else "0"
        categories += "1" if self.category_people else "0"
        params.append(f"categories={categories}")
        
        # Purity
        purity = ""
        purity += "1" if self.purity_sfw else "0"
        purity += "1" if self.purity_sketchy else "0"
        purity += "1" if self.purity_nsfw else "0"
        params.append(f"purity={purity}")
        
        # Screen resolution
        min_width, min_height = self.get_min_screen_resolution()
        if min_width > 0 and min_height > 0:
            params.append(f"atleast={min_width}x{min_height}")
            
            # Aspect ratio
            if min_width > min_height:
                ratio = min_width * 10 // min_height
                aspect = "landscape,"
                if ratio == 13:
                    aspect += "4x3"
                elif ratio == 16:
                    aspect += "16x10"
                elif ratio == 17:
                    aspect += "16x9"
                elif ratio == 23:
                    aspect += "21x9"
                params.append(f"ratios={aspect}")
        
        # Sorting
        params.append(f"sorting={self.sort_by}")
        params.append("order=desc")
        
        # Seed for random
        if self.seed:
            params.append(f"seed={self.seed}")
            
        # Page
        params.append(f"page={self.current_page}")
        
        # Query string
        if self.query:
            params.append(f"q={self.query}")
        
        # Build URL
        query_string = "&".join(params)
        url = f"https://wallhaven.cc/api/v1/search?{query_string}"
        
        # Create HTTP session and request
        session = Soup.Session()
        message = Soup.Message.new("GET", url)
        
        # Add API key if provided
        if self.api_key:
            message.get_request_headers().append("X-API-Key", self.api_key)
        
        # Send request asynchronously
        session.send_and_read_async(message, GLib.PRIORITY_DEFAULT, None, on_request_complete)
        
    def get_min_screen_resolution(self) -> tuple:
        """Get the minimum resolution across all monitors"""
        min_width = 0
        min_height = 0
        display = Gdk.Display.get_default()
        if display:
            monitors = display.get_monitors()
            for i in range(monitors.get_n_items()):
                monitor = monitors.get_item(i)
                if monitor:
                    geometry = monitor.get_geometry()
                    if geometry.width > min_width:
                        min_width = geometry.width
                    if geometry.height > min_height:
                        min_height = geometry.height
        return (min_width, min_height)
        
    def get_preferences_widget(self) -> Optional[Gtk.Widget]:
        """Create preferences widget"""
        page = Adw.PreferencesPage()
        page.set_title("Wallhaven")
        page.set_icon_name("emblem-photos-symbolic")
        
        # API Key group
        api_group = Adw.PreferencesGroup()
        api_group.set_title("API Settings")
        
        api_row = Adw.EntryRow()
        api_row.set_title("API Key")
        api_row.set_text(self.api_key)
        
        def on_api_key_apply(row):
            self.api_key = row.get_text()
            self.request_refresh()
            
        api_row.connect("apply", on_api_key_apply)
        api_group.add(api_row)
        page.add(api_group)
        
        # Search group
        search_group = Adw.PreferencesGroup()
        search_group.set_title("Search Settings")
        
        query_row = Adw.EntryRow()
        query_row.set_title("Search Query")
        query_row.set_text(self.query)
        
        def on_query_apply(row):
            self.query = row.get_text()
            self.current_index = 0
            self.current_page = 1
            self.request_refresh()
            
        query_row.connect("apply", on_query_apply)
        search_group.add(query_row)
        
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
                self.current_page = 1
                self.request_refresh()
                
        sort_row.connect("notify::selected", on_sort_changed)
        search_group.add(sort_row)
        
        page.add(search_group)
        
        # Categories group
        cat_group = Adw.PreferencesGroup()
        cat_group.set_title("Categories")
        
        general_row = Adw.SwitchRow()
        general_row.set_title("General")
        general_row.set_active(self.category_general)
        general_row.connect("notify::active", lambda row, param: self.on_category_changed("general", row.get_active()))
        cat_group.add(general_row)
        
        anime_row = Adw.SwitchRow()
        anime_row.set_title("Anime")
        anime_row.set_active(self.category_anime)
        anime_row.connect("notify::active", lambda row, param: self.on_category_changed("anime", row.get_active()))
        cat_group.add(anime_row)
        
        people_row = Adw.SwitchRow()
        people_row.set_title("People")
        people_row.set_active(self.category_people)
        people_row.connect("notify::active", lambda row, param: self.on_category_changed("people", row.get_active()))
        cat_group.add(people_row)
        
        page.add(cat_group)
        
        # Purity group
        purity_group = Adw.PreferencesGroup()
        purity_group.set_title("Content Rating")
        
        sfw_row = Adw.SwitchRow()
        sfw_row.set_title("SFW (Safe for Work)")
        sfw_row.set_active(self.purity_sfw)
        sfw_row.connect("notify::active", lambda row, param: self.on_purity_changed("sfw", row.get_active()))
        purity_group.add(sfw_row)
        
        sketchy_row = Adw.SwitchRow()
        sketchy_row.set_title("Sketchy")
        sketchy_row.set_active(self.purity_sketchy)
        sketchy_row.connect("notify::active", lambda row, param: self.on_purity_changed("sketchy", row.get_active()))
        purity_group.add(sketchy_row)
        
        nsfw_row = Adw.SwitchRow()
        nsfw_row.set_title("NSFW (Requires API Key)")
        nsfw_row.set_active(self.purity_nsfw)
        nsfw_row.set_sensitive(bool(self.api_key))
        nsfw_row.connect("notify::active", lambda row, param: self.on_purity_changed("nsfw", row.get_active()))
        purity_group.add(nsfw_row)
        
        page.add(purity_group)
        
        return page
        
    def on_category_changed(self, category: str, active: bool):
        """Handle category change"""
        if category == "general":
            self.category_general = active
        elif category == "anime":
            self.category_anime = active
        elif category == "people":
            self.category_people = active
        
        self.current_index = 0
        self.current_page = 1
        self.request_refresh()
        
    def on_purity_changed(self, purity: str, active: bool):
        """Handle purity change"""
        if purity == "sfw":
            self.purity_sfw = active
        elif purity == "sketchy":
            self.purity_sketchy = active
        elif purity == "nsfw":
            self.purity_nsfw = active
            
        self.current_index = 0
        self.current_page = 1
        self.request_refresh()
