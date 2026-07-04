"""The icon and menu shown in the Windows system tray. Runs on its own
thread, so every action asks the main thread to update the window instead
of doing it directly.
"""

import os
import threading

import pystray
from PIL import Image

_ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
_INDEFINITE_MINUTES = 60 * 24 * 365


class TrayIcon:
    """The tray icon and its right-click menu."""

    def __init__(self, root, scheduler, open_settings, trigger_break_now, quit_app):
        """Set up the tray icon and its menu, and remember the functions to call for each action."""
        self._root =                root
        self._scheduler =           scheduler
        self._open_settings =       open_settings
        self._trigger_break_now =   trigger_break_now
        self._quit_app =            quit_app

        self._icon_normal = Image.open(os.path.join(_ASSETS_DIR, "icon.png"))
        self._icon_paused = Image.open(os.path.join(_ASSETS_DIR, "icon_paused.png"))

        self._icon = pystray.Icon(
            "EyeRestReminder",
            icon=   self._icon_normal,
            title=" Eye Rest Reminder",
            menu=   self._build_menu(),
        )
        self._thread = None

    def _build_menu(self):
        """Build the right-click menu shown on the tray icon."""
        return pystray.Menu(
            pystray.MenuItem(
                "Take a break now",
                pystray.Menu(
                    pystray.MenuItem("Short break", lambda icon, item: self._on_break_now("short", icon, item)),
                    pystray.MenuItem("Long break",  lambda icon, item: self._on_break_now("long", icon, item)),
                ),
            ),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(
                "Pause reminders",
                pystray.Menu(
                    pystray.MenuItem(
                        "15 minutes",
                        lambda icon, item: self._on_pause(15, icon, item),
                        checked=lambda item: self._scheduler.get_paused_minutes() == 15,
                        radio=True,
                    ),
                    pystray.MenuItem(
                        "30 minutes",
                        lambda icon, item: self._on_pause(30, icon, item),
                        checked=lambda item: self._scheduler.get_paused_minutes() == 30,
                        radio=True,
                    ),
                    pystray.MenuItem(
                        "1 hour",
                        lambda icon, item: self._on_pause(60, icon, item),
                        checked=lambda item: self._scheduler.get_paused_minutes() == 60,
                        radio=True,
                    ),
                    pystray.MenuItem(
                        "Until resumed",
                        lambda icon, item: self._on_pause(_INDEFINITE_MINUTES, icon, item),
                        checked=lambda item: self._scheduler.get_paused_minutes() == _INDEFINITE_MINUTES,
                        radio=True,
                    ),
                ),
            ),
            pystray.MenuItem("Resume reminders", self._on_resume),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Open Settings", self._on_open_settings),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("Quit", self._on_quit),
        )

    def start(self):
        """Start showing the tray icon, running in the background."""
        self._thread = threading.Thread(target=self._icon.run, daemon=True, name="TrayIcon")
        self._thread.start()

    def stop(self):
        """Remove the tray icon."""
        self._icon.stop()

    def notify(self, message, title=None):
        """Show a small pop-up notification near the tray icon, if the system supports it."""
        if not self._icon.HAS_NOTIFICATION:
            return
        self._icon.notify(message, title)

    def _on_break_now(self, break_kind, icon, item):
        """Handle the user choosing 'Short break' or 'Long break' from the menu."""
        self._root.after(0, self._trigger_break_now, break_kind)

    def _on_pause(self, minutes, icon, item):
        """Handle the user choosing a 'Pause reminders' duration from the menu."""
        def apply_pause():
            """Tell the scheduler to pause, and switch the tray icon to its paused look."""
            self._scheduler.pause_for(minutes)
            self._icon.icon = self._icon_paused
            self._icon.update_menu()

        self._root.after(0, apply_pause)

    def _on_resume(self, icon, item):
        """Handle the user choosing 'Resume reminders' from the menu."""
        def apply_resume():
            """Tell the scheduler to resume, and switch the tray icon back to normal."""
            self._scheduler.resume()
            self._icon.icon = self._icon_normal
            self._icon.update_menu()

        self._root.after(0, apply_resume)

    def _on_open_settings(self, icon, item):
        """Handle the user choosing 'Open Settings' from the menu."""
        self._root.after(0, self._open_settings)

    def _on_quit(self, icon, item):
        """Handle the user choosing 'Quit' from the menu."""
        self._root.after(0, self._quit_app)
