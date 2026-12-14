# EN-07 · Where alternative power delivery can compete

The comparison fixes a 1 kW electrical demand for 24 hours. **Service feasibility depends as much on availability and storage as on conversion efficiency.** In the orbital sensitivity with nominal path factors and an 85% buffer round trip, all three routes meet demand under normal conditions. In the interrupted scenario only the microwave card completes the service. This result is driven by assumed availability and capacity.

| Route | Nominal input for 24 kWh delivered, kWh | Interrupted shortfall, kWh |
| --- | ---: | ---: |
| Onboard solar | 100.45 | 2.00 |
| Ground solar and laser | 639.46 | 11.11 |
| Ground solar and microwave | 532.88 | 0.00 |

Orbital input is incident solar energy for every route. The model assumes a 60 kW input ceiling and 12 kWh of usable buffer energy. Onboard PV has 14 available hours normally, falling to 10 during interruption. With only 10 hours available, the 14-hour gap exceeds buffer capacity. Laser availability falls from 18 to 6 hours, microwave availability from 18 to 12. The microwave card requires at least 30.86% path capture in the latter case, against an assumed 40%. Real observations of visibility, capture, available area and conversion would be needed before ranking technologies. [NASA's comparative overview](https://ntrs.nasa.gov/citations/20250009800) motivates separate transmission, capture and conversion terms.

## Terrestrial missions

Terrestrial input starts at an electrical bus. Values below use nominal paths with 24 available hours. Corridor and short-gap routes have different transfer envelopes and input caps.

- **Corridor.** HVDC required 25.76 kWh, superconducting 26.46 including auxiliary draw, and AC 26.62. The hydrogen and ammonia carriers fell short by 0.94 and 6.40 kWh under the 3 kW ceiling after conversion back to electricity. This boundary excludes delivery for direct fuel use. See the [DOE transmission technology review](https://www.energy.gov/sites/prod/files/2021/03/f83/Advanced%20Transmission%20Technologies%20Report%20-%20final%20as%20of%2012.3%20-%20FOR%20PUBLIC_0.pdf).
- **Short gap.** Conductive transfer required 24.86 kWh, resonant transfer 26.85, and the simpler inductive card 28.34. The study treats those wireless cases as alternative assumed couplings. [ORNL's demonstration](https://www.ornl.gov/news/ornl-demonstrates-120-kilowatt-wireless-charging-vehicles) illustrates the physical category. Its operating conditions and efficiency are not imported here.

## Accounting and checks

Across the deterministic grid, 27 of 42 orbital, 57 of 90 corridor and 46 of 54 short-gap cases delivered all 24 kWh. These counts describe the selected design grid, without probability weights. The simulation includes serial conversion losses, a finite power ceiling, an end-of-day outage, spill, cooling auxiliaries on the superconducting card, and finite storage. All numerical cards are explicit hypothetical assumptions. No physical link measurements are claimed.

A backward energy requirement is checked against an exact rational forward ledger for each case. The ledger reports delivered shortfall even where demand would exceed supply. It also calculates the minimum path fraction for service where buffer capacity permits. Any value above one rules out service at that source ceiling. No route design, hardware specification, beam operation or deployment claim follows from this comparison.

## Reproduction

Run `python3.12 -B run.py --verify` in this directory. It checks [frozen inputs](freeze.json), recomputes the [registered study](protocol.json) offline, runs the checks and requires byte-identical [results](result.json). The local freeze records identity without independent preregistration. A changed model or cohort needs a successor version.
