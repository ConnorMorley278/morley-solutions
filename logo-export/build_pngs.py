"""Auto-crop logo PNGs and rebuild all sizes with uniform padding."""
from PIL import Image
from pathlib import Path

DIR = Path(__file__).resolve().parent

def bbox_of(img, transparent_bg):
    """Return bbox of non-background pixels."""
    if transparent_bg:
        # alpha > 0
        alpha = img.split()[-1]
        return alpha.getbbox()
    else:
        # not pure white
        gray = img.convert("L")
        # invert so white becomes 0
        inv = Image.eval(gray, lambda v: 255 - v)
        return inv.getbbox()

def crop_and_pad(src_path, transparent_bg, pad_ratio=0.06, target_w=None, square=False):
    """Crop tightly, then pad equally. pad_ratio is fraction of cropped width."""
    img = Image.open(src_path).convert("RGBA")
    bb = bbox_of(img, transparent_bg)
    if bb is None:
        return None
    cropped = img.crop(bb)
    cw, ch = cropped.size
    pad = int(round(cw * pad_ratio))
    if square:
        # square canvas sized to fit content + uniform pad
        side = max(cw, ch) + 2 * pad
        canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0) if transparent_bg else (255, 255, 255, 255))
        ox = (side - cw) // 2
        oy = (side - ch) // 2
        canvas.paste(cropped, (ox, oy), cropped if transparent_bg else None)
    else:
        nw, nh = cw + 2 * pad, ch + 2 * pad
        canvas = Image.new("RGBA", (nw, nh), (0, 0, 0, 0) if transparent_bg else (255, 255, 255, 255))
        canvas.paste(cropped, (pad, pad), cropped if transparent_bg else None)
    if target_w:
        tw = target_w
        th = int(round(canvas.size[1] * tw / canvas.size[0]))
        canvas = canvas.resize((tw, th), Image.LANCZOS)
    return canvas

# Process wide (use current 2048 render as high-res source)
for trans in [False, True]:
    src_name = "morley-solutions-logo-2048-transparent.png" if trans else "morley-solutions-logo-2048.png"
    src = DIR / src_name
    if not src.exists():
        print(f"missing {src}"); continue
    suffix = "-transparent" if trans else ""
    for w in [2048, 1024, 512]:
        out = crop_and_pad(src, transparent_bg=trans, square=False, target_w=w)
        out_path = DIR / f"morley-solutions-logo-{w}{suffix}.png"
        out.convert("RGBA" if trans else "RGB").save(out_path)
        print(f"wrote {out_path.name}  {out.size}")

# Square: use the wide content cropped, then center in square
for trans in [False, True]:
    src_name = "morley-solutions-logo-2048-transparent.png" if trans else "morley-solutions-logo-2048.png"
    src = DIR / src_name
    suffix = "-transparent" if trans else ""
    for w in [2048, 1024, 512]:
        out = crop_and_pad(src, transparent_bg=trans, square=True, target_w=w)
        out_path = DIR / f"morley-solutions-logo-square-{w}{suffix}.png"
        out.convert("RGBA" if trans else "RGB").save(out_path)
        print(f"wrote {out_path.name}  {out.size}")
