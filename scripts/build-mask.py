# Cuts the person out of assets/photo.png into assets/mask.png (GrabCut, seeded by hand-placed regions).
# Run: python scripts/build-mask.py   (needs opencv-python)
import cv2, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
img = cv2.imread(str(ROOT / "assets/photo.png")); h, w = img.shape[:2]
mask = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
cv2.ellipse(mask, (125, 190), (125, 175), 0, 0, 360, cv2.GC_PR_FGD, -1)   # head
cv2.rectangle(mask, (0, 250), (330, h), cv2.GC_PR_FGD, -1)                   # hoodie
cv2.ellipse(mask, (130, 190), (85, 120), 0, 0, 360, cv2.GC_FGD, -1)         # face core
cv2.rectangle(mask, (40, 15), (200, 60), cv2.GC_FGD, -1)                     # hair
cv2.rectangle(mask, (60, 330), (300, h), cv2.GC_FGD, -1)                     # hoodie core
cv2.rectangle(mask, (265, 0), (w, 120), cv2.GC_BGD, -1)                       # wood top-right
cv2.rectangle(mask, (300, 120), (w, 240), cv2.GC_BGD, -1)                     # trees right
cv2.rectangle(mask, (0, 135), (10, 255), cv2.GC_BGD, -1)                       # window light left of the face
bg = np.zeros((1, 65)); fg = np.zeros((1, 65))
cv2.grabCut(img, mask, None, bg, fg, 10, cv2.GC_INIT_WITH_MASK)
m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
m = cv2.GaussianBlur(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), (7, 7), 0)
cv2.imwrite(str(ROOT / "assets/mask.png"), m)
