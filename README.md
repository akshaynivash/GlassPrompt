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

## Requirements

- Python 3.9+
- [PySide6](https://pypi.org/project/PySide6/)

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

## Notes

- When click-through is enabled, the overlay ignores all mouse input — use the control panel to turn it back off.
- Mirror mode flips the text horizontally; useful if you're projecting onto a teleprompter mirror.
