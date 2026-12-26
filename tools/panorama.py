"""Stitch frames of a panning clip into one wide still. usage: panorama.py <frames dir> <out.png>"""
import sys, glob, cv2
fr = [cv2.imread(p) for p in sorted(glob.glob(sys.argv[1] + "/*.png"))]
s = cv2.Stitcher_create(cv2.Stitcher_PANORAMA)
st, im = s.stitch(fr); print("frames", len(fr), "status", st, None if im is None else im.shape)
if st == 0: cv2.imwrite(sys.argv[2], im)
