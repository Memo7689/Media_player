# Aurora Player

A desktop media player built with PyQt6, providing a modern user interface and basic media playback functionality.

---

## Features

* Play local audio and video files
* Drag and drop support
* Playlist management (add, remove, reorder)
* Shuffle and repeat modes
* Volume control and mute
* Seek control (navigate within track)
* Search داخل المكتبة
* Custom user interface components

---

## Requirements

* Python 3.9 or higher
* PyQt6

### Install dependencies

```bash
pip install PyQt6
```

---

## Run the Application

```bash
python your_file.py
```

---

## Build Executable (Windows)

Using PyInstaller:

```bash
pyinstaller --onefile --noconsole your_file.py
```

### Note (Audio Support)

After building the executable, run:

```bash
windeployqt your_file.exe
```

This ensures that required multimedia dependencies are included.

---

## Project Structure

```
project_folder/
│── your_file.py
│── README.md
│── app.log (optional)
```

---

## Usage

1. Add files using the "Add files" button or drag and drop
2. Select a track from the library
3. Use playback controls (play, pause, next, previous)
4. Adjust volume or seek position as needed

---

## Keyboard Shortcuts

| Shortcut | Action       |
| -------- | ------------ |
| Space    | Play / Pause |
| Ctrl + → | Next Track   |
| Ctrl + ← | Previous     |
| Ctrl + M | Mute         |
| Ctrl + O | Open Files   |

---

## Data Storage

The playlist is saved automatically at:

```
~/.aurora_player_playlist.json
```

---

## Notes

* Some media formats depend on system codecs
* If audio does not work in the executable, ensure `windeployqt` is used

---

## Future Improvements

* Online streaming support
* Automatic metadata and artwork detection
* Audio equalizer
* Additional UI customization options
