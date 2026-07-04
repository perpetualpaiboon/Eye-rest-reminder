"""The settings window, where the user changes how breaks and idle detection work.

The window and its widgets are created only once and then reused.
To add a new setting, update _layout() and _FIELD_TYPES.
"""

import tkinter as tk
from tkinter import ttk

import ttkbootstrap as tb

import settings_store

_THEMES = ["dark", "light"]
_BOOTSTRAP_THEME = {
    "dark":     "darkly",
    "light":    "flatly",
}


_FIELD_TYPES = [
    ("short_break_interval_minutes",        tk.IntVar),
    ("short_break_duration_seconds",        tk.IntVar),
    ("short_break_message",                 tk.StringVar),
    ("notify_short_break_enabled",          tk.BooleanVar),
    ("notify_before_short_break_seconds",   tk.IntVar),
    ("long_break_every",                    tk.IntVar),
    ("long_break_message",                  tk.StringVar),
    ("notify_long_break_enabled",           tk.BooleanVar),
    ("notify_before_long_break_seconds",    tk.IntVar),
    ("idle_detection_enabled",              tk.BooleanVar),
    ("idle_threshold_seconds",              tk.IntVar),
    ("idle_reset_threshold_seconds",        tk.IntVar),
    ("sound_enabled",                       tk.BooleanVar),
    ("strict_mode_enabled",                 tk.BooleanVar),
    ("theme",                               tk.StringVar),
    ("break_screen_theme",                  tk.StringVar),
]


