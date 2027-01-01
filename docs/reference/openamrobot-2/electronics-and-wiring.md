---
title: Electronics and wiring, rev 4.6 issue 7 (PRELIMINARY)
tags: [builder, integrator]
status: experimental
description: Where every electronic part of OpenAMRobot 2.0 sits in hardware rev 4.6 issue 7, configuration A1, how the parts are connected, and what is still open. Working documents, PRELIMINARY, not for building or wiring.
---

# Electronics and wiring, rev 4.6 issue 7 (PRELIMINARY)

This page is for builders and integrators who want to see where every electronic part of OpenAMRobot 2.0 sits and how it is connected.

!!! note "Record of issue 7: hardware rev 4.6 issue 8 is newer"
    Hardware rev 4.6 issue 8 of 30 December 2026 replaces issue 7. This page and the folder `Electronics_and_wiring` of the package stay the record of issue 7 and were not updated. Where they differ from the issue 8 papers in `12_Electrical_drafts` and from the BOM exports, those papers hold. Known differences: the USB hub is the EXSYS EX-1274HMV on the rear box UPR-J01-R rev B; the screw shield of lift box B is the DFRobot DFR0060; breaker -Q20 is the 5SY4110-7 (10 A) with cable C16 of 2 x 0.75 mm2; new cables C99 (fuse F0 to breaker -Q17, 25 mm2) and C114 (PRELIMINARY); the chassis fan and cable C33 are removed. The six warnings of issue 8 for anyone who works with a robot are in the [release statement](https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/RELEASE.md).

!!! warning "PRELIMINARY: not for building or wiring"
    These are working documents of 28 December 2026 for the final rev 4.6 round. Nothing was cut, printed, built, wired, powered or measured by the design team. The safety chain is shown as the sources list it; the electrical lead decides it. Do not cut a cable, order a part or connect a device from this page. Role names in these documents are roles of the AI-assisted design team (Claude); no person has reviewed this issue yet.

!!! danger "Battery packs, charge inlet and these cables stay live"
    Both battery packs are live at all times. Treat as live, also with key switch -QS1 open, breaker -Q17 off and fuse F0 out: the charge inlet, breaker -Q17, the cables C00, C01, C02, C04a, C04b, C11, C13 and C99, and the balance harness in U29 (its cell side stays live after any disconnect of the main path). Work on screws, terminals, plugs and covers is done only in the dead state that the electrical lead has named in writing (OP-98). This entry is open: the package writes no isolation method yet (source: commissioning document OAMR2-DOC-030, step 6.8). The battery stays disconnected until the bench checks are signed by two people; its first connection is HOLD POINT 6-B of the same document.

