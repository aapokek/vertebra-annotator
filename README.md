# Vertebra Annotator

A lightweight tool for annotating vertebrae in fish X-ray images. Click the
vertebrae in order and they are numbered automatically. Supports DICOM (.dcm)
as well as PNG/JPG/TIFF/BMP images. Annotate a single image or a whole
folder in batch mode.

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