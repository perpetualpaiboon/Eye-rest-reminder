# ⏰ Eye Rest Reminder

## 📸 App

A Windows system tray app that reminds you to take short and long breaks while using your computer.

| Settings | Break Screen |
|---|---|
| ![Settings Window](docs/images/settings_window.png) | ![Break Screen](docs/images/break_screen.png) |

---

## 💡 Why I Built This

I wanted to build something that I would use every day. To find the right idea, I started by observing my own habits. I noticed that I often spend long hours in front of my laptop and completely lose track of time. As a result, I forget to rest my eyes, stretch, and stay hydrated, all of which can have a significant impact on long-term health. That observation inspired the idea of creating an eye rest reminder app that encourages healthier work habits through timely reminders.

---

## 📋 Table of Contents

- [App](#-app)
- [Why I Built This](#-why-i-built-this)
- [Features](#-features)
- [Project Structure](#️-project-structure)
- [Setup](#-setup)
- [References](#-references)

---

## ✨ Features

- **Short and long breaks** - Reminds you to take regular breaks on a customizable schedule.
- **Idle detection** - Pauses the timer while you're away, so you never miss or waste a break.
- **Break notifications** - Displays a notification and plays a sound shortly before a break begins.
- **Strict mode** - Makes breaks unskippable
- **Tray controls** - Start a break, pause reminders, or open Settings directly from the system tray.

---

## 🗂️ Project Structure

```
eye-rest-reminder/
├── main.py                 # Application entry point; initializes and wires all components
├── scheduler.py            # Background scheduler for active-time tracking, breaks, and notifications.
├── break_screen.py         # Break screen with countdown and Skip button
├── settings_window.py      # Settings window
├── settings_store.py       # Load/save settings.json 
├── tray.py                 # System tray icon and menu 
├── idle.py                 # Windows idle-time detection 
├── assets/
│   ├── icon.png            # Tray icon
│   └── icon_paused.png     # Tray icon while reminders are paused
├── docs/
│   ├── images/                
│   ├── setup.md            # Setup instructions
│   └── REFERENCES.md          
└── requirements.txt
```

---

## 🚀 Setup

See [setup.md](docs/setup.md) for step-by-step instructions to set up the environment and run the app.

---

## 📚 References

See [REFERENCES.md](docs/REFERENCES.md) for all external documentation and resources used in this project.
