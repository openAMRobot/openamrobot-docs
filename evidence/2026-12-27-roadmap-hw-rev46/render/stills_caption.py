"""Burn the caption line into the bottom of each still, write the JPEG (1 MB at most) and its 640 px thumbnail.
python3 stills_caption.py <png dir> <jpeg out dir> <caption>
The thumbnails go to <jpeg out dir>/thumbs. Sizes: check_roadmap.py PICTURE_MAX_BYTES and THUMB_MAX_BYTES."""
import glob
import io
import os
import sys

from PIL import Image, ImageDraw, ImageFont


def font_file():
    for f in ("/usr/share/fonts/opentype/inter/Inter-Medium.otf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(f):
            return f
    import matplotlib   # the font file that matplotlib carries, where the system has none of the above
    return os.path.join(matplotlib.get_data_path(), "fonts", "ttf", "DejaVuSans.ttf")


def jpeg(im, path, limit, q):
    while True:
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=q, optimize=True, progressive=True)
        if buf.tell() <= limit or q <= 60:
            break
        q -= 2
    with open(path, "wb") as f:
        f.write(buf.getvalue())
    return q, buf.tell()


def main():
    src, dst, caption = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(os.path.join(dst, "thumbs"), exist_ok=True)
    font = font_file()
    for f in sorted(glob.glob(os.path.join(src, "*.png"))):
        im = Image.open(f).convert("RGB")
        w, h = im.size
        d = ImageDraw.Draw(im, "RGBA")
        band = round(h * 0.05)
        d.rectangle([0, h - band, w, h], fill=(21, 46, 69, 225))
        ft = ImageFont.truetype(font, round(h * 0.022))
        d.text(((w - d.textlength(caption, font=ft)) / 2, h - band / 2), caption, font=ft, fill=(255, 255, 255, 255), anchor="lm")
        name = os.path.basename(f)[:-4] + ".jpg"
        q, size = jpeg(im, os.path.join(dst, name), 1_000_000, 90)
        tq, tsize = jpeg(im.resize((640, round(640 * h / w)), Image.LANCZOS), os.path.join(dst, "thumbs", name), 120_000, 82)
        print(name, w, h, "q", q, size, "thumb q", tq, tsize)


if __name__ == "__main__":
    main()
