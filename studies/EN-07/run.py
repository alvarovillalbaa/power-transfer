"""Matched end-use electrical service across mission-specific routes."""

import argparse
import hashlib
import json
from pathlib import Path

from fractions import Fraction as Q
from itertools import product
from math import prod


def compare(card, route, degraded, factor, storage_eta, capacity):
    fractions, availability, parasitic = card["routes"][route]
    steps = list(map(Q, fractions))
    require(len(steps) == len(card["stages"]) and all(0 < x <= 1 for x in steps), "route cards")
    path = 2 if "receiver" in card["stages"] else 1
    if route != "onboard_pv":
        steps[path] = min(1, steps[path] * factor)
    duration = availability[degraded]
    deficit = 24 - duration
    downstream = duration + deficit / storage_eta
    need = downstream / prod(steps) + duration * Q(parasitic)
    # Forward ledger at the power cap. Source parasitics and spills cannot
    # serve the load or count as a transmission improvement.
    supplied = min(need, duration * card["source_cap_kW"])
    losses = {"auxiliary": duration * Q(parasitic)}
    energy = supplied - losses["auxiliary"]
    for stage, efficiency in zip(card["stages"], steps):
        losses[stage] = energy * (1 - efficiency)
        energy *= efficiency
    direct = min(duration, energy)
    stored = min(capacity, deficit, (energy - direct) * storage_eta)
    losses["buffer"] = stored * (1 / storage_eta - 1)
    spill = energy - direct - stored / storage_eta
    unserved = 24 - direct - stored
    require(spill >= 0 and unserved >= 0 and supplied == sum(losses.values()) + spill + 24 - unserved,
            "energy conservation")
    require((unserved == 0) == (need <= duration * card["source_cap_kW"] and deficit <= capacity),
            "analytical feasibility")
    # Independent estimate of the path fraction that would just meet service.
    others = prod(x for i, x in enumerate(steps) if i != path)
    threshold = downstream / ((card["source_cap_kW"] - Q(parasitic)) * duration * others)
    if deficit <= capacity:
        require((steps[path] >= threshold) == (unserved == 0), "capture threshold")
    return {"route": route, "stress": degraded, "path_factor": float(factor),
            "buffer_roundtrip": float(storage_eta), "active_hours": duration,
            "raw_chain_efficiency": float(prod(steps)),
            "required_path_fraction": None if route == "onboard_pv" or deficit > capacity else round(float(threshold), 6),
            "minimum_input_kWh_ignoring_caps": round(float(need), 6),
            "input_kWh": round(float(supplied), 6), "unserved_kWh": round(float(unserved), 6),
            "spill_kWh": round(float(spill), 6), "matched": unserved == 0,
            "losses_kWh": {k: round(float(v), 6) for k, v in losses.items()}}


def experiment(p):
    rows = {}
    for mission, card in p["missions"].items():
        cases = []
        for name in card["routes"]:
            factors = [1] if name == "onboard_pv" else [Q(".7"), 1, Q("1.2")]
            for flag, factor, eta in product((False, True), factors, p["storage_efficiency"]):
                cases.append(compare(card, name, flag, factor, Q(eta), p["receiver_storage_usable_kWh"]))
        rows[mission] = cases
    require(sum(map(len, rows.values())) == 186, "complete registered census")
    return {"missions": rows, "matched": {m: sum(r["matched"] for r in cases) for m, cases in rows.items()}}


HERE = Path(__file__).resolve().parent


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def digest(name):
    return hashlib.sha256((HERE / name).read_bytes()).hexdigest()


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def create(name, data):
    with (HERE / name).open("xb") as stream:
        stream.write(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    for action in ("seal", "capture", "verify"):
        mode.add_argument("--" + action, action="store_true")
    args = parser.parse_args()
    protocol = json.loads((HERE / "protocol.json").read_bytes())
    files = ("protocol.json", "run.py", *protocol.get("files", []))
    hashes = {f: digest(f) for f in files}
    if args.seal:
        create("freeze.json", encode(hashes))
        return
    require(encode(hashes) == (HERE / "freeze.json").read_bytes(), "changed study inputs")
    mark = {"study": protocol["study"], "freeze_sha256": digest("freeze.json")}
    if args.capture:
        create("first-attempt.json", encode(mark))
    require((HERE / "first-attempt.json").read_bytes() == encode(mark), "wrong attempt")
    result = encode(mark | experiment(protocol))
    if args.capture:
        create("result.json", result)
    require(result == (HERE / "result.json").read_bytes(), "replay mismatch")
    print(mark["study"], "PASS", digest("result.json"))


if __name__ == "__main__":
    main()
