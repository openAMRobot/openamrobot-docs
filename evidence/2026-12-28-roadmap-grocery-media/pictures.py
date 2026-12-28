#!/usr/bin/env python3
"""Pictures, thumbnails, posters and the contact sheet of the "Video and pictures" section of docs/assets/roadmap/robot.html.

Usage: python3 pictures.py <media folder of pull request 159> docs/assets/roadmap/media
The 21 pictures and the three PNG posters are copied without change; thumbnails and the contact sheet are made here (Pillow).
Five pictures, the first video and its poster take the addresses of the files of 4 Nov 2026, because botshare.ai loads these addresses.
"""
import glob
import os
import shutil
import sys

from PIL import Image

SRC, OUT = sys.argv[1], sys.argv[2]
POSTERS = {"grocery-01-hub-replenish-and-pick": "openamrobot-2-store-1080p",
           "grocery-02-store-case-exchange": "openamrobot-2-store-case-exchange-1080p",
           "grocery-03-store-morning-readiness": "openamrobot-2-store-morning-1080p"}
# video of pull request 159: file name in media/store of its stills 01 to 07
PICTURES = {
    "grocery-01": ["11_hub_reserve_rack", "01_aisle_follow", "12_hub_pick_face", "05_store_overview",
                   "02_pick_side", "03_place_tote", "13_hub_packing_bench"],
    "grocery-02": ["21_case_grasp", "22_case_on_carrier", "23_case_drive", "24_case_tray_out",
                   "25_case_new_in", "26_case_verify", "27_case_collection"],
    "grocery-03": ["04_front_low", "31_morning_carton", "32_morning_stock_tote", "33_morning_bottle_straight",
                   "34_morning_misplaced_item", "35_morning_stockout", "36_morning_aisle"],
}
STORE = os.path.join(OUT, "store")


def jpeg(im, path, quality):
    im.save(path, quality=quality, optimize=True, progressive=True)


sheet = Image.new("RGB", (3 * 640 + 4 * 12, 7 * 360 + 8 * 12), (27, 37, 48))
for col, (key, pictures) in enumerate(PICTURES.items()):
    for row, name in enumerate(pictures):
        (src,) = glob.glob(os.path.join(SRC, "stills", "%s-still-%02d-*.jpg" % (key, row + 1)))
        shutil.copyfile(src, os.path.join(STORE, name + ".jpg"))
        small = Image.open(src).convert("RGB").resize((640, 360), Image.LANCZOS)
        jpeg(small, os.path.join(STORE, "thumbs", name + ".jpg"), 80)
        sheet.paste(small, (12 + col * 652, 12 + row * 372))
jpeg(sheet, os.path.join(STORE, "contact_sheet.jpg"), 80)
for a, b in POSTERS.items():
    shutil.copyfile(os.path.join(SRC, a + "-poster.png"), os.path.join(OUT, b + "-poster.png"))
    jpeg(Image.open(os.path.join(SRC, a + "-poster.png")).convert("RGB").resize((960, 540), Image.LANCZOS),
         os.path.join(STORE, "thumbs", b + "-poster.jpg"), 78)
