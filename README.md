# Vertebra Annotator

A lightweight tool for annotating vertebrae in fish X-ray images. Click the
vertebrae in order and they are numbered automatically. Supports DICOM (.dcm or
no file extension) as well as PNG/JPG/TIFF/BMP images. Annotate a single image or a whole
folder in batch mode.

## Install git (if missing)

Check whether git is installed:

```bash
git --version
```

If the command is not found, install it:

- Windows: `winget install --id Git.Git -e`, or download the installer from
  https://git-scm.com/download/win. Open a new terminal afterwards.
- macOS: `xcode-select --install` (or `brew install git`)
- Debian/Ubuntu: `sudo apt install git`
- Fedora: `sudo dnf install git`

You can also skip git: on the GitHub page choose Code > Download ZIP, extract
it, and run `pixi run start` in the extracted folder.

## Install and run (pixi)

Install [pixi](https://pixi.prefix.dev/latest/#__tabbed_1_2). It sets up Python and all dependencies
for you, so nothing else is needed.

```bash
git clone https://github.com/aapokek/vertebra-annotator.git
cd vertebra-annotator
pixi run start
```

For compressed DICOM files (e.g. JPEG-compressed):

```bash
pixi run -e compressed start
```

## Install without pixi

Requires Python 3.10+ with tkinter (included in the standard Windows and
macOS installers; on Debian/Ubuntu run `sudo apt install python3-tk`).

```bash
pip install -r requirements.txt
python annotate.py
```

For compressed DICOM files, also run:

```bash
pip install pylibjpeg pylibjpeg-libjpeg pylibjpeg-openjpeg
```

## Usage

The program opens a start screen with two options:

- **Select image**: annotate a single image, then save it as a JPEG via a file
  dialog (the name is prefilled as `<name>_annotated.jpg`).
- **Select folder (batch)**: annotate all images in the folder one by one,
  then choose an output folder where all annotated images are saved
  (as `<name>_annotated.jpg`).

After saving, the program returns to the start screen.

| Action | Key |
|---|---|
| Annotate a vertebra | Left click |
| Pan | Left click and drag |
| Zoom in / out | `+` / `-` or mouse wheel |
| Reset view | `h` |
| Rotate image 90° clockwise | `r` |
| New fish (numbering restarts at 1) | `n` |
| Undo last point | `u` |
| Save (batch mode: save and go to next image) | `s` |
| Cancel and return to start screen | `q` |

- A click places a mark, dragging pans the view. `+` / `-` or the mouse wheel
  zoom around the mouse pointer. The matplotlib toolbar tools also work, and while one is
  active, clicks do not place points.
- Rotating (`r`) turns the image and the marks already placed together, and
  the saved image keeps the rotation.
- The saved image always contains the whole image at its original resolution,
  regardless of the current zoom.
- In batch mode, `q` cancels the whole batch and nothing is saved.

## Marking settings
Marker type, label position, marker size, marker colour, font size and font colour are set on the start
screen and saved automatically to gitignored `.vertebra_annotator.json` next to
`annotate.py`, so they are remembered between runs. Font and marker sizes are
percentages of the image width, so every mark looks identical relative to the
image regardless of the zoom level it was placed at and of the image
resolution. The marker types are the matplotlib marker set (cross, plus, circle, 
triangles, square, star and so on, except the single-pixel marker). Shapes are 
drawn hollow so the vertebra stays visible. The default marker is a point. Choose `none` to show only the
numbers, centred on the click. The label position sets where the number is
placed relative to the marker (top right, top, left and so on).

## Troubleshooting

### Windows blocks the program from starting (Smart App Control)

On Windows 11, Smart App Control can prevent the script, or the Python that
pixi installs, from launching, with a message such as "Smart App Control
blocked a part of this app". It cannot be configured per app. Options:

- Turn it off in Windows Security > App & browser control > Smart App Control
  settings. This lowers protection, and depending on the Windows version it
  may not be possible to turn it back on without resetting Windows.
- Run the program on a computer where Smart App Control is off.

On university or company managed computers the setting may be locked. Ask IT.