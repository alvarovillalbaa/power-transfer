# Power transfer

The comparison fixes a 1 kW electrical demand for 24 hours. **Service feasibility depends as much on availability and storage as on conversion efficiency.** In the orbital sensitivity with nominal path factors and an 85% buffer round trip, all three routes meet demand under normal conditions. In the interrupted scenario only the microwave card completes the service. This result is driven by assumed availability and capacity.

- [EN-07 · Where alternative power delivery can compete](studies/EN-07/README.md)

## Reproduce

Run the following offline checks from this repository using CPython 3.12. Each check preserves the original observations.

```sh
python3.12 -B studies/EN-07/run.py --verify
```

The linked reports specify the evidence boundary, input sources and transfer limits.