class SettingsWindow:
    """The window where the user views and changes all app settings."""

    def __init__(self, root, on_settings_saved, on_break_requested):
        """Set up the settings window. Nothing is built on screen until open() is called."""
        self._root =                root
        self._on_settings_saved =   on_settings_saved
        self._on_break_requested =  on_break_requested
        self._window =              None
        self._applied_theme =       None
        self._variables =           {}

    def open(self):
        """Show the settings window, building it the first time and refreshing it after that."""
        settings = settings_store.load()

        if self._window is None:
            self._build(settings)
        else:
            self._refresh(settings)

        self._apply_theme(settings["theme"])
        self._window.deiconify()
        self._window.lift()
        self._window.focus_force()

    def _apply_theme(self, theme):
        """Switch the window's look to the given theme, if it isn't already using it."""
        if theme == self._applied_theme:
            return
        tb.Style(theme=_BOOTSTRAP_THEME.get(theme))
        self._applied_theme = theme

    def _create_variables(self, settings):
        """Create one Tkinter variable per setting, filled in with the current values."""
        variables = {}
        for settings_key, variable_type in _FIELD_TYPES:
            variables[settings_key] = variable_type(value=settings[settings_key])
        variables["long_break_duration_minutes"] = tk.IntVar(value=max(1, settings["long_break_duration_seconds"] // 60))
        return variables

    def _refresh(self, settings):
        """Update all the existing variables to match the given settings."""
        variables = self._variables
        for settings_key, variable_type in _FIELD_TYPES:
            variables[settings_key].set(settings[settings_key])
        variables["long_break_duration_minutes"].set(max(1, settings["long_break_duration_seconds"] // 60))

    def _handle_escape_key(self, event):
        """Close the window when the user presses Escape."""
        self._close()

    def _handle_theme_selected(self, settings_key, event):
        """Apply the new theme right away if the user just changed the main 'Theme' dropdown."""
        if settings_key == "theme":
            self._apply_theme(self._variables["theme"].get())

    def _layout(self):
        """Return the full list of rows to draw in the window, in order."""
        return [
            ("section", "Short breaks"),
            ("spinbox", "Every (minutes)", "short_break_interval_minutes", 1, 180),
            ("spinbox", "Duration (seconds)", "short_break_duration_seconds", 5, 300),
            ("checkbox", "Notify before short break", "notify_short_break_enabled"),
            ("spinbox", "Notify this many seconds before short break", "notify_before_short_break_seconds", 5, 600),
            ("button", "Try Short Break", self._try_short_break),

            ("section", "Long breaks"),
            ("spinbox", "After this many short breaks", "long_break_every", 1, 20),
            ("spinbox", "Duration (minutes)", "long_break_duration_minutes", 1, 60),
            ("checkbox", "Notify before long break", "notify_long_break_enabled"),
            ("spinbox", "Notify this many seconds before long break", "notify_before_long_break_seconds", 5, 600),
            ("button", "Try Long Break", self._try_long_break),

            ("section", "Idle detection"),
            ("checkbox", "Pause countdown when away from keyboard/mouse", "idle_detection_enabled"),
            ("spinbox", "Idle threshold (seconds)", "idle_threshold_seconds", 10, 600),
            ("spinbox", "Reset countdown after idle (seconds)", "idle_reset_threshold_seconds", 60, 3600),

            ("section", "Behavior"),
            ("checkbox", "Play a sound when notifying before a break", "sound_enabled"),
            ("checkbox", "Strict mode (breaks cannot be skipped)", "strict_mode_enabled"),

            ("theme_selector", "Theme", "theme"),
            ("theme_selector", "Break Screen Theme", "break_screen_theme"),
        ]

    def _render_section(self, container, row, variables, title):
        """Draw a bold section title, such as 'Short breaks'."""
        ttk.Label(container, text=title, font=("", 15, "bold")).grid(
            row=        row,
            sticky=     "w",
            pady=       (10 if row else 0)
        )
        return row + 1

    def _render_spinbox(self, container, row, variables, label, settings_key, minimum_value, maximum_value, width=6):
        """Draw a label and a number box for one setting."""
        ttk.Label(container, text=label).grid(
            row=    row,
            column= 0,
            sticky= "w",
            padx=   10,
            pady=   (2,2)
        )
        ttk.Spinbox(
            container, from_=minimum_value, to=maximum_value, textvariable=variables[settings_key], width=width
        ).grid(
            row=    row,
            column= 1,
            pady=   (2,2)
        )
        return row + 1

    def _render_checkbox(self, container, row, variables, label, settings_key):
        """Draw a checkbox for one on/off setting."""
        ttk.Checkbutton(container, text=label, variable=variables[settings_key]).grid(
            row=    row,
            sticky= "w",
            padx=   10,
            pady=   (5,5)
        )
        return row + 1

    def _render_button(self, container, row, variables, label, action):
        """Draw a button that runs the given action when clicked."""
        ttk.Button(container, text=label, command=action).grid(
            row=    row,
            column= 0,
            sticky= "w",
            pady=   (5, 10)
        )
        return row + 1

    def _render_theme_selector(self, container, row, variables, label, settings_key):
        """Draw a label and a dropdown box for choosing between light and dark."""
        ttk.Label(container, text=label, font=("", 12, "bold")).grid(
            row=    row,
            column= 0,
            sticky= "w",
            pady=   2,
        )
        theme_combobox = ttk.Combobox(
            container, values=_THEMES, textvariable=variables[settings_key], width=10, state="readonly"
        )
        theme_combobox.grid(
            row=    row,
            column= 1,
            pady=   2,
        )
        theme_combobox.bind("<<ComboboxSelected>>", lambda event: self._handle_theme_selected(settings_key, event))
        return row + 1

    def _build(self, settings):
        """Create the window and draw every row from _layout() onto it, for the first time."""
        window = tk.Toplevel(self._root)
        window.title("Eye Rest Reminder Settings")
        window.protocol("WM_DELETE_WINDOW", self._close)
        window.bind("<Escape>", self._handle_escape_key)
        self._window = window

        container = ttk.Frame(window, padding=15)
        container.grid(row=0, column=0)

        variables = self._create_variables(settings)
        self._variables = variables

        row_renderers = {
            "section":          self._render_section,
            "spinbox":          self._render_spinbox,
            "checkbox":         self._render_checkbox,
            "button":           self._render_button,
            "theme_selector":   self._render_theme_selector,
        }

        row = 0
        for row_entry in self._layout():
            row_command = row_entry[0]
            arguments = row_entry[1:]
            row = row_renderers[row_command](container, row, variables, *arguments)

        button_row = ttk.Frame(container)
        button_row.grid(row=row, column=0, columnspan=3, sticky="ew", pady=15)

        ttk.Button(button_row, text="Restore Defaults", command=self._restore_defaults).pack(   side="left")
        ttk.Button(button_row, text="Cancel",           command=self._close).pack(              side="right", padx=8)
        ttk.Button(button_row, text="Save",             command=self._save).pack(               side="right")

        window.update_idletasks()
        window.resizable(False, False)

    def _restore_defaults(self):
        """Put every setting back to its default value, without saving yet."""
        self._refresh(settings_store.DEFAULTS)
        self._apply_theme(settings_store.DEFAULTS["theme"])

    def _try_short_break(self):
        """Show a short break right now, using whatever is currently typed in the form."""
        variables = self._variables
        self._on_break_requested(
            variables["short_break_duration_seconds"].get(),
            variables["short_break_message"].get(),
            variables["strict_mode_enabled"].get(),
            variables["break_screen_theme"].get(),
        )

    def _try_long_break(self):
        """Show a long break right now, using whatever is currently typed in the form."""
        variables = self._variables
        self._on_break_requested(
            variables["long_break_duration_minutes"].get() * 60,
            variables["long_break_message"].get(),
            variables["strict_mode_enabled"].get(),
            variables["break_screen_theme"].get(),
        )

    def _save(self):
        """Save all settings from the form to disk, then close the window."""
        variables = self._variables
        new_settings = {settings_key: variables[settings_key].get() for settings_key, variable_type in _FIELD_TYPES}
        new_settings["long_break_duration_seconds"] = variables["long_break_duration_minutes"].get() * 60

        settings_store.save(new_settings)
        if self._on_settings_saved:
            self._on_settings_saved(new_settings)
        self._close()

    def _close(self):
        """Hide the settings window without destroying it, so it can be reopened quickly."""
        if self._window is not None:
            self._window.withdraw()
