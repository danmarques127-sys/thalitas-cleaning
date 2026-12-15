#!/usr/bin/env python3
"""Image pipeline for thalitas-cleaning (v2).

Reads original photos from site-src/thalitas-cleaning/images/, fixes EXIF
orientation, strips metadata and writes WebP derivatives (800 px and 1600 px
wide, never upscaled) to thalitas-cleaning/assets/img/. Also builds the
favicon set, the header/footer logos and the Open Graph images.

Writes site-src/thalitas-cleaning/image-manifest.json with the real width and
height of every derivative, which build.py uses for width/height/srcset.

Usage:  python3 tools/optimize_images.py        (requires Pillow with WebP)
"""
import json
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "site-src/thalitas-cleaning/images"
SITE = ROOT / "thalitas-cleaning"
OUT = SITE / "assets/img"
ICONS = SITE / "assets/icons"
MANIFEST = ROOT / "site-src/thalitas-cleaning/image-manifest.json"

ROSE_BG = (253, 235, 231)   # #FDEBE7
CREAM = (255, 248, 245)     # #FFF8F5

# source file -> output base name (folder/name). Photos get 800 + 1600 widths.
PHOTOS = {
    # Founder (real photos)
    "thalita.jpg": "team/thalita-founder-cleaning",
    "thalita.jpeg": "team/thalita-founder-duster",
    "founder-thalita.jpg": "team/thalita-founder-portrait",
    # Real residential jobs
    "work-2.jpeg": "work/dishwasher-front-polished",
    "work-3.jpeg": "work/kitchen-floor-mopped",
    "work-4.jpeg": "work/kitchen-after-cleaning",
    "work-7.jpeg": "work/bathroom-vanity-cleaned",
    "work-10.jpeg": "work/hardwood-dining-room",
    "work-11.jpeg": "work/granite-counter-kitchen",
    "work-12.jpeg": "work/living-room-refreshed",
    "work-16.jpeg": "work/gas-stovetop-degreased",
    "work-17.jpeg": "work/bathroom-deep-cleaned",
    "work-20.jpeg": "work/marble-vanity-bathroom",
    "work-21.jpeg": "work/marble-vanity-detail",
    "work-27.jpeg": "work/microwave-interior-cleaned",
    "work-37.jpeg": "work/sink-grid-detail",
    "work-38.jpeg": "work/stainless-sink-cleaned",
    "work-39.jpeg": "work/glass-shower-cleaned",
    # Real move-in / move-out and renovation clean-ups
    "work-moveout-2.jpeg": "moveout/living-room-hardwood",
    "work-moveout-3.jpeg": "moveout/open-living-area",
    "work-moveout-5.jpeg": "moveout/galley-kitchen",
    "work-moveout-7.jpeg": "moveout/kitchen-sink-wall",
    "work-moveout-9.jpeg": "moveout/range-and-backsplash",
    "work-moveout-10.jpeg": "moveout/kitchen-and-hallway",
    "work-moveout-12.jpeg": "moveout/kitchen-overview",
    "work-moveout-14.jpeg": "moveout/undermount-sink-detail",
    "work-moveout-17.jpeg": "moveout/oak-floor-dining",
    "work-moveout-18.jpeg": "moveout/wall-oven-kitchen",
    "work-moveout-19.jpeg": "moveout/granite-island",
    "work-moveout-20.jpeg": "moveout/bathroom-shower",
    "work-moveout-21.jpeg": "moveout/hallway-hardwood",
    "work-moveout-22.jpeg": "moveout/modern-vanity",
    "work-moveout-23.jpeg": "moveout/empty-bedroom",
    "work-moveout-25.jpeg": "moveout/bedroom-move-in-ready",
    "work-moveout-26.jpeg": "moveout/hex-tile-bathroom",
    "work-moveout-29.jpeg": "moveout/living-room-move-in",
    "work-moveout-30.jpeg": "moveout/farmhouse-sink-kitchen",
    "work-moveout-31.jpeg": "moveout/white-range-kitchen",
    "work-moveout-32.jpeg": "moveout/renovated-kitchen",
    "work-moveout-33.jpeg": "moveout/empty-room-hardwood",
    "work-moveout-34.jpeg": "moveout/renovated-kitchen-range",
    # Client photo library (Google Drive, added 2026-12-15)
    "team-fridge-detail.jpg": "team/fridge-detail",
    "home-open-kitchen.jpg": "homes/open-kitchen",
    "home-living-room.jpg": "homes/living-room",
    "home-dining-room.jpg": "homes/dining-room",
    "home-primary-bedroom.jpg": "homes/primary-bedroom",
    "home-primary-bathroom.jpg": "homes/primary-bathroom",
    "home-wood-kitchen.jpg": "homes/wood-kitchen",
    "home-vaulted-bedroom.jpg": "homes/vaulted-bedroom",
    "home-sitting-room.jpg": "homes/sitting-room",
    "home-guest-bedroom.jpg": "homes/guest-bedroom",
    "moveout-white-island-kitchen.jpg": "moveout/white-island-kitchen",
    "moveout-vaulted-living-room.jpg": "moveout/vaulted-living-room",
    "moveout-sunlit-great-room.jpg": "moveout/sunlit-great-room",
    "moveout-apartment-kitchen.jpg": "moveout/apartment-kitchen",
    "newbuild-bedroom.jpg": "newbuild/bedroom",
    "newbuild-bathroom.jpg": "newbuild/bathroom",
    "newbuild-walk-in-shower.jpg": "newbuild/walk-in-shower",
    "newbuild-lower-level.jpg": "newbuild/lower-level",
    "ba-cooktop-before.jpg": "ba/cooktop-before",
    "ba-cooktop-after.jpg": "ba/cooktop-after",
    "ba-sink-before.jpg": "ba/sink-before",
    "ba-sink-after.jpg": "ba/sink-after",
    "ba-fan-before.jpg": "ba/fan-before",
    "ba-fan-after.jpg": "ba/fan-after",
    "ba-tub-before.jpg": "ba/tub-before",
    "ba-tub-after.jpg": "ba/tub-after",
    "ba-fridge-before.jpg": "ba/fridge-before",
    "ba-fridge-after.jpg": "ba/fridge-after",
    "ba-lamp-before.jpg": "ba/lamp-before",
    "ba-lamp-after.jpg": "ba/lamp-after",
    # Supporting images carried over from v1 (licensing: see ARCHITECTURE.md)
    "deep-cleaning.jpg": "stock/deep-cleaning-team",
    "recurring-cleaning.jpg": "stock/recurring-cleaning",
    "move-out.jpg": "stock/move-out-boxes",
    "post-construction.jpg": "stock/post-construction-vacuum",
    "move-out-cleaning.jpg": "stock/move-out-truck",
    "commercial-cleaning.jpg": "stock/office-floor-cleaning",
    "janitorial-cleaning.jpg": "stock/janitorial-lobby",
    "one-time-commercial.jpg": "stock/janitorial-supply-room",
    # Blog covers (carried over from v1 posts)
    "lvp-floor.jpg": "blog/lvp-floor-mop",
    "fridge-cleaning.jpeg": "blog/refrigerator-cleaning",
    "bed-sheets.jpg": "blog/fresh-bed-sheets",
    "eco-cleaning.jpg": "blog/eco-friendly-supplies",
    "bathroom-deep-clean.jpg": "blog/bathroom-deep-clean",
    "laundry-room-clean.jpg": "blog/laundry-room",
    "post-new.jpg": "blog/stove-degreasing",
}

