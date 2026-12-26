"""Conventional (non-AI) restoration for WhatsApp-compressed photos.
usage: python restore_photos.py <input dir> <output dir>
Cleans JPEG colour blotching, resamples 1.5x with Lanczos, sharpens edges only,
then adds a little fine luminance grain. Nothing is generated or invented."""
import sys, glob, os, cv2, numpy as np
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
for i, p in enumerate(sorted(glob.glob(os.path.join(src, "*.jpeg")))):
    im = cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
    y, cr, cb = cv2.split(cv2.cvtColor(im, cv2.COLOR_BGR2YCrCb))
    cr, cb = (cv2.fastNlMeansDenoising(c, None, 4, 5, 15) for c in (cr, cb))
    y = cv2.fastNlMeansDenoising(y, None, 2, 5, 15)
    y, cr, cb = (cv2.resize(c, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_LANCZOS4) for c in (y, cr, cb))
    f = y.astype(np.float32)
    g = cv2.GaussianBlur(f, (0, 0), 1.0)
    edge = cv2.magnitude(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))
    mask = cv2.GaussianBlur(np.clip((edge - 12) / 60, 0, 1), (0, 0), 1.5)
    detail = np.clip(f - cv2.GaussianBlur(f, (0, 0), 1.6), -14, 14)
    f = f + detail * 0.75 * mask
    f = f + 0.10 * (f - cv2.GaussianBlur(f, (0, 0), 30))          # gentle local contrast
    rng = np.random.default_rng(7 + i)
    f += cv2.GaussianBlur(rng.normal(0, 1, f.shape).astype(np.float32), (0, 0), 0.7) * 3.2
    res = cv2.cvtColor(cv2.merge([np.clip(f, 0, 255).astype(np.uint8), cr, cb]), cv2.COLOR_YCrCb2BGR)
    cv2.imencode(".png", res)[1].tofile(os.path.join(out, f"photo{i+1}.png"))
    print(i + 1, os.path.basename(p), res.shape)
