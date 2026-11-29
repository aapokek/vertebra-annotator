import io
import os
import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox
import matplotlib.pyplot as plt
import pydicom
from PIL import Image

plt.rcParams["keymap.save"] = []
plt.rcParams["keymap.quit"] = []
plt.rcParams["keymap.home"] = ["h", "home"]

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
              "r = new fish (numbering restarts at 1)\n"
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

def on_click(event):
    global count
    if event.inaxes != ax or event.button != 1:
        return
    # do not annotate while the zoom/pan tool is active
    if fig.canvas.toolbar.mode != "":
        return
    count += 1
    dot, = ax.plot(event.xdata, event.ydata, "r.", markersize=4)
    txt = ax.text(event.xdata + 3, event.ydata - 3, str(count), color="yellow", fontsize=8)
    artists.append((dot, txt))
    fig.canvas.draw_idle()

def on_key(event):
    global fish, count, result
    if event.key == "r":
        fish += 1
        count = 0
        print(f"Fish {fish}")
    elif event.key == "u" and artists:
        count = max(0, count - 1)
        dot, txt = artists.pop()
        dot.remove()
        txt.remove()
        fig.canvas.draw_idle()
    elif event.key == "s":
        extent = ax.get_window_extent().transformed(fig.dpi_scale_trans.inverted())
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=200, bbox_inches=extent)
        result = Image.open(buf).convert("RGB")
        plt.close(fig)
    elif event.key == "q":
        plt.close(fig)

def annotate(img, title):
    global fig, ax, fish, count, artists, result
    fish = 1
    count = 0
    artists = []
    result = None
    fig, ax = plt.subplots()
    ax.imshow(img, cmap="gray")
    ax.set_title(title)
    fig.canvas.mpl_connect("button_press_event", on_click)
    fig.canvas.mpl_connect("key_press_event", on_key)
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
                     "Click vertebrae | r = new fish | u = undo | s = save and next | q = cancel batch")
        else:
            title = "Click vertebrae | r = new fish | u = undo | s = save | q = cancel"
        annotated = annotate(load_image(path), title)
        if annotated is None:
            break
        results.append((path, annotated))
    if len(results) != len(paths):
        continue
    if len(paths) == 1:
        out = filedialog.asksaveasfilename(
            title="Save image",
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")])
        if out:
            results[0][1].save(out)
            print(f"Saved {out}")
    else:
        folder = filedialog.askdirectory(title="Select output folder")
        if folder:
            for path, annotated in results:
                name = os.path.splitext(os.path.basename(path))[0] + "_annotated.png"
                annotated.save(os.path.join(folder, name))
            print(f"Saved {len(results)} images to {folder}")