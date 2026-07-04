"""
This is the file that starts the app. It loads the settings, then builds the
window, the scheduler, the tray icon, and the break screen, and connects them
together.

Every window (the settings window and the break screen) runs on the main
thread. The scheduler and tray icon run in the background and ask the main
thread to update a window whenever needed.
"""

import argparse
import threading
import tkinter as tk
import winsound

import settings_store
from break_screen import BreakScreen
from scheduler import Scheduler
from settings_window import SettingsWindow
from tray import TrayIcon

_ACCELERATED_OVERRIDES = {
    "short_break_interval_minutes":         6 / 60,  # break every 6 seconds
    "short_break_duration_seconds":         5,
    "long_break_duration_seconds":          5,
    "idle_threshold_seconds":               5,
    "idle_reset_threshold_seconds":         10,
    "notify_before_short_break_seconds":    3,
    "notify_before_long_break_seconds":     3,
}


def _with_accelerated_overrides(settings, accelerate):
    """Return the settings as configured, or sped up for quick testing if --accelerate was used."""
    if not accelerate:
        return settings
    return {**settings, **_ACCELERATED_OVERRIDES}


def _parse_args():
    """Read the command-line flags the app was started with."""
    parser = argparse.ArgumentParser(description="Eye Rest Reminder")
    parser.add_argument(
        "--accelerate",
        action="store_true",
        help="Speed up break/idle timing to a few seconds for fast manual testing.",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Print scheduler status (active/idle, active-time count, idle duration) to the terminal every second.",
    )
    return parser.parse_args()


def print_tick_status(is_idle, idle_seconds, active_seconds):
    """Print one line to the terminal showing whether the user is active or idle right now."""
    scheduler_status = "idle" if is_idle else "active"
    if idle_seconds < 1:
        input_status = "input"
    else:
        input_status = f"no input for {idle_seconds:.0f}s"

    print(f"status: {scheduler_status} | {input_status} | active time: {active_seconds}s")


def print_thread_ids():
    """Print the name and native thread ID of each running thread."""
    for thread in threading.enumerate():
        print(f"thread: {thread.name} (native id {thread.native_id})")


def main():
    """Start the app: load settings, build the window, and start the scheduler and tray icon."""
    parsed_arguments    = _parse_args()
    accelerate          = parsed_arguments.accelerate
    debug               = parsed_arguments.debug

    settings = settings_store.load()

    root = tk.Tk()
    root.withdraw()

    break_screen = BreakScreen(root)

    def show_break(break_kind):
        """Show the break screen for a short or long break, using the latest saved settings."""
        if break_screen.is_active():
            return
        settings = _with_accelerated_overrides(settings_store.load(), accelerate)

        if break_kind == "long":
            break_screen.show(
                settings["long_break_duration_seconds"],
                settings["long_break_message"],
                settings["strict_mode_enabled"],
                settings["break_screen_theme"],
            )
        elif break_kind == "short":
            break_screen.show(
                settings["short_break_duration_seconds"],
                settings["short_break_message"],
                settings["strict_mode_enabled"],
                settings["break_screen_theme"],
            )

    def on_break_due(break_kind):
        """Called by the scheduler when it's time for a break. Passes the work to the main window."""
        root.after(0, show_break, break_kind)

    def show_break_notice(break_kind):
        """Show a tray notification, and play a sound, warning that a break is about to start."""
        settings = _with_accelerated_overrides(settings_store.load(), accelerate)
        if break_kind == "long":
            seconds_until_break = settings["notify_before_long_break_seconds"]
        elif break_kind == "short":
            seconds_until_break = settings["notify_before_short_break_seconds"]

        message = f"{break_kind.capitalize()} break coming up in {seconds_until_break} seconds"
        tray.notify(message, "Eye Rest Reminder")

        if settings["sound_enabled"]:
            winsound.MessageBeep()

    def on_break_notification_due(break_kind):
        """Called by the scheduler when it's time to warn about an upcoming break."""
        root.after(0, show_break_notice, break_kind)

    def on_tick(is_idle, idle_seconds, active_seconds):
        """Called by the scheduler every second when --debug is on, to print the current status."""
        root.after(0, print_tick_status, is_idle, idle_seconds, active_seconds)

    scheduler = Scheduler(
        _with_accelerated_overrides(settings, accelerate),
        on_break_due,
        on_break_notification_due,
        on_tick=on_tick if debug else None,
    )

    def on_settings_saved(new_settings):
        """Called when the user saves the settings window. Passes the new settings to the scheduler."""
        scheduler.update_settings(_with_accelerated_overrides(new_settings, accelerate))

    settings_window = SettingsWindow(root, on_settings_saved, break_screen.show)

    def open_settings():
        """Open the settings window."""
        settings_window.open()

    def trigger_break_now(break_kind):
        """Start a break right away, called from the tray menu."""
        scheduler.trigger_break_now(break_kind)

    def quit_app():
        """Stop the scheduler and tray icon, then close the app."""
        scheduler.stop()
        tray.stop()
        root.destroy()

    tray = TrayIcon(root, scheduler, open_settings, trigger_break_now, quit_app)

    scheduler.start()
    tray.start()

    if debug:
        print_thread_ids()

    root.mainloop()


if __name__ == "__main__":
    main()