The page shows configuration A1, the standard build: a Jetson Orin on the J401 carrier (Seeed reComputer Robotics J4011 in the model; module and carrier SKU to be confirmed). A1 and B1 are the two computers of Option A. B1 is not Option B, the lab robot. The release status of every made part and the payload limits are on the [Hardware roadmap page](/assets/roadmap/hardware.html#rev46).

## Downloads

| File | What it is |
|---|---|
| [Electronics layout book (PDF)](https://github.com/openAMRobot/openamr-platform-hw/releases/download/hw-rev4.6-issue7/Electronics_layout_book_rev4.6_issue7_A1.pdf) | 136 pages A3: every electronic part by zone, views with cables, wiring diagrams terminal by terminal, device cards, solderless assembly, the safety chain as listed |
| [Harness design proposal (PDF)](https://github.com/openAMRobot/openamr-platform-hw/releases/download/hw-rev4.6-issue7/Harness_design_proposal_rev4.6_issue7_A1.pdf) | 69 pages A3: cable groups, cable and connector types, cable drawings, energy chain, fixing plan, power single line, open decisions with the role that decides |
| [Device table (CSV)](https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/tables/Electronics_devices_rev4.6_issue7_A1.csv) | 85 parts with zone, function, mounting, supply, bus and state |
| [Connector table (CSV)](https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/tables/Electronics_connectors_rev4.6_issue7_A1.csv) | 212 rows: the cable ends with connector, pin, cable, termination and far end |
| [Note on the CAN board change](https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/CAN_board_change_2026-12-27.md) | KAmod CAN TJA1051 in all four CAN places: facts of the maker, state, open points |
| [Views](https://github.com/openAMRobot/openamr-platform-hw/tree/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/views) and [wiring diagrams](https://github.com/openAMRobot/openamr-platform-hw/tree/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/wiring) | All pictures in full size |

## Where the parts are: eight zones

Each picture shows the electronics of one zone without the chassis. The wiring diagram of the zone shows every cable from terminal to terminal.

### Zone 1: front bay, layer 1

<figure markdown="span">
![Front bay, layer 1 of OpenAMRobot 2.0 without the chassis: breakers -Q11 to -Q20 with their pin busbars, the 3.3 V converter of the ultrasonic sensors, and the computer with its feed connector J-CMP](../../assets/hardware/rev46-issue7/zone-1-front-bay-layer-1.jpg){ width="960" height="640" loading=lazy }
<figcaption>Front bay, layer 1: breakers -Q11 to -Q20 with their pin busbars, the 3.3 V converter of the ultrasonic sensors, and the computer with its feed connector J-CMP. CAD model and wire list, rev 4.6 issue 7, PRELIMINARY. <a href="https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/views/CL_Z1_0.jpg">Full size</a></figcaption>
</figure>

[Wiring diagram of zone 1](https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/wiring/W_Z1.png)

### Zone 2: front bay, layer 2

<figure markdown="span">
![Front bay, layer 2 of OpenAMRobot 2.0 without the chassis: base controller NUCLEO-H723ZG, IMU, three CAN boards KAmod CAN TJA1051 on their carriers, 5 V supply RSD-60G-5, and the cartridge connectors](../../assets/hardware/rev46-issue7/zone-2-front-bay-layer-2.jpg){ width="960" height="640" loading=lazy }
<figcaption>Front bay, layer 2: base controller NUCLEO-H723ZG, IMU, three CAN boards KAmod CAN TJA1051 on their carriers, 5 V supply RSD-60G-5, and the cartridge connectors. CAD model and wire list, rev 4.6 issue 7, PRELIMINARY. <a href="https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/views/CL_Z2_0.jpg">Full size</a></figcaption>
</figure>

[Wiring diagram of zone 2](https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/wiring/W_Z2.png)

### Zone 3: front panel and front sensors

<figure markdown="span">
![Front panel and front sensors of OpenAMRobot 2.0 without the chassis: LiDAR RPLIDAR S3, base camera Gemini 336L, front emergency stop, RESET button, two ultrasonic sensors MB1240, time-of-flight sensor TF-Luna and LED modules](../../assets/hardware/rev46-issue7/zone-3-front-panel.jpg){ width="960" height="640" loading=lazy }
<figcaption>Front panel and front sensors: LiDAR RPLIDAR S3, base camera Gemini 336L, front emergency stop, RESET button, two ultrasonic sensors MB1240, time-of-flight sensor TF-Luna and LED modules. CAD model and wire list, rev 4.6 issue 7, PRELIMINARY. <a href="https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/views/CL_Z3_0.jpg">Full size</a></figcaption>
</figure>

[Wiring diagram of zone 3](https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/wiring/W_Z3.png)

### Zone 4: centre

<figure markdown="span">
![Centre of OpenAMRobot 2.0 without the chassis: motor driver ZLAC8015D, supply SD-50B-24 for the brakes and the safety relay, feed block, and the two hub motors with brake](../../assets/hardware/rev46-issue7/zone-4-centre.jpg){ width="960" height="640" loading=lazy }
<figcaption>Centre: motor driver ZLAC8015D, supply SD-50B-24 for the brakes and the safety relay, feed block, and the two hub motors with brake. CAD model and wire list, rev 4.6 issue 7, PRELIMINARY. <a href="https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/views/CL_Z4_0.jpg">Full size</a></figcaption>
</figure>

[Wiring diagram of zone 4](https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/wiring/W_Z4.png)

### Zone 5: rear tower

<figure markdown="span">
![Rear tower of OpenAMRobot 2.0 without the chassis: battery in two trays, battery management system, main fuse, contactors K1 and K2, safety relay PNOZ s3, terminal blocks TB1 to TB6 and the braking resistor](../../assets/hardware/rev46-issue7/zone-5-rear-tower.jpg){ width="960" height="640" loading=lazy }
<figcaption>Rear tower: battery in two trays, battery management system, main fuse, contactors K1 and K2, safety relay PNOZ s3, terminal blocks TB1 to TB6 and the braking resistor. CAD model and wire list, rev 4.6 issue 7, PRELIMINARY. <a href="https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/views/CL_Z5_0.jpg">Full size</a></figcaption>
</figure>

[Wiring diagram of zone 5](https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/wiring/W_Z5.png)

### Zone 6: rear panel

<figure markdown="span">
![Rear panel of OpenAMRobot 2.0 without the chassis: charge inlet SB50, battery switch -QS1, stop connectors J-STOP-F and J-STOP-R, two ultrasonic sensors MB1240, time-of-flight sensor TF-Luna and LED modules](../../assets/hardware/rev46-issue7/zone-6-rear-panel.jpg){ width="960" height="640" loading=lazy }
<figcaption>Rear panel: charge inlet SB50, battery switch -QS1, stop connectors J-STOP-F and J-STOP-R, two ultrasonic sensors MB1240, time-of-flight sensor TF-Luna and LED modules. CAD model and wire list, rev 4.6 issue 7, PRELIMINARY. <a href="https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/views/CL_Z6_0.jpg">Full size</a></figcaption>
</figure>

[Wiring diagram of zone 6](https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/wiring/W_Z6.png)

### Zone 7: lift boxes A and B

<figure markdown="span">
![Lift boxes A and B of OpenAMRobot 2.0 without the chassis: in box A the CAN board of the lift end and the screen switch module; in box B the lift controller NUCLEO-G491RE with its terminal shield and lift driver shield](../../assets/hardware/rev46-issue7/zone-7-lift-boxes.jpg){ width="960" height="640" loading=lazy }
<figcaption>Lift boxes A and B: in box A the CAN board of the lift end and the screen switch module; in box B the lift controller NUCLEO-G491RE with its terminal shield and lift driver shield. CAD model and wire list, rev 4.6 issue 7, PRELIMINARY. <a href="https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/views/CL_Z7_0.jpg">Full size</a></figcaption>
</figure>

[Wiring diagram of zone 7](https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/wiring/W_Z7.png) and [terminal diagram of lift box B](https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/wiring/LBB.png)

### Zone 8: lift-top enclosure

<figure markdown="span">
![Lift-top enclosure of OpenAMRobot 2.0 without the chassis: USB hub ST7300USBME, screen supply GAD6X4, upper emergency stop, and the power connectors of the left and right arm](../../assets/hardware/rev46-issue7/zone-8-lift-top.jpg){ width="960" height="640" loading=lazy }
<figcaption>Lift-top enclosure: USB hub ST7300USBME, screen supply GAD6X4, upper emergency stop, and the power connectors of the left and right arm. CAD model and wire list, rev 4.6 issue 7, PRELIMINARY. <a href="https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/views/CL_Z8_0.jpg">Full size</a></figcaption>
</figure>

[Wiring diagram of zone 8](https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/wiring/W_Z8.png)

## CAN topology

All field buses are CAN. RS485 is not used. Each of the three buses in the table connects two devices; a bus needs 120 Ohm at exactly two ends. Four boards KAmod CAN TJA1051 carry the bus connections; each board has a 120 Ohm resistor and a switch TERM ON/OFF.

| Bus | From | To | Bit rate | Cables | Where it ends |
|---|---|---|---|---|---|
| CAN1 | base controller, CAN board at the rear of the control cartridge | motor driver ZLAC8015D | 500 kbit/s | C22, shielded | at the CAN board and at the motor driver (termination of the driver: to confirm on the delivered unit) |
| CAN2 | base controller, raised CAN board beside the 5 V converter | battery management system, CAN port | 250 kbit/s | C105 and C71 | at the CAN board and inside the battery management system (120 Ohm by its schematic) |
| CAN3 | base controller, CAN board at the front of the control cartridge | lift controller, CAN board in lift box A | 500 kbit/s | C24 | at the two CAN boards |

Which boards terminate their bus is to be confirmed by the electrical lead. The check for each bus looks for about 60 Ohm between CAN H and CAN L, with both ends on. It is done only in the dead state that the electrical lead has named in writing (OP-98). See the [CAN diagram](https://github.com/openAMRobot/openamr-platform-hw/blob/main/mechanical/cad/OpenAMRobot_2.0_rev4.6/12_Electrical_drafts/Electronics_and_wiring/wiring/CAN.png).

Other data links: the host link between the Jetson and the base controller NUCLEO-H723ZG is Ethernet, cable C106. The base camera, the LiDAR adapter and the USB hub in the lift-top enclosure connect to the Jetson by USB. The arms are connected to the Jetson by CAN, cables C45 and C46; a second path through the USB hub stands in the wire list, and the electrical lead decides between the two. Far end termination in the arms: open.

## Charging

Charging is manual only: a person plugs the charger into the SB50 inlet in the rear panel. There is no wireless charging now or later.

!!! danger "The charge inlet can be live"
    The charge inlet and breaker -Q17 can be live with key switch -QS1 off. The cables that stay live are listed at the top of this page. The wording of the warning label is to be confirmed by the electrical lead.

## Solderless assembly in numbers

Whoever assembles or services the robot does not solder. A part without a solderless option is bought with its connector fitted, or the supplier or a contract shop solders it. The numbers are those of the electronics layout book, edition rev 4.6 issue 7, configuration A1:

| Solder joints per robot | Number |
|---|---|
| In the soldered build of rev 4.5 | 162 |
| Of these, with a decided solderless route in rev 4.6 | 158 |
| Of these, still open (needed only if the delivered motor driver has no CAN termination) | 4 |
| Made by the supplier or a contract shop, not in the first line | 30 |

The last line holds the loose pin headers of the four CAN boards (7 joints per board) and the two lugs of the braking resistor. The routes are decided on paper; none has been tried on a robot.

## Open points that block wiring

| Open point | Who decides |
|---|---|
| Terminal schedule: which wire lands on which terminal | electrical lead |
| Contactor -K2 has two auxiliary blocks CA4-10, and the wire list names both the same way: which block takes the cables C69, C78, C92 and C94. Do not wire them from the picture of zone 5 | electrical lead |
| Size of the wires that the wire list does not print | electrical lead |
| Cable types where the proposal differs from the electrical BOM | electrical lead |
| Feed block, breaker layout and the end of the 25 mm² battery feed at the distribution rail | electrical lead |
| CAN boards: source of the 3.3 V supply, level of the silent input SLNT, the boards that terminate, the far end termination in the arms, the mating bus plug, who fits the loose pin headers | electrical lead |
| CAN boards: thickness, height of the components, position of the holes, switch position that means ON. The carrier CBC-01 rev A (printed part, PRELIMINARY) is not printed before the delivered board is measured; the design team then confirms the files or issues a new revision (OP-502) | design team, after the delivered board is measured |
| Which cables and terminals are dead in which state of the robot, and how that is checked, also for the charge inlet and breaker -Q17 (OP-98) | electrical lead |
| Grounding: battery negative, 0 V star point, CAN ground of the battery management system | electrical lead |
| USB cable C40 to the hub: no single cable was found that is certified, made for an energy chain and long enough | electrical lead |
| Whether manual charging needs a charge inhibit; the wire list of the package holds no such row | electrical lead |
| Cut lengths: PRELIMINARY for every cable; the first cable set is measured on the first robot | electrical lead |

## Next

The final rev 4.6 round follows after the input of the electrical lead (cables, feed block, breaker layout and terminal schedule). Until then use this page to understand the robot, not to build it. The parts lists, the state of every made part and the payload limits are on the [Hardware roadmap page](/assets/roadmap/hardware.html#rev46).
