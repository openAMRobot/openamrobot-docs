# Changes to the electrical BOM by rev23 (DRAFT FOR THE ELECTRICAL LEAD)

| Line | Change | Variant |
|---|---|---|
| Fuse of the Jetson position | becomes the compute fuse F-CMP: 10 A for A, 15 A for B (proposed) | both |
| New: connector J-CMP, 2 poles, 20 A or more, fixed half and two mating halves | one fixed half on C14, one mating half on C14a (A), one on C43 (B) | both |
| Jetson carrier J401 with Orin (CMP-002) | standard build | A |
| New: Jetson AGX Thor Developer Kit, NVIDIA 945-14070-0085-000 | option | B |
| New: DC-DC converter Mean Well DDR-240B-24 | option | B |
| New: DIN rail NS 35/7,5, 2 x 45 mm, Phoenix Contact 0801733 | option | B |
| New: lead C43, 2 x 2.5 mm2, J-CMP to the converter input | option | B |
| New: lead C44, converter output to the Thor Micro-Fit input | option | B |
| New: Thor data cables (Cat 6 patch, USB) per the host interface map | option | B |
| Removed: 15 A fuse "for the Thor in a free circuit of FB-A" | no free circuit exists; replaced by F-CMP | - |
| LiDAR junction J-LDR | moves from the LiDAR support to the bridge deck behind the LiDAR; same part | both |
