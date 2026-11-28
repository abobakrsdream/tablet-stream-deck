# Tablet Stream Deck

Turn an old tablet into a Stream Deck for your Linux PC. A tiny Flask server runs on the PC and serves a touch-friendly page of buttons. Tap a button on the tablet and the PC runs the command.

- One file: `deck.py` (server and page together)
- Works on old Android browsers (tested on Android 6, 1 GB RAM)
- Four pages: Control, Sites, Shortcuts, Apps
- Intro animation, clock and a live connection indicator
- Only the commands listed in `BUTTONS` and the web links in your config can run, nothing arbitrary

## Requirements

- Linux with X11 (tested on Linux Mint)
- Python 3 and Flask
- `xdotool` for keyboard shortcuts, `pactl` for volume (PulseAudio or PipeWire)

```bash
sudo apt install python3-flask xdotool
```

## Run

```bash
python3 deck.py
```

The terminal prints an address like `http://192.168.1.20:5000`. Open it in the tablet browser (same Wi-Fi), then use the browser menu and choose Add to Home screen for a full-screen launcher.

## Your name and your links

Personal settings live in `config.json` next to `deck.py`. This file is git-ignored, so it is never published. Start from the example:

```bash
cp config.example.json config.json
```

```json
{
  "name": "Friend",
  "greeting": "Hi,",
  "sites": [
    { "label": "YouTube", "url": "https://www.youtube.com" },
    { "label": "GitHub", "url": "https://github.com", "icon": "link" }
  ]
}
```

- `name` and `greeting` appear in the intro and the header.
- Every entry in `sites` becomes a button on the Sites page. `label` is the text, `url` must start with `http://` or `https://`, and `icon` is optional.
- Edit the file and refresh the tablet page. No restart needed.
- You can also tap the name in the header on the tablet to rename it. That name is saved on the tablet and wins over `config.json`.

Icons you can use: `link`, `user`, `briefcase`, `youtube`, `globe`, `folder`, `compass` (more in the `ICONS` dictionary).

## Add or change other buttons

Edit the `BUTTONS` list at the top of `deck.py`. Each entry is `(page, icon, label, command)`:

```python
("apps", "terminal", "Terminal", ["x-terminal-emulator"]),
```

Pages are listed in `CATEGORIES`.

## Security

The server listens on all interfaces so the tablet can reach it. Run it on a home network you trust only. Buttons can only trigger the fixed commands in `BUTTONS` and the `http(s)` links in `config.json`.
