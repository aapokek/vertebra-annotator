import io
import json
import os
import numpy as np
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox, ttk
import matplotlib.pyplot as plt
from matplotlib.markers import MarkerStyle
import pydicom
from PIL import Image

plt.rcParams["keymap.save"] = []
plt.rcParams["keymap.quit"] = []
plt.rcParams["keymap.home"] = ["h", "home"]

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".vertebra_annotator.json")
MARKER_NAMES = {"x": "cross", "X": "cross filled"}
MARKERS = {"none": "none"}
MARKERS.update({MARKER_NAMES.get(k, v.replace("_", " ")) + f" [{k}]": k
                for k, v in MarkerStyle.markers.items() if v != "nothing" and k != ","})
LABEL_POSITIONS = {
    "top right": (1, -1, "left", "bottom"),
    "top": (0, -1, "center", "bottom"),
    "top left": (-1, -1, "right", "bottom"),
    "right": (1, 0, "left", "center"),
    "left": (-1, 0, "right", "center"),
    "bottom right": (1, 1, "left", "top"),
    "bottom": (0, 1, "center", "top"),
    "bottom left": (-1, 1, "right", "top"),
}
settings = {"marker": ".", "label_pos": "top right", "font_pct": 0.5, "marker_pct": 0.5,
            "cross_color": "#ff0000", "text_color": "#ffff00"}
try:
    with open(CONFIG_PATH) as f:
        settings.update({k: v for k, v in json.load(f).items() if k in settings})
except (OSError, ValueError):
    pass
if settings["marker"] not in MARKERS.values():
    settings["marker"] = "."
if settings["label_pos"] not in LABEL_POSITIONS:
    settings["label_pos"] = "top right"

def save_settings():
    try:
        with open(CONFIG_PATH, "w") as f:
            json.dump(settings, f)
    except OSError:
        pass

root = tk.Tk()
root.withdraw()

def start_screen():
    paths = []
    win = tk.Toplevel(root)
    win.title("Vertebra Annotator")
    win.resizable(False, False)
    tk.Label(
        win,
        text=("Click vertebrae in order, numbering is automatic.\n\n"
              "click = add mark, drag = pan\n"
              "+ / - or mouse wheel = zoom, h = reset view\n"
              "r = rotate 90 degrees clockwise\n"
              "n = new fish (numbering restarts at 1)\n"
              "u = undo last point\n"
              "s = save (batch mode: save and go to next image)\n"
              "q = cancel and return here\n\n"
              "Select a single image, or a folder to annotate all its images one by one."),
        justify="left").pack(padx=20, pady=15)

    def pick_image():
        p = filedialog.askopenfilename(
            parent=win,
            title="Select image",
            filetypes=[("All files", "*"), ("Images", "*.dcm *.png *.jpg *.jpeg *.tif *.tiff *.bmp")])
        if p:
            paths.append(p)
            win.destroy()

    def pick_folder():
        d = filedialog.askdirectory(parent=win, title="Select folder")
        if not d:
            return
        found = sorted(f for f in os.listdir(d)
                       if f.lower().endswith((".dcm", ".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"))
                       or is_dicom(os.path.join(d, f)))
        if not found:
            messagebox.showinfo("No images", "No supported images in that folder.", parent=win)
            return
        paths.extend(os.path.join(d, f) for f in found)
        win.destroy()

    def set_number(key, var):
        try:
            value = float(var.get())
        except ValueError:
            return
        if value >= 0:
            settings[key] = value
            save_settings()

    def pick_color(key, swatch):
        color = colorchooser.askcolor(color=settings[key], parent=win)[1]
        if color:
            settings[key] = color
            swatch.config(bg=color)
            save_settings()

    box = tk.LabelFrame(win, text="Marking settings (saved automatically)")
    box.pack(padx=20, pady=(0, 10), fill="x")
    def set_marker(event):
        settings["marker"] = MARKERS[marker_box.get()]
        save_settings()

    tk.Label(box, text="Marker type").grid(row=0, column=0, sticky="w", padx=5, pady=2)
    marker_box = ttk.Combobox(box, values=list(MARKERS), state="readonly", width=22)
    marker_box.set(next(label for label, key in MARKERS.items() if key == settings["marker"]))
    marker_box.bind("<<ComboboxSelected>>", set_marker)
    marker_box.grid(row=0, column=1, padx=5)
    def set_label_pos(event):
        settings["label_pos"] = label_box.get()
        save_settings()

    tk.Label(box, text="Label position").grid(row=1, column=0, sticky="w", padx=5, pady=2)
    label_box = ttk.Combobox(box, values=list(LABEL_POSITIONS), state="readonly", width=22)
    label_box.set(settings["label_pos"])
    label_box.bind("<<ComboboxSelected>>", set_label_pos)
    label_box.grid(row=1, column=1, padx=5)
    numbers = [("font_pct", "Font size (% of image width)"), ("marker_pct", "Marker size (% of image width)")]
    for row, (key, label) in enumerate(numbers, start=2):
        var = tk.StringVar(value=f"{settings[key]:g}")
        var.trace_add("write", lambda *args, k=key, v=var: set_number(k, v))
        tk.Label(box, text=label).grid(row=row, column=0, sticky="w", padx=5, pady=2)
        tk.Spinbox(box, from_=0, to=20, increment=0.1, format="%.1f", width=6,
                   textvariable=var).grid(row=row, column=1, padx=5)
    colors = [("cross_color", "Marker colour"), ("text_color", "Font colour")]
    for row, (key, label) in enumerate(colors, start=len(numbers) + 2):
        swatch = tk.Label(box, width=8, bg=settings[key], relief="sunken")
        swatch.bind("<Button-1>", lambda event, k=key, s=swatch: pick_color(k, s))
        tk.Label(box, text=label).grid(row=row, column=0, sticky="w", padx=5, pady=2)
        swatch.grid(row=row, column=1, padx=5)

    tk.Button(win, text="Select image", width=22, command=pick_image).pack(pady=3)
    tk.Button(win, text="Select folder (batch)", width=22, command=pick_folder).pack(pady=(3, 15))
    win.wait_window()
    return paths