# Images that also get a 1200x630 JPEG for Open Graph / Twitter cards.
OG = {
    "work/kitchen-after-cleaning", "work/glass-shower-cleaned",
    "moveout/living-room-hardwood", "moveout/renovated-kitchen",
    "stock/office-floor-cleaning", "team/thalita-founder-portrait",
    "blog/lvp-floor-mop", "blog/refrigerator-cleaning", "blog/fresh-bed-sheets",
    "blog/eco-friendly-supplies", "blog/bathroom-deep-clean", "blog/laundry-room",
    "blog/stove-degreasing", "stock/move-out-truck",
    "ba/fan-after", "ba/tub-after", "newbuild/bathroom", "stock/janitorial-lobby",
}

WIDTHS = (800, 1600)


def load(name):
    im = Image.open(SRC / name)
    im = ImageOps.exif_transpose(im)  # fix phone orientation
    return im


def save_webp(im, path, quality=78):
    path.parent.mkdir(parents=True, exist_ok=True)
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
    im.save(path, "WEBP", quality=quality, method=6)  # no exif/icc passed


def resize_w(im, w):
    if im.width <= w:
        return im.copy()
    h = round(im.height * w / im.width)
    return im.resize((w, h), Image.LANCZOS)


def cover(im, size):
    return ImageOps.fit(im.convert("RGB"), size, Image.LANCZOS, centering=(0.5, 0.4))


