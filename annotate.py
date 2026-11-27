import csv
import numpy as np
import tkinter as tk
from tkinter import filedialog
import matplotlib.pyplot as plt
import pydicom
from PIL import Image

plt.rcParams["keymap.save"] = []
plt.rcParams["keymap.quit"] = []
plt.rcParams["keymap.home"] = ["h", "home"]

root = tk.Tk()
root.withdraw()
path = filedialog.askopenfilename(
    title="Select image",
    filetypes=[("Images", "*.dcm *.png *.jpg *.jpeg *.tif *.tiff *.bmp"), ("All files", "*.*")])
if not path:
    raise SystemExit

if path.lower().endswith(".dcm"):
    ds = pydicom.dcmread(path)
    img = ds.pixel_array.astype(float)
    if img.ndim == 3 and img.shape[-1] != 3:
        img = img[0]
    if ds.get("PhotometricInterpretation") == "MONOCHROME1":
        img = img.max() - img
    lo, hi = np.percentile(img, (1, 99))
    img = np.clip((img - lo) / (hi - lo), 0, 1)
else:
    img = Image.open(path)

fig, ax = plt.subplots()
ax.imshow(img, cmap="gray")
ax.set_title("Click vertebrae | r = new fish | u = undo | s = save | q = quit")

points = []   # (fish, vertebra, x, y)
fish = 1
count = 0
artists = []

def on_click(event):
    global count
    if event.inaxes != ax or event.button != 1:
        return
    # do not annotate while the zoom/pan tool is active
    if fig.canvas.toolbar.mode != "":
        return
    count += 1
    points.append((fish, count, event.xdata, event.ydata))
    dot, = ax.plot(event.xdata, event.ydata, "r.", markersize=4)
    txt = ax.text(event.xdata + 3, event.ydata - 3, str(count), color="yellow", fontsize=8)
    artists.append((dot, txt))
    fig.canvas.draw_idle()

def on_key(event):
    global fish, count
    if event.key == "r":
        fish += 1
        count = 0
        print(f"Fish {fish}")
    elif event.key == "u" and points:
        points.pop()
        count = max(0, count - 1)
        dot, txt = artists.pop()
        dot.remove()
        txt.remove()
        fig.canvas.draw_idle()
    elif event.key == "s":
        out = filedialog.asksaveasfilename(
            title="Save image",
            defaultextension=".png",
            filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")])
        if out:
            extent = ax.get_window_extent().transformed(fig.dpi_scale_trans.inverted())
            fig.savefig(out, dpi=200, bbox_inches=extent)
            with open(out.rsplit(".", 1)[0] + "_points.csv", "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["fish", "vertebra", "x", "y"])
                w.writerows(points)
            print(f"Saved {out}")
    elif event.key == "q":
        plt.close(fig)

fig.canvas.mpl_connect("button_press_event", on_click)
fig.canvas.mpl_connect("key_press_event", on_key)
plt.show()