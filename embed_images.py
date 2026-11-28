"""
Embeds every local photo used in an HTML file directly into the page,
so the page works on phones and anywhere else with no separate image files.

How to use:
1. Put this script, your HTML file, and all your photos in the SAME folder.
2. Install Pillow once:   pip install pillow
3. Run:                   python embed_images.py floral-epiphany.html
4. Open the new file:     floral-epiphany-embedded.html

Your original HTML file is not changed.
"""
import base64
import io
import os
import re
import sys

from PIL import Image, ImageOps

MAX_WIDTH = 1400   # photos are shrunk to this width (keeps the page fast on phones)
QUALITY = 82       # JPEG/WebP quality


def encode(path):
    im = Image.open(path)
    im = ImageOps.exif_transpose(im)  # fixes sideways iPhone photos
    if im.width > MAX_WIDTH:
        im = im.resize((MAX_WIDTH, round(im.height * MAX_WIDTH / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
    if has_alpha:
        im.convert("RGBA").save(buf, "WEBP", quality=QUALITY)
        mime = "image/webp"
    else:
        im.convert("RGB").save(buf, "JPEG", quality=QUALITY, optimize=True)
        mime = "image/jpeg"
    return "data:%s;base64,%s" % (mime, base64.b64encode(buf.getvalue()).decode())


def main():
    if len(sys.argv) < 2:
        print("Usage: python embed_images.py your-page.html")
        sys.exit(1)

    src_html = sys.argv[1]
    folder = os.path.dirname(os.path.abspath(src_html))
    html = open(src_html, encoding="utf-8").read()
    cache, missing = {}, []

    def swap(match):
        start, name, end = match.group(1), match.group(2), match.group(3)
        if name.startswith(("data:", "http://", "https://")):
            return match.group(0)
        path = os.path.join(folder, name)
        if not os.path.isfile(path):
            missing.append(name)
            return match.group(0)
        if name not in cache:
            cache[name] = encode(path)
            print("Embedded", name)
        return start + cache[name] + end

    html = re.sub(r'(<img\b[^>]*?\bsrc=")([^"]+)(")', swap, html)

    out = os.path.splitext(src_html)[0] + "-embedded.html"
    open(out, "w", encoding="utf-8").write(html)
    print("\nSaved:", out)

    if missing:
        print("\nCould not find these photos (name or capitalization may not match):")
        for name in sorted(set(missing)):
            print("  -", name)
        print("\nFiles in the folder:")
        for f in sorted(os.listdir(folder)):
            print("  ", f)


main()
