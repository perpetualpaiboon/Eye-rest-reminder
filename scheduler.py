"""Runs in the background and counts active time, so it knows when to start a break."""

import threading
import time

from idle import get_idle_seconds


class Scheduler:
    """Counts active time in the background and decides when a break, or a break warning, should happen."""

    def __init__(self, settings, on_break_due, on_break_notification_due, on_tick=None):
        """Set up the scheduler with its starting settings and the functions to call when something happens."""
        self._on_break_due =               on_break_due
        self._on_break_notification_due =  on_break_notification_due
        self._on_tick =                    on_tick
        self._lock =                       threading.Lock()
        self._settings =                   settings
        self._active_since_short =         0
        self._short_breaks_since_long =    0
        self._notified_this_cycle =        False
        self._paused_until =               None
        self._paused_minutes =             None
        self._running =                    False
        self._thread =                     None

    def start(self):
        """Start counting time in the background."""
        self._running   = True
        self._thread    = threading.Thread(target=self._loop, daemon=True, name="Scheduler")
        self._thread.start()

    def stop(self):
        """Stop counting time."""
        self._running = False

    def update_settings(self, settings):
        """Replace the current settings with a new set of settings."""
        with self._lock:
            self._settings = settings

    def pause_for(self, minutes):
        """Pause the countdown for a number of minutes."""
        with self._lock:
            self._paused_until = time.time() + minutes * 60
            self._paused_minutes = minutes

    def resume(self):
        """Cancel the pause and start counting again right away."""
        with self._lock:
            self._paused_until = None
            self._paused_minutes = None

    def get_paused_minutes(self):
        """Return how many minutes the pause was set for, or None if it isn't paused right now."""
        with self._lock:
            if self._paused_until is not None and time.time() < self._paused_until:
                return self._paused_minutes
            return None

    def trigger_break_now(self, break_kind="short"):
        """Start a break right away, without waiting for the timer."""
        self._on_break_due(break_kind)

    def _loop(self):
        """Run once every second in the background: check if paused, idle, or due for a break warning or a break."""
        while self._running:
            time.sleep(1)

            with self._lock:
                settings = self._settings
                if self._paused_until is not None:
                    if time.time() < self._paused_until:
                        continue
                    self._paused_until = None
                    self._paused_minutes = None

            idle_enabled = settings["idle_detection_enabled"]
            idle_seconds = get_idle_seconds()
            is_idle = idle_enabled and idle_seconds >= settings["idle_threshold_seconds"]

            if is_idle:
                if idle_seconds >= settings["idle_reset_threshold_seconds"]:
                    with self._lock:
                        if self._active_since_short != 0:
                            self._active_since_short = 0
                            self._notified_this_cycle = False
                if self._on_tick:
                    self._on_tick(is_idle, idle_seconds, self._active_since_short)
                continue  # frozen while idle, counters don't advance (and reset once long enough)

            break_kind_to_fire = None
            break_kind_to_notify = None
            with self._lock:
                self._active_since_short += 1
                short_interval_seconds = settings["short_break_interval_minutes"] * 60

                upcoming_break_kind = (
                    "long" if self._short_breaks_since_long + 1 >= settings["long_break_every"] else "short"
                )
                if upcoming_break_kind == "long":
                    notify_enabled = settings["notify_long_break_enabled"]
                    notify_before_seconds = settings["notify_before_long_break_seconds"]
                else:
                    notify_enabled = settings["notify_short_break_enabled"]
                    notify_before_seconds = settings["notify_before_short_break_seconds"]
                seconds_until_break = short_interval_seconds - self._active_since_short

                if notify_enabled and not self._notified_this_cycle and seconds_until_break <= notify_before_seconds:
                    self._notified_this_cycle = True
                    break_kind_to_notify = upcoming_break_kind

                if self._active_since_short >= short_interval_seconds:
                    self._active_since_short = 0
                    self._notified_this_cycle = False
                    self._short_breaks_since_long += 1
                    if self._short_breaks_since_long >= settings["long_break_every"]:
                        self._short_breaks_since_long = 0
                        break_kind_to_fire = "long"
                    else:
                        break_kind_to_fire = "short"

            if self._on_tick:
                self._on_tick(is_idle, idle_seconds, self._active_since_short)

            if break_kind_to_notify:
                self._on_break_notification_due(break_kind_to_notify)

            if break_kind_to_fire:
                self._on_break_due(break_kind_to_fire)
