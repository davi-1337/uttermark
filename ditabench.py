"""Offline evaluation for transcript editors. Requires Python 3.10+."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from scoring import report, scores

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "bench.jsonl"
PREDICTIONS = ROOT / "predictions"
DIGEST = "c67cefc98ccf608ee01bc094eac4b4ddd1959bfa6e182e8e636544684277cea0"
REVISION = "18ffccd84f038a71e4def1454c243b9c95458165"
VERSION = "1.0.0"


def unique(pairs):
    mapped = dict(pairs)
    if len(mapped) != len(pairs):
        raise ValueError("Duplicate JSON key")
    return mapped


def decode(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique)


def encode(data):
    return json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n"


def frozen(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch for {path.name}")
    return raw


def dataset(path=DATA):
    return [decode(line) for line in frozen(path, DIGEST).splitlines()]


def identity(rows):
    return {r["id"]: {"text": r["verbatim"], "review": False} for r in rows}


def inputs(rows):
    for row in rows:
        yield {"id": row["id"], "verbatim": row["verbatim"]}


def published(rows):
    entries = decode((ROOT / "systems.json").read_bytes())
    baseline = scores(rows, identity(rows))
    systems = []
    for slug, meta in entries.items():
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            raise ValueError("Invalid system ID")
        if set(meta) != {"name", "method", "hardware", "source", "revision", "sha256"}:
            raise ValueError(f"Invalid system metadata for {slug}")
        predictions = decode(frozen(PREDICTIONS / f"{slug}.json", meta["sha256"]))
        if slug == "identity" and predictions != identity(rows):
            raise ValueError("Changed identity predictions")
        systems.append(dict(id=slug, **meta, **report(scores(rows, predictions), baseline)))
    if "identity" not in entries:
        raise ValueError("Missing copy baseline")
    systems.sort(key=lambda s: (s["overall"]["mean"], s["id"]))
    return dict(version=VERSION, dataset="NexoBench v2", revision=REVISION, sha256=DIGEST,
                n=len(rows), groups=len({r["group"] for r in rows}), systems=systems)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("inputs", help="Export just ID and verbatim, one JSON object per line")
    commands.add_parser("copy", help="Print the identity baseline as a predictions object")
    commands.add_parser("results", help="Rebuild the full public leaderboard JSON on stdout")
    commands.add_parser("verify", help="Check dataset, predictions and leaderboard")
    digest = commands.add_parser("digest", help="Compute a file's SHA-256")
    digest.add_argument("file", type=Path)
    score = commands.add_parser("score", help="Score frozen predictions vs copy or a second editor")
    score.add_argument("file", type=Path)
    score.add_argument("--frozen", required=True, help="Expected SHA-256 of predictions")
    score.add_argument("--baseline", type=Path, help="Optional comparison file")
    score.add_argument("--baseline-sha", help="Expected SHA-256 of comparison file")
    score.add_argument("--details", action="store_true", help="Include per-example diagnostics")
    args = parser.parse_args()
    try:
        if args.command == "digest":
            print(hashlib.sha256(args.file.read_bytes()).hexdigest())
            return
        rows = dataset()
        if args.command == "inputs":
            for row in inputs(rows):
                print(json.dumps(row, ensure_ascii=False))
        elif args.command == "copy":
            print(encode(identity(rows)), end="")
        elif args.command == "score":
            if bool(args.baseline) != bool(args.baseline_sha):
                parser.error("Supply both --baseline and --baseline-sha")
            candidate = scores(rows, decode(frozen(args.file, args.frozen)))
            baseline = (decode(frozen(args.baseline, args.baseline_sha))
                        if args.baseline else identity(rows))
            result = dict(version=VERSION, sha256=DIGEST, predictions_sha256=args.frozen,
                          baseline_sha256=args.baseline_sha or "copy",
                          **report(candidate, scores(rows, baseline)))
            if args.details:
                result["details"] = candidate
            print(encode(result), end="")
        else:
            result = published(rows)
            if args.command == "verify":
                if encode(result).encode() != (ROOT / "results.json").read_bytes():
                    parser.error("Recomputed results differ from results.json")
                print(f"Verified {len(result['systems'])} systems on {len(rows)} inputs.")
            else:
                print(encode(result), end="")
    except (OSError, ValueError, OverflowError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
