"""Export web images. usage: export_images.py <restored dir> <pano.png> <stills dir> <site img dir>"""
import sys, os, glob, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
rest, pano, stills, out = sys.argv[1:5]; os.makedirs(out, exist_ok=True)
def save(im, name, widths, q=84):
    for w in widths:
        r = im if w >= im.width else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        r.save(os.path.join(out, f"{name}-{w}.webp"), quality=q, method=5)
    print(name, im.size, flush=True)
def panorama():
    p = cv2.copyMakeBorder(cv2.imread(pano), 20, 20, 20, 20, cv2.BORDER_CONSTANT); z = (p.max(2) < 3).astype(np.uint8)
    n, lab = cv2.connectedComponents(z)                       # only black joined to the border is empty
    border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    empty = (np.isin(lab, border[border > 0])).astype(np.uint8) * 255
    empty = cv2.morphologyEx(empty, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    a = 255 - cv2.dilate(empty, np.ones((7, 7), np.uint8))
    p, a = p[20:-20, 20:-20], a[20:-20, 20:-20]
    a[:4] = a[-4:] = 0; a[:, :4] = a[:, -4:] = 0
    save(Image.fromarray(np.dstack([cv2.cvtColor(p, cv2.COLOR_BGR2RGB), a])), "panorama", (4200, 2200), 80)
names = {1: "number-five", 2: "tackle", 3: "hands-on-hips", 4: "signal", 5: "camera"}
jobs = [panorama]
for i, n in names.items():
    im = Image.open(os.path.join(rest, f"photo{i}.png"))
    jobs.append(lambda im=im, n=n: save(im, n, (im.width, 800) if im.width > 1000 else (im.width,)))
for p in glob.glob(os.path.join(stills, "*.png")):
    im = Image.open(p).convert("RGB")
    jobs.append(lambda im=im, p=p: save(im, os.path.splitext(os.path.basename(p))[0], (im.width, 900)))
with ThreadPoolExecutor(4) as ex: list(ex.map(lambda f: f(), jobs))
