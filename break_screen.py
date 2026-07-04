"""Shows the full-screen break window with a countdown, and closes it when the break ends."""

import tkinter as tk

class BreakScreen:
    """A full-screen window that covers the screen during a break and counts down to zero."""

    def __init__(self, root):
        """Set up the break screen. It does not show anything yet until show() is called."""
        self._root =                root
        self._window =              None
        self._countdown_variable =  None
        self._after_id =            None
        self._active =              False
        self._strict =              False
        self._remaining =           0
        self._on_complete =         None

    def is_active(self):
        """Return True if a break is currently being shown on screen."""
        return self._active

    def show(self, duration_seconds, message, strict, break_screen_theme, on_complete=None):
        """Show the full-screen break window with a message and a countdown timer."""
        if self._active:
            return
        self._active =      True
        self._strict =      strict
        self._remaining =   duration_seconds
        self._on_complete = on_complete

        screen_width =      self._root.winfo_screenwidth()
        screen_height =     self._root.winfo_screenheight()

        if break_screen_theme == "light":
            background_color = "white"
            text_color =       "black"
        else:
            background_color = "black"
            text_color =       "white"

        window = tk.Toplevel(self._root, autostyle=False)
        window.overrideredirect(True) #borderless
        window.geometry(f"{screen_width}x{screen_height}")

        window.configure(bg=background_color)
        window.attributes("-alpha", 0.9)

        tk.Label(
            window, text=message, font=("", 50), fg=text_color, bg=background_color, autostyle=False
        ).place(relx=0.5, rely=0.4, anchor="center")

        countdown_variable = tk.StringVar(value=self._format_countdown(duration_seconds))
        tk.Label(
            window, textvariable=countdown_variable, font=("", 50), fg=text_color, bg=background_color, autostyle=False
        ).place(relx=0.5, rely=0.5, anchor="center")

        if strict:
            window.protocol("WM_DELETE_WINDOW", self._ignore_close_request)
            window.bind("<Escape>", self._block_key_event)
            window.bind("<Alt-F4>", self._block_key_event)
        else:
            tk.Button(
                window, text="Skip", command=self._skip, font=("", 20)
            ).place(relx=0.5, rely=0.65, anchor="center")
            window.bind("<Escape>", self._handle_skip_key_event)

        window.focus_force()
        self._window = window
        self._countdown_variable = countdown_variable

        self._tick()

    def _ignore_close_request(self):
        """Do nothing. Used to stop the window from being closed during a strict break."""
        pass

    def _block_key_event(self, event):
        """Stop a key press from doing anything. Used to block Escape and Alt+F4 during a strict break."""
        return "break"

    def _handle_skip_key_event(self, event):
        """Skip the break when the user presses Escape."""
        self._skip()

    def _format_countdown(self, total_seconds):
        """Turn a number of seconds into text like '5 minutes 3 seconds'."""
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        second_word = "second" if seconds == 1 else "seconds"
        if minutes == 0:
            return f"{seconds} {second_word}"
        minute_word = "minute" if minutes == 1 else "minutes"
        return f"{minutes} {minute_word} {seconds} {second_word}"

    def _tick(self):
        """Count down by one second, update the text on screen, and close the window once time is up."""
        if not self._active:
            return
        self._countdown_variable.set(self._format_countdown(self._remaining))
        if self._remaining <= 0:
            self._close()
            return
        self._remaining -= 1
        self._after_id = self._root.after(1000, self._tick)

    def _skip(self):
        """End the break early, unless strict mode is on."""
        if self._strict:
            return
        self._close()

    def _close(self):
        """Stop the countdown, close the window, and tell the app the break is over."""
        if self._after_id is not None:
            self._root.after_cancel(self._after_id)
            self._after_id = None

        if self._window is not None:
            self._window.destroy()

        self._window =              None
        self._countdown_variable =  None
        self._active =              False
        callback =                  self._on_complete
        self._on_complete =         None

        if callback:
            callback()
