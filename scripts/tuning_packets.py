"""Generate networks and export their scoring packets (tuning study; D51; 03-tuning-study.md §2-§5).

    python scripts/tuning_packets.py trial            # the five trial networks of LT and VT (plan.json)
    python scripts/tuning_packets.py study            # the 80 study networks: batch B2b only

`trial` writes, under data/tuning/trial/:
    networks.jsonl          one record per network (machines, edges, paths, profiles)
    db/<k>.db               each network in the testbed's database format (not committed)
    packets/<k>.json        one packet per network: one card per machine, the exact prompt context
    SHA256SUMS              the SHA-256 of networks.jsonl and every packet

It computes no measure on any network (plan §9). It refuses to overwrite an
existing output folder: the trial packets are generated once, and the scorer's
answers are tied to their context hashes.
`study` refuses unless --batch B2b is given, because D51 item 14 generates the
study networks in B2b, after G1. It writes the networks to data/tuning/networks/
(networks.jsonl, SHA256SUMS, db/ not committed) and the packets to
data/tuning/review/packets/ (one per network, and their SHA256SUMS), as plan §4
lays out (B2b; the trial keeps B2a's layout).
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.tuning import PLAN  # noqa: E402
from src.tuning.export import canonical, network_hash, packet, record, sha256_file, to_sqlite  # noqa: E402
from src.tuning.generator import generate  # noqa: E402


def export(ks, out: Path, packets_out: Path | None = None) -> dict:
    """Networks, databases and packets to `out`; with `packets_out`, the
    packets go there instead, with their own SHA256SUMS (the study's layout)."""
    for o in (out, packets_out):
        if o is not None and o.exists():
            raise SystemExit(f"REFUSED: {o} exists. Outputs are generated once; "
                             "move it aside yourself if you mean to regenerate.")
    tmp = out.with_name(out.name + ".partial")
    if tmp.exists():
        shutil.rmtree(tmp)
    (tmp / "db").mkdir(parents=True)
    (tmp / "packets").mkdir()
    summary = []
    with open(tmp / "networks.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for k in ks:
            net = generate(k)
            f.write(canonical(record(net)).decode("utf-8") + "\n")
            db = to_sqlite(net, tmp / "db" / f"{k}.db")
            pk = packet(net, db)
            (tmp / "packets" / f"{k}.json").write_text(
                json.dumps(pk, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
            n_machines = sum(1 for m in net["machines"] if m["type"] != "Attacker")
            summary.append({"k": k, "machines": n_machines, "edges": len(net["edges"]),
                            "paths": len(net["paths"]), "shortfall": net["shortfall"],
                            "cards": pk["n_cards"], "network_sha256": network_hash(net)})
    if packets_out is None:
        files = ["networks.jsonl"] + [f"packets/{k}.json" for k in ks]
        sums = "".join(f"{sha256_file(tmp / p)}  {p}\n" for p in files)
        (tmp / "SHA256SUMS").write_text(sums, encoding="utf-8", newline="\n")
        tmp.rename(out)
        return {"networks": summary, "sha256sums": sums}
    psums = "".join(f"{sha256_file(tmp / 'packets' / f'{k}.json')}  {k}.json\n" for k in ks)
    (tmp / "packets" / "SHA256SUMS").write_text(psums, encoding="utf-8", newline="\n")
    sums = f"{sha256_file(tmp / 'networks.jsonl')}  networks.jsonl\n"
    (tmp / "SHA256SUMS").write_text(sums, encoding="utf-8", newline="\n")
    packets_out.parent.mkdir(parents=True, exist_ok=True)
    (tmp / "packets").rename(packets_out)
    tmp.rename(out)
    return {"networks": summary, "sha256sums": sums + psums}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("which", choices=["trial", "study"])
    ap.add_argument("--batch", help="the batch running this; `study` needs B2b")
    args = ap.parse_args()
    if args.which == "trial":
        lo, hi = PLAN["networks"]["trial_networks_lt_vt"]
        out = ROOT / "data" / "tuning" / "trial"
    else:
        if args.batch != "B2b":
            raise SystemExit("REFUSED: the study networks are generated in batch B2b (D51 item 14). "
                             "Pass --batch B2b only in that batch.")
        lo, hi = 1, PLAN["networks"]["total"]
        out = ROOT / "data" / "tuning" / "networks"
    packets_out = ROOT / "data" / "tuning" / "review" / "packets" if args.which == "study" else None
    res = export(range(lo, hi + 1), out, packets_out)
    for s in res["networks"]:
        print(f"network {s['k']}: {s['machines']} machines, {s['edges']} edges, {s['paths']} paths"
              f"{' (short by ' + str(s['shortfall']) + ')' if s['shortfall'] else ''}, {s['cards']} cards")
    where = f" and {packets_out.relative_to(ROOT)}/" if packets_out else ""
    print(f"Wrote {out.relative_to(ROOT)}/{where} (networks.jsonl, packets, SHA256SUMS).")


if __name__ == "__main__":
    main()
