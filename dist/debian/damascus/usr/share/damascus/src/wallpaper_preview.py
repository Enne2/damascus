"""
Wallpaper preview widget for PyDamask
Displays current wallpaper from a specific source with metadata
"""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
gi.require_version('Gdk', '4.0')

from gi.repository import Gtk, Adw, GLib, Gio, Gdk
from wallpaper_source import Wallpaper
from typing import Optional
import logging
import urllib.request

# Set up logging
logger = logging.getLogger(__name__)


class WallpaperPreview(Gtk.Box):
    """
    Widget to display wallpaper preview with metadata.
    Binds to a specific source and automatically updates when the source's wallpaper changes.
    """
    
    def __init__(self, source_id: str, application):
        """
        Initialize wallpaper preview bound to a source
        
        Args:
            source_id: ID of the source to bind to (e.g., "bing", "apod")
            application: Main Application instance
        """
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        
        logger.debug(f"🖼️  WallpaperPreview: Initializing for source '{source_id}'")
        
        self.source_id = source_id
        self.app = application
        self.source = application.sources.get(source_id)
        
        if not self.source:
            logger.error(f"🖼️  WallpaperPreview: Source '{source_id}' not found!")
            return
        
        # Setup UI
        self.setup_ui()
        
        # Connect to source's wallpaper changes
        self.source.connect_wallpaper_callback(self.on_wallpaper_changed)
        logger.debug(f"🖼️  WallpaperPreview: Connected to source '{source_id}' callbacks")
        
        # If this is not the active source, trigger a refresh
        active_source_id = application.settings.get_string("active-source")
        if active_source_id != source_id:
            logger.debug(f"🖼️  WallpaperPreview: Not active source, triggering refresh")
            self.source.refresh_async(lambda w: None)
        else:
            # Display current wallpaper if available
            if self.source.current_wallpaper:
                logger.debug(f"🖼️  WallpaperPreview: Displaying existing wallpaper")
                self.display_wallpaper(self.source.current_wallpaper)
        
        logger.debug("✅ WallpaperPreview: Initialization complete")
    
    def setup_ui(self):
        """Create the UI structure"""
        # Wrap in Adw.Clamp for max width
        clamp = Adw.Clamp()
        clamp.set_maximum_size(300)
        
        # Overlay for picture + button
        overlay = Gtk.Overlay()
        
        # Picture stack for smooth transitions
        self.picture_stack = Gtk.Stack()
        self.picture_stack.set_transition_type(Gtk.StackTransitionType.CROSSFADE)
        
        # Two pictures for transition effect
        self.picture1 = Gtk.Picture()
        self.picture1.set_can_shrink(True)
        self.picture1.set_content_fit(Gtk.ContentFit.COVER)
        self.picture1.add_css_class("card")
        self.picture_stack.add_named(self.picture1, "picture1")
        
        self.picture2 = Gtk.Picture()
        self.picture2.set_can_shrink(True)
        self.picture2.set_content_fit(Gtk.ContentFit.COVER)
        self.picture2.add_css_class("card")
        self.picture_stack.add_named(self.picture2, "picture2")
        
        # Placeholder for when no image
        placeholder = self.create_placeholder()
        self.picture_stack.add_named(placeholder, "placeholder")
        self.picture_stack.set_visible_child_name("placeholder")
        
        overlay.set_child(self.picture_stack)
        
        # Open URL button (overlay)
        self.open_button = Gtk.Button()
        self.open_button.set_icon_name("adw-external-link-symbolic")
        self.open_button.set_tooltip_text("Open in Browser")
        self.open_button.set_action_name("win.open-url")
        self.open_button.set_halign(Gtk.Align.END)
        self.open_button.set_valign(Gtk.Align.END)
        self.open_button.set_margin_bottom(12)
        self.open_button.set_margin_end(12)
        self.open_button.add_css_class("osd")
        self.open_button.add_css_class("circular")
        self.open_button.set_visible(False)
        
        overlay.add_overlay(self.open_button)
        
        clamp.set_child(overlay)
        self.append(clamp)
        
        # Title label
        self.title_label = Gtk.Label()
        self.title_label.add_css_class("heading")
        self.title_label.set_margin_top(12)
        self.title_label.set_visible(False)
        self.title_label.set_wrap(True)
        self.title_label.set_selectable(True)
        self.append(self.title_label)
        
        # Description label
        self.description_label = Gtk.Label()
        self.description_label.add_css_class("caption")
        self.description_label.set_wrap(True)
        self.description_label.set_ellipsize(3)  # Pango.EllipsizeMode.END
        self.description_label.set_lines(3)
        self.description_label.set_margin_top(6)
        self.description_label.set_margin_bottom(6)
        self.description_label.set_visible(False)
        self.append(self.description_label)
        
        # Attribution label
        self.attribution_label = Gtk.Label()
        self.attribution_label.add_css_class("caption")
        self.attribution_label.add_css_class("dim-label")
        self.attribution_label.set_margin_top(3)
        self.attribution_label.set_margin_bottom(3)
        self.attribution_label.set_visible(False)
        self.append(self.attribution_label)
    
    def create_placeholder(self):
        """Create placeholder status page"""
        status_page = Adw.StatusPage()
        status_page.set_icon_name("image-missing-symbolic")
        status_page.set_size_request(300, 200)
        return status_page
    
    def on_wallpaper_changed(self, wallpaper: Optional[Wallpaper]):
        """
        Callback when source's current_wallpaper changes
        
        Args:
            wallpaper: The new wallpaper, or None
        """
        logger.info(f"🖼️  WallpaperPreview: Wallpaper changed for {self.source_id}")
        self.display_wallpaper(wallpaper)
    
    def display_wallpaper(self, wallpaper: Optional[Wallpaper]):
        """
        Display wallpaper in the preview
        
        Args:
            wallpaper: The wallpaper to display, or None to show placeholder
        """
        if not wallpaper:
            logger.debug("🖼️  WallpaperPreview: No wallpaper, showing placeholder")
            self.picture_stack.set_visible_child_name("placeholder")
            self.title_label.set_visible(False)
            self.description_label.set_visible(False)
            self.attribution_label.set_visible(False)
            self.open_button.set_visible(False)
            return
        
        logger.debug(f"🖼️  WallpaperPreview: Displaying wallpaper '{wallpaper.title}'")
        
        # Update metadata
        if wallpaper.title:
            self.title_label.set_markup(wallpaper.title)
            self.title_label.set_visible(True)
        else:
            self.title_label.set_visible(False)
        
        if wallpaper.description:
            self.description_label.set_markup(wallpaper.description)
            self.description_label.set_visible(True)
        else:
            self.description_label.set_visible(False)
        
        if wallpaper.attribution:
            self.attribution_label.set_markup(wallpaper.attribution)
            self.attribution_label.set_visible(True)
        else:
            self.attribution_label.set_visible(False)
        
        # Show open button if URL available
        if wallpaper.web_url:
            self.open_button.set_visible(True)
        else:
            self.open_button.set_visible(False)
        
        # Load thumbnail image
        if wallpaper.thumbnail_url:
            self.load_image_async(wallpaper.thumbnail_url)
        else:
            logger.debug("🖼️  WallpaperPreview: No thumbnail URL")
    
    def load_image_async(self, url: str):
        """
        Load image from URL asynchronously
        
        Args:
            url: URL of the image to load
        """
        logger.debug(f"🖼️  WallpaperPreview: Loading image from {url}")
        
        def load_in_thread():
            try:
                # Check if it's a file:// URL
                if url.startswith("file://"):
                    # Load local file
                    file_path = url[7:]  # Remove "file://"
                    from gi.repository import Gio
                    file = Gio.File.new_for_path(file_path)
                    texture = Gdk.Texture.new_from_file(file)
                    GLib.idle_add(lambda: self.display_texture(texture))
                else:
                    # Download from URL
                    response = urllib.request.urlopen(url, timeout=5)
                    image_data = response.read()
                    
                    logger.debug(f"🖼️  WallpaperPreview: Downloaded {len(image_data)} bytes")
                    
                    # Create texture from bytes
                    bytes_obj = GLib.Bytes.new(image_data)
                    texture = Gdk.Texture.new_from_bytes(bytes_obj)
                    
                    logger.debug(f"🖼️  WallpaperPreview: Created texture {texture}")
                    
                    # Return to main thread
                    GLib.idle_add(lambda: self.display_texture(texture))
                    
            except Exception as e:
                logger.error(f"🖼️  WallpaperPreview: Error loading image: {e}")
                GLib.idle_add(lambda: None)
        
        # Run in thread
        import threading
        thread = threading.Thread(target=load_in_thread, daemon=True)
        thread.start()
        logger.debug("🖼️  WallpaperPreview: Started image loading thread")
    
    def display_texture(self, texture):
        """
        Display texture in the picture widget with crossfade
        
        Args:
            texture: Gdk.Texture to display
        """
        if not texture:
            return
        
        logger.debug(f"🖼️  WallpaperPreview: Displaying texture")
        
        # Scale texture to fit within max dimensions
        width = min(300, texture.get_intrinsic_width())
        height = min(200, texture.get_intrinsic_height())
        
        # Create snapshot at scaled size
        snapshot = Gtk.Snapshot()
        texture.snapshot(snapshot, width, height)
        scaled_texture = snapshot.to_paintable(None)
        
        # Alternate between picture1 and picture2 for crossfade effect
        current_child = self.picture_stack.get_visible_child_name()
        
        if current_child == "picture1":
            next_child = "picture2"
            target_picture = self.picture2
        else:
            next_child = "picture1"
            target_picture = self.picture1
        
        target_picture.set_paintable(scaled_texture)
        target_picture.set_size_request(width, height)
        
        # Crossfade to new picture
        self.picture_stack.set_visible_child_name(next_child)
        logger.debug(f"🖼️  WallpaperPreview: Displaying in {next_child}")
        
        return False  # Don't repeat idle callback

