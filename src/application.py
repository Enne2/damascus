"""
Application class for Damascus
"""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

from gi.repository import Gtk, Adw, Gio, GLib
from typing import Dict, Optional, List
import json
import os
from window import DamaskWindow
from wallpaper_source import WallpaperSource, Wallpaper
from sources.none_source import NoneSource
from sources.bing import BingSource
from sources.apod import ApodSource
from sources.wallhaven import WallhavenSource
from sources.earthview import EarthviewSource

# Import trayer for system tray
try:
    from trayer import TrayIcon
    TRAY_AVAILABLE = True
except ImportError:
    TRAY_AVAILABLE = False
    print("⚠️  trayer not available - tray icon disabled")

# Import version information
try:
    from version import __version__, __app_name__, __app_id__
except ImportError:
    # Fallback if version.py doesn't exist yet
    __version__ = "1.0.0"
    __app_name__ = "damascus"
    __app_id__ = "net.enne2.damascus"


class Application(Adw.Application):
    """Main application class"""
    
    APP_ID = __app_id__
    VERSION = __version__
    APP_NAME = __app_name__
    
    def __init__(self):
        super().__init__(
            application_id=self.APP_ID,
            flags=Gio.ApplicationFlags.FLAGS_NONE
        )
        
        self.settings = Gio.Settings.new(self.APP_ID)
        self.current_wallpaper: Optional[Wallpaper] = None
        self.is_refreshing = False
        self.sources: Dict[str, WallpaperSource] = {}
        self.current_source: Optional[WallpaperSource] = None
        self.source_id = 0
        self.skip_window = False
        self.wallpaper_history: List[Wallpaper] = []
        self.max_history = 20
        self.tray = None
        
        # Setup data directory
        self.data_dir = os.path.join(os.path.expanduser('~'), '.damascus')
        self.wallpapers_dir = os.path.join(self.data_dir, 'wallpapers')
        self.history_file = os.path.join(self.data_dir, 'history.json')
        os.makedirs(self.wallpapers_dir, exist_ok=True)
        
        # Set default window icon from file
        self.setup_icon()
        
        # Load history from disk
        self.load_history()
        
        # Set up actions
        self.create_actions()
        
        # Setup system tray
        if TRAY_AVAILABLE:
            self.setup_tray()
        
    def setup_icon(self):
        """Setup application icon"""
        try:
            # Get the icon path relative to the project root
            icon_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'icon.png')
            
            if os.path.exists(icon_path):
                print(f"🎨 Loading application icon from: {icon_path}")
                
                # Load the icon as a GdkPixbuf and set it as default
                from gi.repository import GdkPixbuf, Gtk
                pixbuf = GdkPixbuf.Pixbuf.new_from_file(icon_path)
                
                # Set as default icon for all windows
                Gtk.Window.set_default_icon_name(self.APP_ID)
                
                print(f"✅ Application icon set")
            else:
                print(f"⚠️  Icon file not found at: {icon_path}")
                # Still set the icon name for system icons
                from gi.repository import Gtk
                Gtk.Window.set_default_icon_name(self.APP_ID)
        except Exception as e:
            print(f"⚠️  Error setting up icon: {e}")
    
    def setup_tray(self):
        """Setup system tray icon"""
        try:
            print("🗂️  Setting up system tray icon...")
            
            # Create tray icon with Damascus icon
            self.tray = TrayIcon(
                app_id=self.APP_ID,
                title="Damascus - Wallpaper Manager",
                icon_name=self.APP_ID  # Use Damascus icon
            )
            
            # Set left-click to toggle window
            self.tray.set_left_click(self.toggle_window)
            
            # Add menu items
            self.tray.add_menu_item("Show Window", callback=self.show_window)
            self.tray.add_menu_item("Hide Window", callback=self.hide_window)
            self.tray.add_menu_separator()
            self.tray.add_menu_item("Refresh Wallpaper", callback=lambda: self.on_refresh(None, None))
            self.tray.add_menu_separator()
            self.tray.add_menu_item("Preferences", callback=lambda: self.on_preferences(None, None))
            self.tray.add_menu_item("About Damascus", callback=lambda: self.on_about(None, None))
            self.tray.add_menu_separator()
            self.tray.add_menu_item("Quit", callback=self.quit)
            
            # Setup tray (must be called before app.run())
            self.tray.setup()
            
            print("✅ System tray icon setup complete")
        except Exception as e:
            print(f"⚠️  Error setting up tray icon: {e}")
            self.tray = None
    
    def toggle_window(self):
        """Toggle window visibility"""
        window = self.props.active_window
        if window:
            if window.is_visible():
                window.hide()
                print("🙈 Window hidden to tray")
            else:
                window.present()
                print("👁️  Window shown from tray")
    
    def show_window(self):
        """Show window from tray"""
        window = self.props.active_window
        if window:
            window.present()
            print("👁️  Window shown from tray")
    
    def hide_window(self):
        """Hide window to tray"""
        window = self.props.active_window
        if window:
            window.hide()
            print("🙈 Window hidden to tray")
        
    def create_actions(self):
        """Create application actions"""
        # Refresh action
        refresh_action = Gio.SimpleAction.new("refresh", None)
        refresh_action.connect("activate", self.on_refresh)
        self.add_action(refresh_action)
        
        # About action
        about_action = Gio.SimpleAction.new("about", None)
        about_action.connect("activate", self.on_about)
        self.add_action(about_action)
        
        # Preferences action
        prefs_action = Gio.SimpleAction.new("preferences", None)
        prefs_action.connect("activate", self.on_preferences)
        self.add_action(prefs_action)
        
        # Quit action
        quit_action = Gio.SimpleAction.new("quit", None)
        quit_action.connect("activate", lambda *_: self.quit())
        self.add_action(quit_action)
        
        # Auto-refresh toggle action
        autorefresh_action = Gio.SimpleAction.new_stateful(
            "enable-automatic-refresh",
            None,
            GLib.Variant.new_boolean(self.settings.get_boolean("enable-automatic-refresh"))
        )
        autorefresh_action.connect("activate", self.on_toggle_autorefresh)
        self.add_action(autorefresh_action)
        
        # Keyboard shortcuts
        self.set_accels_for_action("app.preferences", ["<primary>comma"])
        self.set_accels_for_action("app.quit", ["<primary>q"])
        self.set_accels_for_action("app.refresh", ["<primary>r"])
        self.set_accels_for_action("window.close", ["<primary>w"])
        
    def do_startup(self):
        """Called when the application starts"""
        Adw.Application.do_startup(self)
        
        # Initialize wallpaper sources
        self.init_sources()
        
        # Connect to settings changes
        self.settings.connect("changed::refresh-interval", self.on_refresh_interval_changed)
        self.settings.connect("changed::active-source", self.on_active_source_changed)
        
        # Set up the active source
        self.on_active_source_changed()
        
    def load_history(self):
        """Load wallpaper history from disk"""
        try:
            if os.path.exists(self.history_file):
                print(f"📂 Loading history from {self.history_file}")
                with open(self.history_file, 'r') as f:
                    history_data = json.load(f)
                
                # Convert dict back to Wallpaper objects
                self.wallpaper_history = []
                for item in history_data:
                    wallpaper = Wallpaper(
                        url=item.get('url', ''),
                        thumbnail_url=item.get('thumbnail_url', ''),
                        title=item.get('title', ''),
                        description=item.get('description', ''),
                        web_url=item.get('web_url', ''),
                        resolution=item.get('resolution', '')
                    )
                    self.wallpaper_history.append(wallpaper)
                
                print(f"✅ Loaded {len(self.wallpaper_history)} wallpapers from history")
        except Exception as e:
            print(f"⚠️  Error loading history: {e}")
            self.wallpaper_history = []
    
    def save_history(self):
        """Save wallpaper history to disk"""
        try:
            print(f"💾 Saving history to {self.history_file}")
            
            # Convert Wallpaper objects to dict
            history_data = []
            for wallpaper in self.wallpaper_history:
                history_data.append({
                    'url': wallpaper.url,
                    'thumbnail_url': wallpaper.thumbnail_url,
                    'title': wallpaper.title,
                    'description': wallpaper.description,
                    'web_url': wallpaper.web_url,
                    'resolution': wallpaper.resolution
                })
            
            with open(self.history_file, 'w') as f:
                json.dump(history_data, f, indent=2)
            
            print(f"✅ Saved {len(history_data)} wallpapers to history")
        except Exception as e:
            print(f"❌ Error saving history: {e}")
    
    def init_sources(self):
        """Initialize all wallpaper sources"""
        # None source (no wallpaper)
        none_source = NoneSource()
        self.sources[none_source.id] = none_source
        
        # Bing wallpaper of the day
        bing_source = BingSource()
        self.sources[bing_source.id] = bing_source
        
        # NASA APOD
        apod_source = ApodSource()
        self.sources[apod_source.id] = apod_source
        
        # Google Earth View
        earthview_source = EarthviewSource()
        self.sources[earthview_source.id] = earthview_source
        
        # Wallhaven
        wallhaven_source = WallhavenSource()
        self.sources[wallhaven_source.id] = wallhaven_source
        
    def do_activate(self):
        """Called when the application is activated"""
        if not self.skip_window:
            win = self.props.active_window
            if not win:
                win = DamaskWindow(application=self)
            win.present()
        self.skip_window = False
        
    def on_refresh(self, action, param):
        """Handle refresh action"""
        if self.source_id > 0:
            # Reset timer
            GLib.source_remove(self.source_id)
            self.attach_timer()
        self.refresh_current_source()
        
    def on_about(self, action, param):
        """Show about dialog"""
        about = Adw.AboutDialog(
            application_name="Damascus",
            application_icon=self.APP_ID,
            developer_name="Matteo Benedetto",
            version=self.VERSION,
            developers=["Matteo Benedetto (Enne2) https://github.com/Enne2"],
            copyright="© 2025 Matteo Benedetto",
            license_type=Gtk.License.GPL_3_0,
            website="https://github.com/Enne2/damascus",
            issue_url="https://github.com/Enne2/damascus/issues",
            comments="Automatic wallpaper manager for GNOME with multiple sources.\n\nPorted in python and enhanced from the original Damask application."
        )
        about.present(self.props.active_window)
        
    def on_preferences(self, action, param):
        """Show preferences dialog"""
        from preferences import PreferencesWindow
        
        prefs = PreferencesWindow(application=self)
        prefs.present(self.props.active_window)
        
    def on_toggle_autorefresh(self, action, param):
        """Toggle automatic refresh"""
        state = action.get_state()
        new_state = not state.get_boolean()
        action.set_state(GLib.Variant.new_boolean(new_state))
        self.settings.set_boolean("enable-automatic-refresh", new_state)
        
        if new_state:
            print("✅ Auto-refresh enabled")
            self.attach_timer()
        else:
            print("⏸️  Auto-refresh disabled")
            self.detach_timer()
        
        # Update window UI
        window = self.props.active_window
        if window and hasattr(window, 'update_ui_state'):
            window.update_ui_state()
            
    def on_refresh_interval_changed(self, settings, key):
        """Called when refresh interval changes"""
        self.detach_timer()
        self.attach_timer()
        
    def on_active_source_changed(self, *args):
        """Called when active source changes"""
        print(f"Active source changed")
        
        # Disconnect old source
        if self.current_source:
            print(f"Disabling {self.current_source.id}")
            self.current_source.disconnect_signals()
            self.detach_timer()
            
        # Get new source
        source_id = self.settings.get_string("active-source")
        self.current_source = self.sources.get(source_id)
        
        if self.current_source:
            self.is_refreshing = False
            print(f"Enabling {self.current_source.id}")
            self.attach_timer()
            self.current_source.connect_signals(
                self.refresh_current_source,
                self.show_toast
            )
            self.refresh_current_source()
            
    def attach_timer(self):
        """Attach the refresh timer"""
        # First detach any existing timer
        self.detach_timer()
        
        if not self.settings.get_boolean("enable-automatic-refresh"):
            print("⏸️  Auto-refresh disabled - not installing timer")
            return
        
        if not self.current_source or not self.current_source.can_refresh:
            print("⏸️  Current source cannot refresh - not installing timer")
            return
            
        interval = self.settings.get_int("refresh-interval")
        print(f"⏰ Attaching auto-refresh timer: {interval} seconds ({interval//60} minutes)")
        self.source_id = GLib.timeout_add_seconds(interval, self.on_timer_callback)
        print(f"✅ Timer installed with ID: {self.source_id}")
        
    def detach_timer(self):
        """Detach the refresh timer"""
        if self.source_id > 0:
            print(f"⏹️  Removing timer with ID: {self.source_id}")
            GLib.source_remove(self.source_id)
            self.source_id = 0
            
    def on_timer_callback(self):
        """Called when the timer fires"""
        print("⏰ Timer callback - auto-refreshing and setting wallpaper")
        
        # Refresh and automatically set as wallpaper
        if self.current_source and not self.is_refreshing:
            self.is_refreshing = True
            self.emit_refresh_state_changed()
            
            def on_auto_refresh_complete(source, result):
                try:
                    wallpaper = source.refresh_finish(result)
                    if wallpaper:
                        print(f"✨ Auto-refresh got new wallpaper: {wallpaper.title}")
                        self.set_wallpaper(wallpaper)
                        
                        # Automatically set as background when auto-refreshing
                        self.set_wallpaper_as_background(wallpaper)
                    else:
                        print("⚠️  No wallpaper retrieved from auto-refresh")
                except Exception as e:
                    print(f"❌ Error in auto-refresh: {e}")
                    import traceback
                    traceback.print_exc()
                finally:
                    self.is_refreshing = False
                    self.emit_refresh_state_changed()
            
            self.current_source.refresh_async(on_auto_refresh_complete)
        
        return True  # Continue timer
        
    def refresh_current_source(self, *args):
        """Refresh the current wallpaper source"""
        if not self.current_source or self.is_refreshing:
            return
            
        self.is_refreshing = True
        self.emit_refresh_state_changed()
        
        # Refresh asynchronously
        def on_refresh_complete(source, result):
            try:
                wallpaper = source.refresh_finish(result)
                if wallpaper:
                    self.set_wallpaper(wallpaper)
                else:
                    print("No wallpaper retrieved")
                    self.current_wallpaper = None
            except Exception as e:
                print(f"Error refreshing: {e}")
                self.show_toast(f"Failed to get wallpaper: {e}")
            finally:
                self.is_refreshing = False
                self.emit_refresh_state_changed()
                
        self.current_source.refresh_async(on_refresh_complete)
        
    def emit_refresh_state_changed(self):
        """Emit a signal that refresh state changed"""
        window = self.props.active_window
        if window and hasattr(window, 'on_refresh_state_changed'):
            window.on_refresh_state_changed()
        
    def set_wallpaper(self, wallpaper: Wallpaper):
        """Set the current wallpaper (internal tracking only - does NOT add to history)"""
        print(f"🖼️  SET_WALLPAPER: {wallpaper.title or 'Untitled'}")
        self.current_wallpaper = wallpaper
        
        # NOTE: This does NOT add to history anymore
        # History is only updated when user explicitly clicks "Set as Wallpaper" button
        # which calls set_wallpaper_as_background()
    
    def set_wallpaper_as_background(self, wallpaper: Wallpaper):
        """
        Actually set the wallpaper as system background (GNOME)
        This is called when user clicks the Set as Wallpaper button
        Also adds to history and saves to disk
        """
        print(f"=" * 60)
        print(f"🎨 SET_WALLPAPER_AS_BACKGROUND CALLED")
        print(f"   URL: {wallpaper.url}")
        
        try:
            import subprocess
            from urllib.request import urlopen
            import time
            
            # Download the wallpaper
            print(f"📥 Downloading wallpaper from {wallpaper.url}...")
            
            with urlopen(wallpaper.url) as response:
                data = response.read()
                print(f"✅ Downloaded {len(data)} bytes")
            
            # Determine file extension
            ext = '.jpg'
            if wallpaper.url.endswith('.png'):
                ext = '.png'
            elif wallpaper.url.endswith('.webp'):
                ext = '.webp'
            
            # Create filename from title or use timestamp
            if wallpaper.title:
                # Sanitize filename
                filename = "".join(c for c in wallpaper.title if c.isalnum() or c in (' ', '-', '_')).strip()
                filename = filename[:50]  # Limit length
            else:
                filename = f"wallpaper_{int(time.time())}"
            
            filepath = os.path.join(self.wallpapers_dir, f"{filename}{ext}")
            
            # If file exists, add number
            counter = 1
            while os.path.exists(filepath):
                filepath = os.path.join(self.wallpapers_dir, f"{filename}_{counter}{ext}")
                counter += 1
            
            print(f"💾 Saving to: {filepath}")
            with open(filepath, 'wb') as f:
                f.write(data)
            
            # Convert to file:// URI
            file_uri = f"file://{filepath}"
            print(f"🔗 File URI: {file_uri}")
            
            # Try setting via gsettings
            print(f"🎨 Setting GNOME wallpaper via gsettings...")
            
            result = subprocess.run(
                ['gsettings', 'set', 'org.gnome.desktop.background', 'picture-uri', file_uri],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print(f"✅ Successfully set wallpaper (light mode)")
            else:
                print(f"❌ Failed to set wallpaper")
                print(f"   stderr: {result.stderr}")
                raise Exception(f"gsettings failed: {result.stderr}")
            
            # Also set dark mode variant
            result_dark = subprocess.run(
                ['gsettings', 'set', 'org.gnome.desktop.background', 'picture-uri-dark', file_uri],
                capture_output=True,
                text=True
            )
            
            if result_dark.returncode == 0:
                print(f"✅ Successfully set wallpaper (dark mode)")
            
            # NOW add to history (only when successfully set as wallpaper)
            print(f"📝 Adding to history...")
            if wallpaper not in self.wallpaper_history:
                self.wallpaper_history.insert(0, wallpaper)
                # Keep only max_history items
                if len(self.wallpaper_history) > self.max_history:
                    self.wallpaper_history = self.wallpaper_history[:self.max_history]
                
                # Save history to disk
                self.save_history()
                
                # Notify window to update carousel
                window = self.props.active_window
                if window and hasattr(window, 'update_history_carousel'):
                    GLib.idle_add(window.update_history_carousel)
            
            print(f"🎉 Wallpaper set successfully!")
            self.show_toast(f"Wallpaper saved: {os.path.basename(filepath)}")
            
        except FileNotFoundError:
            print(f"⚠️  gsettings command not found - not running GNOME?")
            self.show_toast("Error: gsettings not found (not running GNOME?)")
        except Exception as e:
            print(f"❌ Error setting wallpaper: {e}")
            import traceback
            traceback.print_exc()
            self.show_toast(f"Error setting wallpaper: {str(e)}")
        
        print(f"=" * 60)
        
    def show_toast(self, message: str):
        """Show a toast message"""
        window = self.props.active_window
        if window and hasattr(window, 'show_toast'):
            window.show_toast(message)
