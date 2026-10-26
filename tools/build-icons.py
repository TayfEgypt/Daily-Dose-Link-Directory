"""Rebuild the app icons from the sun mark in the vertical lockup.

The mark is isolated by its real alpha bounding box (not a guessed
percentage of the lockup width, which is what clipped the ring's
right-hand dots last time), then centred on the brand cream.
"""
import sys
from PIL import Image

SRC = "Brand Assets/Logos/DDCR Logos in Green (PNG)/2x/DDCR Logo Vertical@2x.png"
CREAM = (255, 245, 213)          # #FFF5D5
ALPHA_FLOOR = 16                 # ignore the stray near-transparent fringe

def mark():
    """The sun mark, cropped tight to its own alpha bounding box."""
    im = Image.open(SRC).convert("RGBA")
    a = im.getchannel("A")
    W, H = im.size
    px = a.load()

    # The lockup is [mark] [gap] [wordmark]; the first run of empty
    # columns wide enough to be the gap ends the mark.
    filled = [any(px[x, y] > ALPHA_FLOOR for y in range(H)) for x in range(W)]
    gap_start = None
    cut = W
    for x in range(W):
        if not filled[x]:
            if gap_start is None:
                gap_start = x
        else:
            if gap_start is not None and x - gap_start >= 60:
                cut = gap_start
                break
            gap_start = None

    region = im.crop((0, 0, cut, H))
    box = region.getchannel("A").point(lambda v: 255 if v > ALPHA_FLOOR else 0).getbbox()
    return region.crop(box), box

def icon(mk, size, pad):
    """Centre `mk` on a cream square of `size`, with `pad` fraction of
    the side left clear on the mark's longest axis."""
    inner = round(size * (1 - 2 * pad))
    scale = inner / max(mk.size)
    w, h = max(1, round(mk.width * scale)), max(1, round(mk.height * scale))
    art = mk.resize((w, h), Image.LANCZOS)
    canvas = Image.new("RGB", (size, size), CREAM)
    canvas.paste(art, ((size - w) // 2, (size - h) // 2), art)
    return canvas

mk, box = mark()
print("mark bbox in lockup:", box, "->", mk.size)

out = sys.argv[1] if len(sys.argv) > 1 else "."
icon(mk, 512, 0.17).save(out + "/icon-512.png", optimize=True)
icon(mk, 192, 0.17).save(out + "/icon-192.png", optimize=True)
# The favicon renders as small as 16px, where 17% padding costs detail
# the ring cannot spare, so it sits a little tighter in its square.
fav = icon(mk, 256, 0.09)
fav.save(out + "/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
print("written to", out)
