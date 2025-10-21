"""
Main window for PyDamask
"""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
gi.require_version('GdkPixbuf', '2.0')

from gi.repository import Gtk, Adw, Gio, GLib, Gdk, GdkPixbuf
from typing import Optional
import logging
import threading
from urllib.request import urlopen

# Set up logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)


class DamaskWindow(Adw.ApplicationWindow):
    """Main application window"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        
        logger.info("🪟 DamaskWindow: Initializing")
        
        self.set_default_size(620, 640)
        self.set_size_request(360, 300)
        self.set_title("Damascus")
        
        # Set window icon
        self.set_icon_name("net.enne2.damascus")
        
        # Connect close request to hide window instead of destroy
        self.connect("close-request", self.on_close_request)
        
        # Get application reference FIRST
        self.app = self.get_application()
        logger.debug(f"🪟 DamaskWindow: Got app reference {self.app}")
        
        # Track current source and preview
        self.current_source = None
        self.current_preview = None
        
        # Create the UI
        self.setup_ui()
        logger.info("✅ DamaskWindow: Initialization complete")
    
    def on_close_request(self, window):
        """Handle window close request - hide instead of destroy"""
        if hasattr(self.app, 'tray') and self.app.tray is not None:
            # Tray is available, hide window
            logger.info("🙈 Window close button clicked - hiding to tray")
            window.hide()
            return True  # Prevent default close behavior
        else:
            # No tray, allow normal close
            logger.info("❌ Window close button clicked - no tray, closing normally")
            return False  # Allow default close behavior
            
    def setup_ui(self):
        """Set up the user interface"""
        logger.debug("🪟 DamaskWindow.setup_ui: Starting")
        
        # Create toast overlay
        self.toast_overlay = Adw.ToastOverlay()
        logger.debug("🪟 DamaskWindow.setup_ui: Created toast overlay")
        
        # Create main content box
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        logger.debug("🪟 DamaskWindow.setup_ui: Created main box")
        
        # Create toolbar view
        toolbar_view = Adw.ToolbarView()
        toolbar_view.set_extend_content_to_bottom_edge(True)
        logger.debug("🪟 DamaskWindow.setup_ui: Created toolbar view")
        
        # Create header bar
        header = Adw.HeaderBar()
        
        # Source dropdown
        self.sources_dropdown = Gtk.DropDown()
        self.sources_dropdown.add_css_class("flat")
        header.set_title_widget(self.sources_dropdown)
        
        # Set as Wallpaper button
        self.set_wallpaper_button = Gtk.Button()
        self.set_wallpaper_button.set_icon_name("emblem-ok-symbolic")
        self.set_wallpaper_button.set_tooltip_text("Set as Wallpaper")
        self.set_wallpaper_button.connect("clicked", self.on_set_wallpaper_clicked)
        self.set_wallpaper_button.add_css_class("suggested-action")
        header.pack_end(self.set_wallpaper_button)
        
        # Refresh button with spinner stack
        self.refresh_stack = Gtk.Stack()
        self.refresh_stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        
        # Refresh button
        self.refresh_button = Gtk.Button()
        self.refresh_button.set_icon_name("view-refresh-symbolic")
        self.refresh_button.set_tooltip_text("Refresh")
        self.refresh_button.set_action_name("app.refresh")
        self.refresh_stack.add_named(self.refresh_button, "sensitive")
        
        # Spinner
        spinner_box = Gtk.Box()
        spinner = Gtk.Spinner()
        spinner.set_spinning(True)
        spinner_box.append(spinner)
        self.refresh_stack.add_named(spinner_box, "spinner")
        
        header.pack_end(self.refresh_stack)
        
        # Menu button
        menu_button = Gtk.MenuButton()
        menu_button.set_icon_name("open-menu-symbolic")
        menu_button.set_tooltip_text("Main Menu")
        menu_button.set_primary(True)
        menu_button.set_menu_model(self.create_menu())
        header.pack_end(menu_button)
        
        toolbar_view.add_top_bar(header)
        
        # Create content area
        content_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        
        # Banner for auto-refresh warning
        self.banner = Adw.Banner()
        self.banner.set_title("Automatic refresh is disabled")
        self.banner.set_button_label("Enable")
        self.banner.set_action_name("app.enable-automatic-refresh")
        content_box.append(self.banner)
        
        # Source content area
        self.source_content = Adw.Bin()
        self.source_content.set_vexpand(True)
        self.source_content.set_valign(Gtk.Align.CENTER)
        
        # Create placeholder
        placeholder = self.create_placeholder()
        self.source_content.set_child(placeholder)
        
        content_box.append(self.source_content)
        
        # History carousel at the bottom
        self.history_clamp = Adw.Clamp()
        self.history_clamp.set_maximum_size(800)
        
        history_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        history_box.set_margin_top(6)
        history_box.set_margin_bottom(6)
        history_box.set_margin_start(12)
        history_box.set_margin_end(12)
        
        history_label = Gtk.Label()
        history_label.set_markup("<span>Recent</span>")
        history_label.set_xalign(0)
        history_label.add_css_class("dim-label")
        history_box.append(history_label)
        
        # Scrolled window for horizontal scrolling thumbnails
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.NEVER)
        scrolled.set_size_request(-1, 70)
        
        # Horizontal box to contain thumbnails
        self.history_thumbnails_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        scrolled.set_child(self.history_thumbnails_box)
        
        history_box.append(scrolled)
        
        self.history_clamp.set_child(history_box)
        content_box.append(self.history_clamp)
        
        toolbar_view.set_content(content_box)
        main_box.append(toolbar_view)
        
        self.toast_overlay.set_child(main_box)
        self.set_content(self.toast_overlay)
        
        # Initialize sources dropdown
        self.init_sources_dropdown()
        
        # Load history carousel
        self.update_history_carousel()
        
        # Update UI state
        self.update_ui_state()
        
        # Connect to settings changes
        if self.app:
            self.app.settings.connect("changed::enable-automatic-refresh", 
                                     lambda *args: self.update_ui_state())
        
    def create_menu(self) -> Gio.Menu:
        """Create the main menu"""
        menu = Gio.Menu()
        
        # First section - auto refresh
        section1 = Gio.Menu()
        section1.append("Refresh Automatically", "app.enable-automatic-refresh")
        menu.append_section(None, section1)
        
        # Second section - app actions
        section2 = Gio.Menu()
        section2.append("_Preferences", "app.preferences")
        section2.append("_Keyboard Shortcuts", "win.show-help-overlay")
        section2.append("_About Damascus", "app.about")
        section2.append("_Quit", "app.quit")
        menu.append_section(None, section2)
        
        return menu
        
    def create_placeholder(self) -> Gtk.Widget:
        """Create placeholder widget"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        box.set_valign(Gtk.Align.CENTER)
        box.set_halign(Gtk.Align.CENTER)
        
        # Icon
        icon = Gtk.Image()
        icon.set_from_icon_name("image-x-generic-symbolic")
        icon.set_pixel_size(64)
        icon.add_css_class("dim-label")
        box.append(icon)
        
        # Label
        label = Gtk.Label()
        label.set_markup("<b>No wallpaper selected</b>")
        label.add_css_class("dim-label")
        box.append(label)
        
        return box
        
    def init_sources_dropdown(self):
        """Initialize the sources dropdown"""
        logger.debug("🪟 DamaskWindow.init_sources_dropdown: Starting")
        
        if not self.app:
            logger.error("🪟 DamaskWindow.init_sources_dropdown: No app reference!")
            return
            
        # Create string list for sources
        source_list = Gtk.StringList()
        
        # Add sources (sorted alphabetically except "None" first)
        sources_sorted = sorted(
            self.app.sources.values(),
            key=lambda s: (s.id != "none", s.title)
        )
        
        logger.debug(f"🪟 DamaskWindow.init_sources_dropdown: Found {len(sources_sorted)} sources: {[s.title for s in sources_sorted]}")
        
        for source in sources_sorted:
            source_list.append(source.title)
            logger.debug(f"  - Added source: {source.title} ({source.id})")
            
        self.sources_dropdown.set_model(source_list)
        logger.debug("🪟 DamaskWindow.init_sources_dropdown: Set model")
        
        # Set current selection and initial preview
        active_source_id = self.app.settings.get_string("active-source")
        logger.debug(f"🪟 DamaskWindow.init_sources_dropdown: Active source from settings: {active_source_id}")
        
        initial_source = None
        for i, source in enumerate(sources_sorted):
            if source.id == active_source_id:
                self.sources_dropdown.set_selected(i)
                initial_source = source
                logger.debug(f"🪟 DamaskWindow.init_sources_dropdown: Selected index {i} ({source.title})")
                break
                
        # Connect selection changed
        self.sources_dropdown.connect("notify::selected", self.on_source_selected)
        logger.debug("🪟 DamaskWindow.init_sources_dropdown: Connected selection signal")
        
        # Store sources list for reference
        self.sources_list = sources_sorted
        
        # Set up initial source content
        if initial_source:
            logger.debug(f"🪟 DamaskWindow.init_sources_dropdown: Setting up initial preview for {initial_source.id}")
            self.update_source_content(initial_source)
        
        logger.info("✅ DamaskWindow.init_sources_dropdown: Complete")
        
    def on_source_selected(self, dropdown, param):
        """Handle source selection change"""
        logger.debug("🪟 DamaskWindow.on_source_selected: Called")
        
        if not self.app:
            logger.error("🪟 DamaskWindow.on_source_selected: No app reference!")
            return
            
        selected = dropdown.get_selected()
        logger.debug(f"🪟 DamaskWindow.on_source_selected: Selected index {selected}")
        
        if selected < len(self.sources_list):
            source = self.sources_list[selected]
            current_id = self.app.settings.get_string("active-source")
            logger.debug(f"🪟 DamaskWindow.on_source_selected: {source.title} ({source.id}), current={current_id}")
            
            if source.id != current_id:
                logger.info(f"🪟 DamaskWindow.on_source_selected: Changing to {source.id}")
                self.app.settings.set_string("active-source", source.id)
                self.update_source_content(source)
            else:
                logger.debug("🪟 DamaskWindow.on_source_selected: Already selected")
                
    def update_source_content(self, source):
        """Update the source content area"""
        logger.debug(f"🪟 DamaskWindow.update_source_content: Updating for {source.id}")
        
        # Import WallpaperPreview here to avoid circular imports
        from wallpaper_preview import WallpaperPreview
        
        # Create wallpaper preview widget bound to this source
        self.current_preview = WallpaperPreview(source.id, self.app)
        logger.debug(f"🪟 DamaskWindow.update_source_content: Created WallpaperPreview for {source.id}")
        
        # Store current source for wallpaper updates
        self.current_source = source
        logger.debug(f"🪟 DamaskWindow.update_source_content: Stored source reference")
        
        # Set it as the current content
        self.source_content.set_child(self.current_preview)
        
        # Note: No need to manually display wallpaper - WallpaperPreview automatically
        # displays the current wallpaper from the source via its callback binding
        
        # Update refresh button visibility
        self.refresh_stack.set_visible(source.can_refresh)
        logger.debug(f"🪟 DamaskWindow.update_source_content: Refresh button visible={source.can_refresh}")
        logger.info(f"✅ DamaskWindow.update_source_content: Complete")
        
    def update_ui_state(self):
        """Update UI state based on settings"""
        if not self.app:
            return
            
        # Update banner visibility
        auto_refresh = self.app.settings.get_boolean("enable-automatic-refresh")
        self.banner.set_revealed(not auto_refresh)
        
    def on_refresh_state_changed(self):
        """Handle refresh state changes"""
        logger.debug("🪟 DamaskWindow.on_refresh_state_changed: Called")
        
        if not self.app:
            logger.error("🪟 DamaskWindow.on_refresh_state_changed: No app reference!")
            return
            
        logger.debug(f"🪟 DamaskWindow.on_refresh_state_changed: is_refreshing={self.app.is_refreshing}")
        
        if self.app.is_refreshing:
            logger.debug("🪟 DamaskWindow.on_refresh_state_changed: Showing spinner")
            self.refresh_stack.set_visible_child_name("spinner")
            self.refresh_button.set_sensitive(False)
        else:
            logger.debug("🪟 DamaskWindow.on_refresh_state_changed: Showing refresh button")
            self.refresh_stack.set_visible_child_name("sensitive")
            self.refresh_button.set_sensitive(True)
            
    def on_set_wallpaper_clicked(self, button):
        """Handle Set as Wallpaper button click"""
        logger.info("=" * 60)
        logger.info("🪟 DamaskWindow.on_set_wallpaper_clicked: Button clicked")
        
        if not self.app:
            logger.error("❌ No app reference!")
            self.show_toast("Error: No application reference")
            return
        
        if not self.app.current_wallpaper:
            logger.warning("⚠️  No current wallpaper to set")
            self.show_toast("No wallpaper to set")
            return
        
        # Get the current wallpaper
        wallpaper = self.app.current_wallpaper
        logger.info(f"📸 Current wallpaper: {wallpaper.title or 'Untitled'}")
        logger.info(f"   URL: {wallpaper.url}")
        
        # Call the application's set_wallpaper_as_background to actually set it
        logger.info("🔄 Calling app.set_wallpaper_as_background()...")
        
        # Run in thread to avoid blocking UI
        import threading
        def set_wallpaper_thread():
            self.app.set_wallpaper_as_background(wallpaper)
        
        thread = threading.Thread(target=set_wallpaper_thread, daemon=True)
        thread.start()
        
        self.show_toast(f"Setting wallpaper: {wallpaper.title or 'Untitled'}")
        logger.info("=" * 60)
    
    def update_history_carousel(self):
        """Update the history carousel with recent wallpapers"""
        logger.debug("🪟 DamaskWindow.update_history_carousel: Updating")
        
        if not self.app:
            return
        
        # Clear existing thumbnails
        while True:
            child = self.history_thumbnails_box.get_first_child()
            if child is None:
                break
            self.history_thumbnails_box.remove(child)
        
        # Add history items
        for wallpaper in self.app.wallpaper_history:
            # Create a clickable picture for each wallpaper
            frame = Gtk.Frame()
            frame.add_css_class("card")
            frame.set_size_request(100, 60)  # Fixed small size for thumbnails
            
            overlay = Gtk.Overlay()
            
            picture = Gtk.Picture()
            picture.set_can_shrink(True)
            picture.set_content_fit(Gtk.ContentFit.COVER)
            
            # Load thumbnail asynchronously
            if wallpaper.thumbnail_url:
                self.load_thumbnail_async(picture, wallpaper.thumbnail_url)
            
            overlay.set_child(picture)
            
            # Add click handler to restore this wallpaper
            gesture = Gtk.GestureClick()
            gesture.connect("pressed", lambda g, n, x, y, w=wallpaper: self.on_history_item_clicked(w))
            overlay.add_controller(gesture)
            
            frame.set_child(overlay)
            self.history_thumbnails_box.append(frame)
        
        logger.info(f"🪟 DamaskWindow.update_history_carousel: Added {len(self.app.wallpaper_history)} items")
    
    def on_history_item_clicked(self, wallpaper):
        """Handle click on history carousel item - directly apply as wallpaper"""
        logger.info(f"🪟 DamaskWindow.on_history_item_clicked: Clicked {wallpaper.title}")
        
        # Directly set as wallpaper without showing in preview
        def set_wallpaper_thread():
            self.app.set_wallpaper_as_background(wallpaper)
        
        thread = threading.Thread(target=set_wallpaper_thread, daemon=True)
        thread.start()
        
        self.show_toast(f"Setting wallpaper: {wallpaper.title or 'Untitled'}")
    
    def load_thumbnail_async(self, picture, url):
        """Load thumbnail image asynchronously"""
        def load_image():
            try:
                with urlopen(url) as response:
                    data = response.read()
                    
                def set_image():
                    try:
                        input_stream = Gio.MemoryInputStream.new_from_data(data, None)
                        pixbuf = GdkPixbuf.Pixbuf.new_from_stream(input_stream, None)
                        texture = Gdk.Texture.new_for_pixbuf(pixbuf)
                        picture.set_paintable(texture)
                    except Exception as e:
                        logger.error(f"Error creating texture: {e}")
                
                GLib.idle_add(set_image)
            except Exception as e:
                logger.error(f"Error loading thumbnail: {e}")
        
        thread = threading.Thread(target=load_image, daemon=True)
        thread.start()
    
    def show_toast(self, message: str):
        """Show a toast message"""
        logger.info(f"🪟 DamaskWindow.show_toast: {message}")
        toast = Adw.Toast.new(message)
        self.toast_overlay.add_toast(toast)
