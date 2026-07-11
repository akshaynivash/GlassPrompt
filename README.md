# GlassPrompt

A lightweight, translucent overlay teleprompter for your desktop. It sits on top of other windows so you can read a scrolling script while recording, presenting, or video calling.

## Features

- Translucent, frameless, always-on-top overlay window
- Auto-scrolling script with adjustable speed
- Adjustable opacity
- Adjustable font size
- Mirror mode (horizontal flip, for use with teleprompter glass/mirror rigs)
- Click-through toggle, so the overlay never intercepts clicks meant for the app behind it
- Load a script from a `.txt`/`.md` file, or paste it directly
- Drag the overlay anywhere on screen to reposition it
- Global hotkeys for play/pause, click-through, and reset — work even when another app (Zoom, OBS, PowerPoint, etc.) has focus
- Settings (position, speed, opacity, font size, mirror/click-through, and last script) are remembered between runs

## Requirements

- Python 3.9+
- [PySide6](https://pypi.org/project/PySide6/)
- [keyboard](https://pypi.org/project/keyboard/) (for global hotkeys — optional; the app still runs without it, just without hotkeys)

## Setup

```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

## Usage

```
.venv\Scripts\python main.py
```

This opens two windows:

- **Overlay** — the translucent scrolling script. Drag it to reposition.
- **GlassPrompt Controls** — paste or load your script, then click "Apply to Prompter". Use the sliders and toggles to adjust speed, opacity, font size, mirror mode, and click-through. Play/Pause controls scrolling.

Closing the control panel closes the whole app.

### Hotkeys

| Shortcut | Action |
| --- | --- |
| `Ctrl+Alt+Space` | Play/pause scrolling |
| `Ctrl+Alt+C` | Toggle click-through |
| `Ctrl+Alt+R` | Reset scroll to top |

These work globally, even while another app is focused, using the `keyboard` package's low-level input hook. On Windows, if the foreground app is running elevated (as Administrator), you'll need to run GlassPrompt as Administrator too for the hotkeys to reach it.

## Notes

- When click-through is enabled, the overlay ignores all mouse input — use the control panel or a hotkey to turn it back off.
- Mirror mode flips the text horizontally; useful if you're projecting onto a teleprompter mirror.
- Settings are stored per-user at `%APPDATA%\GlassPrompt\GlassPrompt.ini` (Windows). Delete this file to reset to defaults.

## Building a standalone .exe

To package GlassPrompt into a single portable executable (no Python install required to run it):

```
.venv\Scripts\pip install pyinstaller
.venv\Scripts\pyinstaller --noconfirm --onefile --windowed --name GlassPrompt --hidden-import keyboard main.py
```

The result is `dist\GlassPrompt.exe`. Point a Desktop shortcut at it to launch GlassPrompt like any other app. Rebuild after any code change — the exe is a frozen snapshot, not linked to `main.py`.
