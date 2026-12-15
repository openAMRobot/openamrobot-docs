# Compute supply: calculation per variant (DRAFT FOR THE ELECTRICAL LEAD)

All figures are calculated. None is measured. Battery: 8S, taken as 20 V (empty) to 29.2 V (full); nominal 25.6 V. The electrical lead confirms the range.

## Option B: Jetson AGX Thor Developer Kit through DDR-240B-24
Supplier data used: DDR-240B-24 input 16.8 to 33.6 V, output 24 V 10 A (240 W), efficiency 90 % (typical), peak 150 % for 3 s. Thor Developer Kit DC input (Micro-Fit) 9 to 28 V, up to 8 A.

| Case | Output power | Input power at 90 % | Input current at 29.2 V | at 25.6 V | at 20 V |
|---|---|---|---|---|---|
| Thor at its input limit, 24 V x 8 A | 192 W | 213 W | 7.3 A | 8.3 A | 10.7 A |
| Converter at rated output | 240 W | 267 W | 9.1 A | 10.4 A | 13.3 A |
| Converter peak, 3 s | 360 W | 400 W | 13.7 A | 15.6 A | 20.0 A |

Reading: with a 15 A fuse the Thor at its input limit loads the fuse to 71 % at an empty battery. The rated converter output would load it to 89 %; the Thor cannot draw that through its 8 A input. The 3 s peak is above 15 A at low battery: check the fuse curve.

## Variant A: Orin on the J401 carrier
The exact Orin module and the carrier input range are to be confirmed (SKU open). A 10 A fuse allows 200 W at 20 V and 256 W at 25.6 V at the fuse; the carrier draws a fraction of that. Fill in the supplier figures:

| Item | Value | Source |
|---|---|---|
| Carrier input voltage range | to confirm | Seeed data sheet of the fitted carrier |
| Maximum input power | to confirm | Seeed data sheet |
| Input current at 20 V | calculate | |

## Both variants
The compute position carries one variant at a time. There is no case with both computers.
