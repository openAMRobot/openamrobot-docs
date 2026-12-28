# contact sheet: python3 sheet.py out.png cols tileW img1 img2 ...
import sys
from PIL import Image, ImageDraw
out, cols, tw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); files = sys.argv[4:]
ims = [Image.open(f).convert('RGB') for f in files]
th = int(tw * ims[0].height / ims[0].width); rows = (len(ims) + cols - 1) // cols
sh = Image.new('RGB', (cols * tw, rows * th), (20, 20, 20)); d = ImageDraw.Draw(sh)
for i, im in enumerate(ims):
    x, y = (i % cols) * tw, (i // cols) * th
    sh.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
    d.rectangle([x, y, x + 150, y + 13], fill=(0, 0, 0)); d.text((x + 3, y + 1), files[i].split('/')[-1][:24], fill=(255, 255, 0))
sh.save(out)
