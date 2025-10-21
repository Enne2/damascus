"""
Preferences window for PyDamask
"""

import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')

from gi.repository import Gtk, Adw, Gio


class PreferencesWindow(Adw.PreferencesDialog):
    """Preferences dialog for PyDamask"""
    
    def __init__(self, application, **kwargs):
        super().__init__(**kwargs)
        
        self.app = application
        self.settings = application.settings
        
        self.set_title("Preferences")
        
        # Create preferences page
        page = Adw.PreferencesPage()
        
        # General group
        general_group = Adw.PreferencesGroup()
        general_group.set_title("General")
        
        # Refresh interval combo row
        self.refresh_interval = Adw.ComboRow()
        self.refresh_interval.set_title("Refresh Interval")
        
        # Create string list for intervals
        intervals_model = Gtk.StringList()
        intervals = [
            "30 seconds",
            "1 minute",
            "5 minutes",
            "15 minutes",
            "30 minutes",
            "1 hour",
            "6 hours",
            "12 hours",
            "24 hours"
        ]
        for interval in intervals:
            intervals_model.append(interval)
        
        self.refresh_interval.set_model(intervals_model)
        
        # Map seconds to combo box index
        self.interval_map = {
            30: 0,      # 30 seconds
            60: 1,      # 1 minute
            300: 2,     # 5 minutes
            900: 3,     # 15 minutes
            1800: 4,    # 30 minutes
            3600: 5,    # 1 hour
            21600: 6,   # 6 hours
            43200: 7,   # 12 hours
            86400: 8    # 24 hours
        }
        
        # Reverse map
        self.index_to_seconds = {v: k for k, v in self.interval_map.items()}
        
        # Set current value
        current_interval = self.settings.get_int("refresh-interval")
        current_index = self.interval_map.get(current_interval, 3)  # Default to 15 minutes
        self.refresh_interval.set_selected(current_index)
        
        # Connect to changes
        self.refresh_interval.connect("notify::selected", self.on_interval_changed)
        
        general_group.add(self.refresh_interval)
        
        # Enable automatic refresh switch
        self.auto_refresh_row = Adw.SwitchRow()
        self.auto_refresh_row.set_title("Enable Automatic Refresh")
        self.auto_refresh_row.set_subtitle("Automatically change wallpaper at set intervals")
        
        # Bind to settings
        self.settings.bind(
            "enable-automatic-refresh",
            self.auto_refresh_row,
            "active",
            Gio.SettingsBindFlags.DEFAULT
        )
        
        general_group.add(self.auto_refresh_row)
        
        # Run in background switch
        self.run_background_row = Adw.SwitchRow()
        self.run_background_row.set_title("Run in Background")
        self.run_background_row.set_subtitle("Keep the application running when window is closed")
        
        # Bind to settings
        self.settings.bind(
            "run-in-background",
            self.run_background_row,
            "active",
            Gio.SettingsBindFlags.DEFAULT
        )
        
        general_group.add(self.run_background_row)
        
        # Autostart switch
        self.autostart_row = Adw.SwitchRow()
        self.autostart_row.set_title("Start Automatically")
        self.autostart_row.set_subtitle("Launch PyDamask automatically on login")
        
        # Bind to settings
        self.settings.bind(
            "autostart",
            self.autostart_row,
            "active",
            Gio.SettingsBindFlags.DEFAULT
        )
        
        general_group.add(self.autostart_row)
        
        # Add group to page
        page.add(general_group)
        
        # Add page to dialog
        self.add(page)
    
    def on_interval_changed(self, combo_row, param):
        """Handle refresh interval change"""
        selected = combo_row.get_selected()
        seconds = self.index_to_seconds.get(selected, 900)
        self.settings.set_int("refresh-interval", seconds)
