# Fuse schedule, FB-A blade positions (DRAFT FOR THE ELECTRICAL LEAD)

Source of the positions: electrical documents as recorded in the rev22 audit (six blade positions, all assigned). Change in rev23: the position of the Jetson supply becomes the compute position for both variants. No position is added.

| Position | Circuit | Rating | Status | Cable |
|---|---|---|---|---|
| F-CMP (was F-J401) | compute feed to connector J-CMP | variant A: 10 A; option B: 15 A | both values PROPOSED, electrical lead to confirm | C14, 2 x 2.5 mm2 |
| F-LIFT | lift motor bridge in box B | 15 A | as before | C16 |
| F-5V | 5 V converter RSD-60G-5 | 5 A | as before | C34 |
| F-PANEL | screen supply | 3 A | as before | C31 |
| F-HUB | USB hub | 3 A | as before | C32 |
| F-FAN | fan | 2 A | as before | C33 |

Label at the compute position: "F-CMP: variant A 10 A, option B 15 A".

To confirm by the electrical lead:
1. Time-current curve and holder rating of the blade fuse for 15 A continuous duty at the bay temperature.
2. Conductor: 2 x 2.5 mm2 over 0.7 m (cut length) for 15 A. Voltage drop at 15 A: about 0.15 V (2 x 0.7 m x 0.0074 ohm/m x 15 A).
3. Inrush of the DDR-240B-24 against the 15 A fuse.
4. Connector J-CMP: type, 20 A or more, keyed so that variant A and option B leads cannot be mixed up with other plugs.

Fuse ratings are limits of single circuits. They are not added up to a current.
