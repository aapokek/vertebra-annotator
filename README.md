# Vertebra Annotator

A lightweight tool for annotating vertebrae in fish X-ray images. Click the
vertebrae in order and they are numbered automatically. Supports DICOM (.dcm)
as well as PNG/JPG/TIFF/BMP images.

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

The program opens a file dialog to choose the image.

| Action | Key |
|---|---|
| Annotate a vertebra | Left mouse button |
| New fish (numbering restarts at 1) | `r` |
| Undo last point | `u` |
| Save image + CSV | `s` |
| Quit | `q` |

- Zoom and pan are available from the matplotlib toolbar. While a toolbar
  tool is active, clicks do not place points.
- Saving opens a file dialog. The annotated image is saved to the chosen
  location and the coordinates are saved next to it as `<name>_points.csv`.
- The saved image is the current view, so zoom back out to the full image
  before saving if you want the whole picture.

## CSV format

```
fish,vertebra,x,y
1,1,512.3,204.8
1,2,530.1,231.0
```

Coordinates are in original image pixels, regardless of zoom level.