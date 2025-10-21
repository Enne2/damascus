"""
Base classes for wallpaper sources
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional, Callable
import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, GLib


@dataclass
class Wallpaper:
    """Represents a wallpaper with metadata"""
    url: str
    thumbnail_url: Optional[str] = None
    web_url: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    resolution: Optional[str] = None
    attribution: Optional[str] = None


class WallpaperSource(ABC):
    """Abstract base class for wallpaper sources"""
    
    def __init__(self):
        self.current_wallpaper: Optional[Wallpaper] = None
        self._wallpaper_callbacks: list[Callable] = []
        self._request_refresh_callback: Optional[Callable] = None
        self._toast_callback: Optional[Callable] = None
        
    @property
    @abstractmethod
    def id(self) -> str:
        """Unique identifier for the source"""
        pass
        
    @property
    @abstractmethod
    def title(self) -> str:
        """Display name for the source"""
        pass
        
    @property
    @abstractmethod
    def can_refresh(self) -> bool:
        """Whether the source supports refreshing"""
        pass
        
    @abstractmethod
    def refresh_async(self, callback: Callable):
        """
        Asynchronously refresh and fetch a new wallpaper
        
        Args:
            callback: Called with (wallpaper) when refresh completes
        """
        pass
        
    def refresh_finish(self, result) -> Optional[Wallpaper]:
        """
        Finish the asynchronous refresh operation
        
        Args:
            result: Result from the async operation
            
        Returns:
            The new wallpaper, or None if refresh failed
        """
        return result
        
    def get_preferences_widget(self) -> Optional[Gtk.Widget]:
        """
        Return a preferences widget for this source
        
        Returns:
            A GTK widget for source-specific preferences, or None
        """
        return None
        
    def connect_signals(self, refresh_callback: Callable, toast_callback: Callable):
        """
        Connect signal callbacks
        
        Args:
            refresh_callback: Called when the source requests a refresh
            toast_callback: Called when the source wants to show a toast message
        """
        self._request_refresh_callback = refresh_callback
        self._toast_callback = toast_callback
        
    def disconnect_signals(self):
        """Disconnect signal callbacks"""
        self._request_refresh_callback = None
        self._toast_callback = None
        
    def request_refresh(self):
        """Request a wallpaper refresh"""
        if self._request_refresh_callback:
            self._request_refresh_callback()
            
    def show_toast(self, message: str):
        """Show a toast message"""
        if self._toast_callback:
            self._toast_callback(message)
    
    def connect_wallpaper_callback(self, callback: Callable):
        """
        Register a callback for wallpaper changes
        
        Args:
            callback: Called with (wallpaper) when current_wallpaper changes
        """
        self._wallpaper_callbacks.append(callback)
    
    def disconnect_wallpaper_callbacks(self):
        """Remove all wallpaper change callbacks"""
        self._wallpaper_callbacks.clear()
    
    def set_current_wallpaper(self, wallpaper: Optional[Wallpaper]):
        """
        Set the current wallpaper and notify all listeners
        
        Args:
            wallpaper: The new wallpaper, or None
        """
        self.current_wallpaper = wallpaper
        for callback in self._wallpaper_callbacks:
            callback(wallpaper)
