# Setup

**Requirements:** Python, Windows OS

**1. Clone the repository**
```bash
git clone https://github.com/perpetualpaiboon/eye-rest-reminder
cd eye-rest-reminder
```

**2. Create virtual environment**
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows 
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Run the app**
```bash
python main.py
```

The app starts in the Windows system tray.

Right-click the icon to:

- Take a break now
- Pause reminders
- Resume reminders
- Open Settings
- Quit

![Tray icon](images/tray_icon.png)

**4a. (Optional) Run with testing flags**

| Flag | Effect |
|---|---|
| `--accelerate` | Speeds up break/idle timing to a few seconds, so you don't have to wait the full interval to see a break fire |
| `--debug` | Prints scheduler status (active/idle, idle duration, active-time count) to the terminal every second |

```bash
python main.py --debug
python main.py --accelerate 
python main.py --accelerate --debug
```

**5. Settings location**

Settings are read from and saved to:
```
%APPDATA%\EyeRestReminder\settings.json
```

Deleting this file (or using "Restore Defaults" in the Settings window) resets everything back to the defaults in `settings_store.py`.
