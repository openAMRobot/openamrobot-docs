"""Contact sheets: python3 sheet.py <out.jpg> <title> <cols> <cell w> <label>=<image> ...  (JPEG at most 1 MB)."""
import io, sys
from PIL import Image, ImageDraw, ImageFont
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
out, title, cols, cw = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
items = [a.split("=", 1) for a in sys.argv[5:]]
ims = [Image.open(p).convert("RGB") for _, p in items]
ch = max(round(cw * im.height / im.width) for im in ims)
gap, top, lab = 8, 40, 24
rows = (len(ims) + cols - 1) // cols
sh = Image.new("RGB", (gap + cols * (cw + gap), top + rows * (ch + lab + gap)), (246, 248, 247))
d = ImageDraw.Draw(sh)
d.text((gap, 10), title, font=ImageFont.truetype(BOLD, 20), fill=(20, 33, 32))
f = ImageFont.truetype(REG, 15)
for i, ((name, _), im) in enumerate(zip(items, ims)):
    x, y = gap + (i % cols) * (cw + gap), top + (i // cols) * (ch + lab + gap)
    d.text((x, y), name, font=f, fill=(20, 33, 32))
    sh.paste(im.resize((cw, round(cw * im.height / im.width)), Image.LANCZOS), (x, y + lab))
q = 88
while True:
    buf = io.BytesIO(); sh.save(buf, "JPEG", quality=q, optimize=True, progressive=True)
    if buf.tell() <= 1_000_000 or q <= 50: break
    q -= 3
open(out, "wb").write(buf.getvalue()); print(out, sh.size, "q", q, buf.tell())