def is_dicom(path):
    try:
        with open(path, "rb") as f:
            f.seek(128)
            return f.read(4) == b"DICM"
    except OSError:
        return False

def load_image(path):
    if path.lower().endswith(".dcm") or is_dicom(path):
        ds = pydicom.dcmread(path)
        img = ds.pixel_array.astype(float)
        if img.ndim == 3 and img.shape[-1] != 3:
            img = img[0]
        if ds.get("PhotometricInterpretation") == "MONOCHROME1":
            img = img.max() - img
        lo, hi = np.percentile(img, (1, 99))
        return np.clip((img - lo) / (hi - lo), 0, 1)
    return Image.open(path)

fish = 1
count = 0
artists = []
result = None
press = None
px_scale = 1
base_px = 1

def size_px(key):
    return settings[key] / 100 * base_px

def label_position():
    if settings["marker"] == "none":
        return (0, 0, "center", "center")
    return LABEL_POSITIONS[settings["label_pos"]]

def label_xy(x, y):
    dx, dy = label_position()[:2]
    offset = size_px("marker_pct") / 2
    return x + dx * offset, y + dy * offset

def style_mark(dot, txt):
    dot.set_markersize(size_px("marker_pct") * px_scale)
    dot.set_markeredgewidth(size_px("marker_pct") / 8 * px_scale)
    txt.set_fontsize(size_px("font_pct") * px_scale)

def update_marks(*args):
    global px_scale
    ax.apply_aspect()
    height = ax.get_window_extent().height * 72 / fig.dpi
    px_scale = height / abs(ax.get_ylim()[1] - ax.get_ylim()[0])
    for dot, txt in artists:
        style_mark(dot, txt)

def add_mark(x, y):
    global count
    count += 1
    ha, va = label_position()[2:]
    dot, = ax.plot(x, y, marker=settings["marker"], linestyle="none",
                   color=settings["cross_color"], markerfacecolor="none")
    txt = ax.text(*label_xy(x, y), str(count), color=settings["text_color"], ha=ha, va=va)
    style_mark(dot, txt)
    artists.append((dot, txt))
    fig.canvas.draw_idle()

def on_press(event):
    global press
    if event.inaxes != ax or event.button != 1:
        return
    # do not annotate while the zoom/pan tool is active
    if fig.canvas.toolbar.mode != "":
        return
    box = ax.get_window_extent()
    press = {"x": event.x, "y": event.y, "xdata": event.xdata, "ydata": event.ydata,
             "xlim": ax.get_xlim(), "ylim": ax.get_ylim(),
             "width": box.width, "height": box.height, "panning": False}

def on_motion(event):
    if press is None or event.button != 1:
        return
    dx = event.x - press["x"]
    dy = event.y - press["y"]
    if dx * dx + dy * dy > 25:
        press["panning"] = True
    if press["panning"]:
        x0, x1 = press["xlim"]
        y0, y1 = press["ylim"]
        shift_x = dx * (x1 - x0) / press["width"]
        shift_y = dy * (y1 - y0) / press["height"]
        ax.set_xlim(x0 - shift_x, x1 - shift_x)
        ax.set_ylim(y0 - shift_y, y1 - shift_y)
        fig.canvas.draw_idle()

def on_release(event):
    global press
    if press is not None and not press["panning"]:
        add_mark(press["xdata"], press["ydata"])
    press = None

