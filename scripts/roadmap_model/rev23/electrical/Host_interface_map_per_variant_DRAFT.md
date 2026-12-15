# Host interface map per variant (DRAFT FOR THE ELECTRICAL LEAD AND THE SOFTWARE LEAD)

Variant A endpoints are those of rev22. Option B endpoints are a proposal: the Thor Developer Kit has two USB-A, two USB-C, one RJ45 (5 GbE) and one QSFP28 port; four USB devices need all four USB ports or the hub.

| Cable | Device | Variant A: port on the J401 carrier | Option B: port on the Thor (proposal) | Open |
|---|---|---|---|---|
| C25 | NUCLEO-H723ZG base controller, Ethernet | RJ45 | RJ45 | link speed negotiation with the NUCLEO (100 Mbit) |
| C26 | Base camera | USB (front) | USB-A 1 | the base camera has no seat in the model; keep or delete |
| C27 | Head camera ZED Mini | USB (rear) | USB-C 1 | path through the chain is open |
| C40 | USB hub in lift box B | USB (rear) | USB-A 2 | |
| C42 | LiDAR USB-UART adapter | USB (front) | USB-C 2 with adapter cable, or a port of the hub | decide |
| C41 | LiDAR to its adapter | adapter on cartridge ELP-L | same | |
| C14 + C14a | Supply | F-CMP 10 A, J-CMP, J-PWR-L | not fitted | |
| C14 + C43 + C44 | Supply | not fitted | F-CMP 15 A, J-CMP, DDR-240B-24, Micro-Fit | Micro-Fit pinout and mating part number |

Arm CAN adapters and the lift controller stay on the buses of rev22 in both variants.
