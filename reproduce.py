"""Audit supplement joins, then generate deterministic source and scenario summaries."""

from collections import Counter
import csv
import itertools
import json
from pathlib import Path
from accounting import MIB, coverage, first_saving, kv_bytes, latency_ms, peak_bytes, totals

ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / "evidence" / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def audit():
    register, sources, refs = map(read, ("register", "sources", "references"))
    keys = {s["key"]: s["url"] for s in sources}
    retained = {r["record"]: r["url"] for r in register if r["decision"] == "retained"}
    if keys != retained or len(keys) != len(sources):
        raise ValueError("Register and retained sources differ")
    if len(register) != len({r["record"] for r in register}):
        raise ValueError("Repeated candidate")
    if [int(r["reference"]) for r in refs] != list(range(1, 47)):
        raise ValueError("Bibliography numbering")
    if {r["key"]: r["url"] for r in refs} != keys:
        raise ValueError("Bibliography crosswalk")
    for table in ("mechanisms", "measurements"):
        if Counter(r["key"] for r in read(table)) != Counter(keys.keys()):
            raise ValueError("Unmatched rows in " + table)
    if any(r["source_key"] != "survey" and r["source_key"] not in keys for r in read("numerical_audit")):
        raise ValueError("Unmatched numerical observation")
    return {
        "screening": Counter(r["decision"] for r in register),
        "depth": Counter(r["review_depth"] for r in sources),
        "versions": Counter(r["status"].split(" (")[0].split(";")[0].split(" version")[0]
                            for r in sources),
    }


def scenarios():
    """New illustrative inputs. All resident values below are in MiB before conversion."""
    for tokens, batch, scalar, placement, budget in itertools.product(
            (1024, 2048, 4096, 5120, 8192, 16384), (1, 2, 4), (1, 2),
            ("local", "remote-index"), (2048, 3072, 4096)):
        local = placement == "local"
        kv = kv_bytes(tokens, batch=batch, scalar=scalar)
        samples = [
            dict(weights=1408*MIB, activations=act*MIB, kv=cache, retrieval=index*MIB,
                 records=64*MIB, tools=32*MIB, other=192*MIB)
            for act, cache, index in [(48, 0, 384 if local else 16), (128, kv, 16)]
        ]
        peak = peak_bytes(samples)
        latency = latency_ms({
            "retrieve": ([], 30 if local else 8, 2, 0 if local else 70),
            "policy": ([], 15, 0, 0),
            "read": (["retrieve", "policy"], 110, 3, 0),
        })
        energy, traffic = totals(foreground_mj=140 if local else 110,
                                 maintenance_mj=12, idle_mj=4, retrieval_b=0 if local else 8192,
                                 inference_b=0, sync_b=0, retry_b=0)
        yield (tokens, batch, scalar, placement, budget, kv // MIB, peak // MIB,
               latency, energy, traffic, int(peak <= budget * MIB))


def main():
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    summary = audit()
    affected = {"device", "edge", "cloud"}
    summary["acknowledged"] = [coverage(affected, {"device", "edge"}), coverage(affected, affected)]
    summary.update(kv_4096_mib=kv_bytes(4096) // MIB,
                   extra_1024_mib=(kv_bytes(5120) - kv_bytes(4096)) // MIB,
                   example_first_saving=first_saving(80, 20, 10, quality_ok=True))
    with (out / "scenarios.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow("tokens batch scalar_bytes placement budget_mib kv_mib peak_mib "
                        "latency_ms device_mj traffic_bytes fits_memory".split())
        writer.writerows(scenarios())
    report = json.dumps(summary, sort_keys=True, indent=2)
    (out / "summary.json").write_text(report + "\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
