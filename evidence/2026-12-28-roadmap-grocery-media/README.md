# Grocery videos on the Robot page of the roadmap

Date: 28 December 2026. Repository `openAMRobot/openamrobot-docs`, branch `media/roadmap-grocery-videos`, parent
`5826a0dbbe57d55a2e86740688279a29efbbaea9` (`main`). Requested by the project lead: the roadmap shows the new grocery videos and
pictures where the dark-store video was, and the files stand where the earlier ones stood, because other sites load them from there.

## Who loads the roadmap media

Crawl of 28 December 2026 (sitemap and internal links; 46 addresses of botshare.ai, 41 of them answered with a page, and 31 pages of
academy.botshare.ai):

| Address under `docs.openamrobot.ai/assets/roadmap/media/` | Loaded by |
|---|---|
| `openamrobot-2-store-1080p.mp4` and its poster | botshare.ai: `/`, `/hackathon`, `/career/grocery-partner` |
| `store/01_aisle_follow.jpg` ("Drive") | botshare.ai: `/hackathon` |
| `store/02_pick_side.jpg` ("Reach and grasp") | botshare.ai: `/hackathon`, `/career` |
| `store/03_place_tote.jpg` ("Place") | botshare.ai: `/`, `/hackathon` |
| `store/06_dock.jpg` ("Dock") | botshare.ai: `/hackathon` |
| `openamrobot-2-tour-*.mp4`, posters, `stills/01`, `02`, `08` | botshare.ai and academy.botshare.ai; not changed here |

So the first grocery video, its poster and the pictures with the same subject take the existing addresses. After a merge and a
deployment these pages show the new files without a change on their side. The three videos and the combined video are also on
YouTube; botshare.ai and academy.botshare.ai embed or link them there.

## Files

The originals are the media of pull request 159 (https://github.com/openAMRobot/openamrobot-docs/pull/159). The videos there have
19 MB each; `check_roadmap.py` allows 15 MiB for a video of the roadmap, so web copies were encoded:
`ffmpeg -i <original> -an -c:v libx264 -preset medium -b:v <1900k, 1960k, 2200k> -profile:v high -pix_fmt yuv420p -pass 1/2 -movflags +faststart`.

| File in `docs/assets/roadmap/media/` | Original | Length | Bytes | SSIM to the original, mean / lowest frame | SHA-256 |
|---|---|---|---|---|---|
| `openamrobot-2-store-1080p.mp4` | `grocery-01-hub-replenish-and-pick.mp4` | 59.88 s, 1437 frames | 14,272,446 | 0.9891 / 0.9725 | `9b373ce7fc933c7e991f63db8e9931a900ec2fb1ec88fe6748cb2aa6974b5b68` |
| `openamrobot-2-store-case-exchange-1080p.mp4` | `grocery-02-store-case-exchange.mp4` | 58.12 s, 1395 frames | 14,312,203 | 0.9890 / 0.9737 | `5ae4a0b46b86dc225170a27d23be2e3ae6bb9068210dda39a30cf8aed19fbc79` |
| `openamrobot-2-store-morning-1080p.mp4` | `grocery-03-store-morning-readiness.mp4` | 51.58 s, 1238 frames | 14,121,462 | 0.9884 / 0.9677 | `eca40297713253ff9338afa3c3334be82743c228244ccddd1a1fceb9a5d5c5cc` |

- Posters (`<video>-poster.png`) and the 21 pictures in `media/store/` are the files of pull request 159 without change. `pictures.py`
  copies them and makes the thumbnails and `contact_sheet.jpg`; its table maps the names.
- `media_section.py` writes the section `#media` of `robot.html`; duration and size are read from the files.
- Kept, not shown on the page: `store/06_dock.jpg` (the new videos have no dock, and botshare.ai labels it "Dock") and the two vertical
  pictures `store/02_pick_side_1080x1350.jpg` and `store/04_front_low_1080x1350.jpg`. They show the model of 4 November 2026.
- Removed: four thumbnails that only the earlier section used.

## Text on the page

The section says: simulation visualization, not footage, not a capture of the robot software, not evidence of behaviour; the robot
steps are development targets and nothing was tested on hardware; no cycle time can be read from the videos; small finger contacts
remain in the first and the third video; grocery is 3.0 scope and 2.0 is built for Use Case 1; the robot is hardware rev 4.6 issue 6,
an interim state; the closing card (four steered wheels, a longer lift) shows ideas under discussion, not decided changes. These are
the points the reviewers of pull request 159 asked for.

## Playback by a person

The project lead wrote on 28 December 2026 in pull request 159 that they watched these videos and want them on the documentation site
and on Botshare. That comment is about the originals; the web copies were compared with them by SSIM, and one frame of the first video was looked at.

## Not verified

- The web copies were not watched from start to end by a person, and not played in browsers or on phones.
- The pages of botshare.ai with the new files: visible only after a merge and a deployment.
- Robot behaviour, payload, grasp force, stability and cycle times: nothing of this is shown or checked.

## AI disclosure

Tool: Claude Code (Anthropic), on the instruction of the project lead. It encoded the web copies and wrote the section, the scripts,
the change of `check_roadmap.py` and this text.