def zoom(factor, event):
    xlim = ax.get_xlim()
    ylim = ax.get_ylim()
    x = event.xdata if event.xdata is not None else sum(xlim) / 2
    y = event.ydata if event.ydata is not None else sum(ylim) / 2
    ax.set_xlim([x + (v - x) / factor for v in xlim])
    ax.set_ylim([y + (v - y) / factor for v in ylim])
    fig.canvas.draw_idle()

def on_scroll(event):
    if event.inaxes == ax:
        zoom(1.25 if event.step > 0 else 1 / 1.25, event)

def rotate():
    height = im.get_array().shape[0]
    data = np.rot90(im.get_array(), -1)
    im.set_data(data)
    im.set_extent((-0.5, data.shape[1] - 0.5, data.shape[0] - 0.5, -0.5))
    for dot, txt in artists:
        x = height - 1 - dot.get_ydata()[0]
        y = dot.get_xdata()[0]
        dot.set_data([x], [y])
        txt.set_position(label_xy(x, y))
    ax.set_xlim(-0.5, data.shape[1] - 0.5)
    ax.set_ylim(data.shape[0] - 0.5, -0.5)
    fig.canvas.toolbar.update()
    fig.canvas.toolbar.push_current()
    fig.canvas.draw_idle()

def on_key(event):
    global fish, count, result
    if event.key == "n":
        fish += 1
        count = 0
    elif event.key == "u" and artists:
        count = max(0, count - 1)
        dot, txt = artists.pop()
        dot.remove()
        txt.remove()
        fig.canvas.draw_idle()
    elif event.key == "s":
        rows, cols = im.get_array().shape[:2]
        ax.set_xlim(-0.5, cols - 0.5)
        ax.set_ylim(rows - 0.5, -0.5)
        extent = ax.get_window_extent().transformed(fig.dpi_scale_trans.inverted())
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=abs(ax.get_ylim()[1] - ax.get_ylim()[0]) / extent.height,
                    bbox_inches=extent)
        result = Image.open(buf).convert("RGB")
        plt.close(fig)
    elif event.key == "q":
        plt.close(fig)
    elif event.key == "r":
        rotate()
    elif event.key in ("+", "="):
        zoom(1.25, event)
    elif event.key in ("-", "_"):
        zoom(1 / 1.25, event)

def annotate(img, title):
    global fig, ax, im, fish, count, artists, result, press, base_px
    fish = 1
    count = 0
    artists = []
    result = None
    press = None
    fig, ax = plt.subplots()
    im = ax.imshow(img, cmap="gray")
    base_px = im.get_array().shape[1]
    ax.set_title(title, fontsize=9)
    fig.canvas.toolbar.push_current()
    ax.callbacks.connect("xlim_changed", update_marks)
    ax.callbacks.connect("ylim_changed", update_marks)
    fig.canvas.mpl_connect("resize_event", update_marks)
    fig.canvas.mpl_connect("button_press_event", on_press)
    fig.canvas.mpl_connect("motion_notify_event", on_motion)
    fig.canvas.mpl_connect("button_release_event", on_release)
    fig.canvas.mpl_connect("scroll_event", on_scroll)
    fig.canvas.mpl_connect("key_press_event", on_key)
    update_marks()
    plt.show()
    return result

while True:
    paths = start_screen()
    if not paths:
        break
    results = []
    for i, path in enumerate(paths, 1):
        if len(paths) > 1:
            title = (f"{os.path.basename(path)} ({i}/{len(paths)})\n"
                     "click = mark | drag = pan | +/-/wheel = zoom | h = reset view\n"
                     "r = rotate | n = new fish | u = undo | s = save and next | q = cancel batch")
        else:
            title = ("click = mark | drag = pan | +/-/wheel = zoom | h = reset view\n"
                     "r = rotate | n = new fish | u = undo | s = save | q = cancel")
        annotated = annotate(load_image(path), title)
        if annotated is None:
            break
        results.append((path, annotated))
    if len(results) != len(paths):
        continue
    if len(paths) == 1:
        out = filedialog.asksaveasfilename(
            title="Save image",
            initialfile=os.path.splitext(os.path.basename(paths[0]))[0] + "_annotated.jpg",
            defaultextension=".jpg",
            filetypes=[("JPEG", "*.jpg")])
        if out:
            results[0][1].save(out)
            print(f"Saved {out}")
    else:
        folder = filedialog.askdirectory(title="Select output folder")
        if folder:
            for path, annotated in results:
                name = os.path.splitext(os.path.basename(path))[0] + "_annotated.jpg"
                annotated.save(os.path.join(folder, name))
            print(f"Saved {len(results)} images to {folder}")