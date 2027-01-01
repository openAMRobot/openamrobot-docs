#!/usr/bin/env python3
"""Write the "Video and pictures" section (#media) of docs/assets/roadmap/robot.html with the three grocery videos and
their 21 pictures. Replaces the section that is there; durations and sizes are read from the files.

Usage: python3 media_section.py docs/assets/roadmap
"""
import os
import re
import struct
import sys

ROOT = sys.argv[1]
PAGE = os.path.join(ROOT, "robot.html")
VIDEOS = [
    ("openamrobot-2-store-1080p", "grocery-01", "Hub: replenishment and order picking",
     "The robot refills a pick face from the reserve rack, then picks two orders and brings them to the packing bench.", [
         ("11_hub_reserve_rack", "Stock tote drawn from the reserve rack onto the robot"),
         ("01_aisle_follow", "Drive to the pick face with the stock tote"),
         ("12_hub_pick_face", "A carton is set into its facing"),
         ("05_store_overview", "The hub from above at lunch peak, the picker in the next aisle"),
         ("02_pick_side", "Order picking, one arm in the shelf"),
         ("03_place_tote", "A bottle goes from the shelf into the order tote"),
         ("13_hub_packing_bench", "Order totes to the packing bench")]),
    ("openamrobot-2-store-case-exchange-1080p", "grocery-02", "Store: shelf-ready case exchange",
     "The robot takes an empty shelf-ready tray out of the shelf with both arms and puts a full case in its place.", [
         ("21_case_grasp", "Case grasp with both grippers, seen from the roll cage"),
         ("22_case_on_carrier", "The case is set on the carrier"),
         ("23_case_drive", "Drive to the shelf with the case"),
         ("24_case_tray_out", "The empty tray comes out of the shelf"),
         ("25_case_new_in", "The new case goes to the free position"),
         ("26_case_verify", "Check of the shelf with the head camera"),
         ("27_case_collection", "The empty tray goes to the collection container")]),
    ("openamrobot-2-store-morning-1080p", "grocery-03", "Store: morning readiness",
     "Before opening, the robot fills gaps, sets a bottle straight and reports an empty facing.", [
         ("04_front_low", "Arrival in the aisle before opening"),
         ("31_morning_carton", "A carton goes to a gap in the front row"),
         ("32_morning_stock_tote", "A bottle above the stock tote"),
         ("33_morning_bottle_straight", "The gripper sets a bottle straight"),
         ("34_morning_misplaced_item", "A misplaced item, seen from above"),
         ("35_morning_stockout", "An empty facing is found and reported"),
         ("36_morning_aisle", "The aisle near the end of the round")]),
]


def mp4_seconds(path):
    d = open(path, "rb").read()
    i = d.find(b"mvhd")
    ts, du = struct.unpack(">IQ", d[i + 24:i + 36]) if d[i + 4] == 1 else struct.unpack(">II", d[i + 16:i + 24])
    return du / ts


out = ['<main class="rm" style="padding-top:16px"><section class="card" id="media"><h2>Video and pictures</h2>'
       '<style>#media video{display:block;width:100%;max-width:960px;height:auto;aspect-ratio:16/9;background:#1b2530;border-radius:6px}'
       '#media h3{margin:22px 0 4px}#media ul{list-style:none;padding:0;margin:12px 0 0;display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px}'
       '#media li{margin:0;min-width:0}#media img{display:block;width:100%;height:auto;border-radius:4px;background:#e7ebe9}'
       '#media li span{display:block;font-size:12px;color:var(--mute);margin-top:4px}</style>\n'
       '<p>Three grocery workflows with OpenAMRobot 2.0: work in a hub, a case exchange in a store and the round before opening. All three in one video: <a href="https://www.youtube.com/watch?v=hA0ZFN_H0Jg" target="_blank" rel="noopener">YouTube, 2 min 51 s</a>.</p>\n'
       '<p class="small mute"><b>Simulation visualization.</b> Not footage of the real robot, not a capture of the robot software and not evidence of its behaviour. '
       'The robot steps are development targets; nothing shown was tested on hardware. The motion is illustrative: the speed factor of each shot is on the screen, and no cycle time can be read from it. '
       'In the first and the third video the fingers still touch products and shelf boards in places, by up to about 1 cm. '
       'Grocery is 3.0 scope; 2.0 is built for Use Case 1.</p>\n'
       '<p class="small mute">The robot in the videos and pictures is hardware rev 4.6 issue 6 in configuration A1, an interim state; the 3D view above can show another revision. '
       'The frames under the totes and the case carrier are concepts for the pictures, not designed parts. The card "Next on the roadmap, in design" at the end of each video '
       '(four steered wheels, a longer lift) shows ideas under discussion, not decided changes.</p>\n']
for n, (video, key, title, text, pictures) in enumerate(VIDEOS):
    full = os.path.join(ROOT, "media", video + ".mp4")
    out.append('<h3 id="%s">%s</h3><p>%s</p>' % (key, title, text))
    out.append('<video id="%s-video" controls preload="none" playsinline poster="media/store/thumbs/%s-poster.jpg" width="1920" height="1080" aria-label="%s (simulation visualization)">'
               '<source src="media/%s.mp4" type="video/mp4"></video>' % (key, video, title, video))
    out.append('<p class="small mute">1920 x 1080, 24 fps, H.264, no audio, %.1f s, %.1f MB. Download: <a href="media/%s.mp4" download>video (MP4)</a>, '
               '<a href="media/%s-poster.png">poster (PNG)</a>.</p>' % (mp4_seconds(full), os.path.getsize(full) / 1e6, video, video))
    out.append('<ul aria-label="Pictures: %s">' % title)
    for name, caption in pictures:
        out.append('<li><a href="media/store/%s.jpg"><img data-src="media/store/thumbs/%s.jpg" alt="%s (simulation visualization)" width="640" height="360" loading="lazy" decoding="async"></a>'
                   '<span>%s</span></li>' % (name, name, caption, caption))
    out.append('</ul>\n')
out.append('<p class="small mute">Pictures: 1920 x 1080, JPEG, each from a camera position that the video does not use; select a thumbnail for the full picture. '
           '<a href="media/store/contact_sheet.jpg">All pictures on one sheet (JPEG)</a>.</p>')
html = open(PAGE, encoding="utf-8").read()
m = re.search(r'<main class="rm" style="padding-top:16px"><section class="card" id="media">.*?(<script>\(function\(\)\{var im=.*?</script></section></main>)', html, flags=re.S)
assert m and html.count('id="media"') == 1
html = html[:m.start()] + "".join(out) + m.group(1) + html[m.end():]
open(PAGE, "w", encoding="utf-8").write(html)
