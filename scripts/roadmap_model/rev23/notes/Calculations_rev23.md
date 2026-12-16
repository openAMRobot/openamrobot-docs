# OpenAMRobot 2.0 rev23: hand calculations and measured model values

Every value here is calculated or read from the CAD model. Nothing is tested. Steel: E = 210 000 N/mm2.

## 1. Bridge ELB-01 rev L and the space under it (read from the model)
| Quantity | Value |
|---|---|
| Clear height under the deck | 135.0 mm (rev22: 130.8) |
| Deck top above the base | 136.2 mm (floor of the base at 54.0, deck top at 190.2) |
| Flat pattern | 827.8 x 340.9 mm, no overlap; flat area x thickness against folded volume 0.998 |
| Mass | 1.41 kg |
| Front legs | 2, each 40 mm wide, at Z = +/-144, foot 18 mm with rivet nut M5 |
| Cartridge content to the cover and its flanges | no contact when the content is moved up by a further 30 mm |

Option B:
| Quantity | Value |
|---|---|
| Thor, top face to the deck | 75.1 mm |
| Thor to the converter, side to side | 44.0 mm (owner target 50, minimum 40). The Thor sits 20 mm left of the centre line: a rivet nut of the right castor stands 10 mm above the base where the converter would otherwise be. |
| Converter DDR-240B-24, top face to the deck | 6.8 mm. Below: it stands on the 3 mm panel floor. |
| Free space in front of the Thor I/O face | 40 mm free of parts over the full width (the rivet nut of the left leg foot stands 2 mm inside the far left corner of the zone, up to 67 mm above the floor); the front shaft continues to 89 mm from the I/O face |
| Insertion of the Thor with the bridge fitted | not possible: the opening between the deck edge and the front panel is narrower than the Thor. The Thor is fitted before the bridge. |

Open: the converter has screw terminals. If its wires enter from above and below, 6.8 mm above and 3 mm below are not enough. Check on the unit before the build. Mean Well states no mounting clearances for this converter.

## 2. LiDAR position (read from the model)
| Quantity | Height above the floor |
|---|---|
| Upper edge of the front panel | 215.0 mm |
| Upper edge of the side panels | 214.2 mm |
| Lower edge of the cover | 232.1 mm |
| Slot centre at the front | 223.6 mm |
| Tongue of the bridge, top (same plane as the deck) | 190.2 mm |
| LiDAR base (on the 2 mm plate LDR-04) | 192.1 mm (rev22: 191.4) |
| LiDAR top | 233.5 mm |

The LiDAR sits 0.7 mm higher than in rev22, at the same X and Z. Spacer LDR-02 and the shims LDR-03 are removed. The height of the scan plane inside the RPLIDAR S3 was not found in the supplier text that could be read; take it from the Slamtec drawing and compare with 223.6 mm. The LiDAR can only be raised, by printed shims of 2 mm under LDR-04.

## 3. LiDAR tongue, stiffness (hand calculation)
Tongue: plain flat trapezoid in the plane of the deck, 1.2 mm thick, 148 mm wide at the straight front edge of the deck, 84 mm wide at the tip, 61 mm long, tip corners R6. No side flanges, no slots, no bend between the deck and the LiDAR. The front flange of the deck ends 3 mm beside the tongue on each side.
Second moment of area about the horizontal axis, taken at the narrow end (conservative): 84 x 1.2^3 / 12 = 12.1 mm4. At the root it is 21.3 mm4.
Load: LiDAR 0.115 kg plus plate LDR-04 about 0.09 kg, F = 2 N. Taken at 55 mm from the front edge, which is conservative: the centre of the LiDAR is 17 mm in front of the edge and the two rear screws of LDR-04 sit on the deck behind the edge.
- Bending of the tongue, with the narrow section over the whole length: F L^3 / (3 E I) = 2 x 55^3 / (3 x 210 000 x 12.1) = 0.044 mm. The real tongue bends less.
- First natural frequency with the same conservative assumptions: about 75 Hz or higher (stiffness 46 N/mm, 0.205 kg). The plate LDR-04, screwed at four corners, adds stiffness that is not counted. Not measured. If the scan of the first robot shows vibration, a 10 mm flange can be added to the tip of the tongue without other changes.
- Level of the LiDAR: set by the flatness of the deck, not by bend angles. Rev23 as first drawn (stepped shelf, two bends in series, +/-1 degree each) could tilt the LiDAR by up to 2 degrees; this is the reason for the flat tongue.
The deck itself is taken as rigid here. Check by tapping at the first build.

## 4. Deck with the two front legs (hand calculation)
Front edge of the deck with its 15 mm flange and 20 mm of deck: I about 820 mm4. Load taken as 10 N evenly along the front edge (half of 2 kg of cartridges).
- Without legs, span 526 mm: 5 w L^4 / (384 E I) = 0.11 mm.
- With legs at Z = +/-144, span 288 mm: 0.01 mm.
The static deflection is small in both cases. The legs take handling loads on the front edge and the LiDAR tongue and raise the natural frequency of the deck.

## 5. Lift base joint (hand calculation)
4 x ISO 4762 M8 x 25, class 8.8, into wire thread inserts in the aluminium plate MEC-022, Nord-Lock NL8 under the heads. Hole pattern 120 x 100 mm.
- Preload at 18 Nm with K = 0.2: F = T / (K d) = 18 / (0.2 x 0.008) = 11 kN per screw.
- Moment that opens the joint about the short axis: 2 x 11 kN x 0.12 m = 2.7 kNm.
- Example load: an upper module of 30 kg with its centre of mass 0.6 m above the joint under 1 g sideways gives 0.18 kNm. Mass and height are assumptions, not model values.
- Not calculated: thread strength of the 1 d insert in aluminium. The torque stays a proposed value until the joint test.

## 6. Not done in rev23
Wheel bracket WHB-01, arm post joint, arch top, tip-over with arms extended and payload, FEA, thermal analysis of the option B bay. They stay open with the physical tests of the QA list.