def main():
    manifest = {}
    for src, base in PHOTOS.items():
        im = load(src)
        entry = {"variants": {}}
        for w in WIDTHS:
            r = resize_w(im, w)
            rel = f"assets/img/{base}-{w}.webp"
            save_webp(r.convert("RGB"), SITE / rel)
            entry["variants"][str(w)] = {"src": rel, "width": r.width, "height": r.height}
            if im.width <= w:
                break  # never upscale: the smaller variant is already full size
        if base in OG:
            rel = f"assets/img/og/{base.split('/')[-1]}.jpg"
            (SITE / rel).parent.mkdir(parents=True, exist_ok=True)
            cover(im, (1200, 630)).save(SITE / rel, "JPEG", quality=82, optimize=True, progressive=True)
            entry["og"] = rel
        manifest[base] = entry

    # --- Brand: wordmark (black, transparent) and rosé emblem ----------------
    word = Image.open(SRC / "logo.png").convert("RGBA")
    word = word.crop(word.getbbox())
    for h in (64, 128):
        r = word.resize((round(word.width * h / word.height), h), Image.LANCZOS)
        rel = f"assets/img/brand/thalitas-wordmark-{h}.webp"
        save_webp(r, SITE / rel, quality=90)
        manifest[f"brand/wordmark-{h}"] = {"variants": {"x": {"src": rel, "width": r.width, "height": r.height}}}

    emblem = Image.open(SRC / "logo2.png").convert("RGBA")
    emblem = emblem.crop(emblem.getbbox())
    for h in (160, 320):
        r = emblem.resize((round(emblem.width * h / emblem.height), h), Image.LANCZOS)
        rel = f"assets/img/brand/thalitas-emblem-{h}.webp"
        save_webp(r, SITE / rel, quality=88)
        manifest[f"brand/emblem-{h}"] = {"variants": {"x": {"src": rel, "width": r.width, "height": r.height}}}

    # Floral line art (decorative background)
    floral = Image.open(SRC / "water-bubbles-soft.png").convert("RGBA")
    floral = floral.crop(floral.getbbox())
    r = resize_w(floral, 1600)
    rel = "assets/img/brand/floral-line-art-1600.webp"
    save_webp(r, SITE / rel, quality=70)
    manifest["brand/floral"] = {"variants": {"1600": {"src": rel, "width": r.width, "height": r.height}}}

    # --- Favicons from the rosé emblem ---------------------------------------
    ICONS.mkdir(parents=True, exist_ok=True)

    def square(img, size, pad_ratio=0.06, bg=None):
        side = max(img.width, img.height)
        pad = round(side * pad_ratio)
        canvas = Image.new("RGBA", (side + 2 * pad, side + 2 * pad), bg or (0, 0, 0, 0))
        canvas.paste(img, ((canvas.width - img.width) // 2, (canvas.height - img.height) // 2), img)
        return canvas.resize((size, size), Image.LANCZOS)

    def png(img, path):
        # 256-colour palette keeps icons small (512 px icon: ~340 KB -> < 100 KB)
        img.quantize(colors=256, method=Image.Quantize.FASTOCTREE).save(path, optimize=True)

    for s in (16, 32, 192, 512):
        png(square(emblem, s), ICONS / f"favicon-{s}.png")
    # Apple touch icon: opaque background (iOS fills transparency with black)
    png(square(emblem, 180, 0.08, ROSE_BG + (255,)).convert("RGB"), ICONS / "apple-touch-icon.png")
    # Maskable: logo inside the 80 % safe zone on a solid background
    png(square(emblem, 512, 0.22, ROSE_BG + (255,)).convert("RGB"), ICONS / "maskable-512.png")
    # favicon.ico at the site root (16/32/48)
    square(emblem, 256).save(SITE / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])

    # --- Default Open Graph image: emblem + founder photo --------------------
    og = Image.new("RGB", (1200, 630), CREAM)
    left = Image.new("RGB", (600, 630), ROSE_BG)
    og.paste(left, (0, 0))
    e = emblem.copy()
    e.thumbnail((470, 470), Image.LANCZOS)
    og.paste(e, ((600 - e.width) // 2, (630 - e.height) // 2), e)
    photo = cover(load("thalita.jpg"), (600, 630))
    og.paste(photo, (600, 0))
    og.save(SITE / "assets/img/og/thalitas-cleaning-default.jpg", "JPEG", quality=84, optimize=True, progressive=True)
    manifest["og/default"] = {"og": "assets/img/og/thalitas-cleaning-default.jpg"}

    MANIFEST.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(f"{len(manifest)} entries -> {MANIFEST.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
