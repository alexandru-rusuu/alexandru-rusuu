# Turns assets/photo.png into assets/face.json: a grid of [char, brightness] cells
# that build-terminal.mjs renders as the ASCII portrait.
#   1. cut the person out with assets/mask.png (made by build-mask.py)
#   2. even out the lighting (CLAHE) and darken edges so eyes, nose and mouth read
#   3. split the photo into a COLS x ROWS grid and map each cell's brightness to a glyph
# Run: python scripts/build-ascii.py   (needs opencv-python + numpy)
import json
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
COLS = 92
CHAR_ASPECT = 5.5 / 10.7           # glyph width / line height in the SVG (10px Consolas, 10.7px rows)
RAMP = " .:-=+*o#%@"              # light -> dense: bright pixels get dense glyphs on a dark terminal

img = cv2.imread(str(ROOT / "assets/photo.png"))
mask = cv2.imread(str(ROOT / "assets/mask.png"), cv2.IMREAD_GRAYSCALE) / 255.0
H, W = img.shape[:2]
ROWS = round(COLS * CHAR_ASPECT * H / W)

g = cv2.cvtColor(cv2.bilateralFilter(img, 9, 70, 9), cv2.COLOR_BGR2GRAY)
g = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(6, 6)).apply(g).astype(float)
edges = np.abs(g - cv2.GaussianBlur(g, (0, 0), 3))
g = np.clip(g - 0.8 * edges, 0, 255) * mask

small = cv2.resize(g, (COLS, ROWS), interpolation=cv2.INTER_AREA)
msmall = cv2.resize(mask, (COLS, ROWS), interpolation=cv2.INTER_AREA)
lo, hi = np.percentile(small[msmall > 0.6], [3, 99])     # stretch to the person's own range
small = np.clip((small - lo) / (hi - lo), 0, 1) ** 0.75 * np.clip(msmall * 1.4, 0, 1)


rows = []
for y in range(ROWS):
    row = []
    for x in range(COLS):
        v = float(small[y, x])
        ch = RAMP[min(len(RAMP) - 1, int(v * len(RAMP)))]
        row.append([ch, round(v, 3) if ch != " " else 0])
    rows.append(row)

(ROOT / "assets/face.json").write_text(json.dumps({"C": COLS, "R": ROWS, "rows": rows}, separators=(",", ":")))
print(f"face.json: {COLS}x{ROWS}")
print("\n".join("".join(c for c, _ in r) for r in rows))
