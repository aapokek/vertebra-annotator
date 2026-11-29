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

- **Select image**: annotate a single image, then save it via a file dialog.
- **Select folder (batch)**: annotate all images in the folder one by one,
  then choose an output folder where all annotated images are saved
  (as `<name>_annotated.png`).

After saving, the program returns to the start screen.

| Action | Key |
|---|---|
| Annotate a vertebra | Left mouse button |
| New fish (numbering restarts at 1) | `r` |
| Undo last point | `u` |
| Save (batch mode: save and go to next image) | `s` |
| Cancel and return to start screen | `q` |

- Zoom and pan are available from the matplotlib toolbar. While a toolbar
  tool is active, clicks do not place points.
- The saved image is the current view, so zoom back out to the full image
  before pressing `s` if you want the whole picture.
- In batch mode, `q` cancels the whole batch and nothing is saved.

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