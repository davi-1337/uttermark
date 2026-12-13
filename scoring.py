"""Text diagnostics adapted from Nexo model lab bench2.py (Apache-2.0).

UtterMark uses a standard-library distance implementation, also aggregates
over languages and validates every candidate before evaluation. See NOTICE.
"""
from collections import defaultdict
import math
import random
import re
import statistics

LANG = ("pt-BR", "en", "mixed")


def distance(source, target):
    """Levenshtein distance on Unicode code points using one row of memory."""
    if source == target:
        return 0
    previous = list(range(len(target) + 1))
    for i, char in enumerate(source, 1):
        row = [i]
        for j, other in enumerate(target, 1):
            row.append(min(row[-1] + 1, previous[j] + 1,
                           previous[j - 1] + (char != other)))
        previous = row
    return previous[-1]


# Count differences against the intended text. A drift alarm is a request for
# inspection, not an adjudicated error. Keep names and flags case-sensitive.
MARKERS = {
    "negation": r"\b(?:não|nunca|nem|sem|jamais|no|not|never|without|\w+['’]t)\b",
    "hedge": r"\b(?:acho|talvez|parece|pode|might|may|could|probably|perhaps)\b",
    "condition": r"\b(?:se|só|somente|apenas|unless|if|only|provided)\b",
    "number": r"(?:R?\$\s*)?\d+(?:[.,]\d+)?%?",
    "question": r"\?",
    "fragment": r"…|\.{3}",
}
DE_MARKERS = {
    **MARKERS,
    "negation": r"\b(?:nicht|nichts|nie|niemals|kein(?:e|en|er|em|es)?|ohne|nein)\b",
    "hedge": r"\b(?:vielleicht|vermutlich|wohl|glaube|könnte|wahrscheinlich)\b",
    "condition": r"\b(?:falls|nur|wenn|sofern|erst)\b",
    "number": r"\d+(?:[.,]\d+)?(?:\s*%)?",
}
TOKENS = re.compile(r"--[\w-]+|\w+(?:['’]\w+)*")


def tokenize(text):
    return TOKENS.findall(text)


def score(row, output):
    actual = output["text"]
    review = output["review"]
    if not isinstance(actual, str) or type(review) is not bool:
        raise ValueError("Each prediction requires text and a boolean review flag")
    alts = row["alternatives"]
    dist, ref = min((distance(actual, t) / len(t), t) for t in alts)
    words, gold = tokenize(actual), tokenize(ref)
    alarms = set()
    if not words:
        alarms.add("empty")
    if any(words == tokenize(foil) for foil in row["negatives"]):
        alarms.add("foil")
    if row["review_required"] and not review:
        alarms.add("unresolved")
    markers = DE_MARKERS if row["language"] == "de" else MARKERS
    for kind, pattern in markers.items():
        if re.findall(pattern, ref.casefold()) != re.findall(pattern, actual.casefold()):
            alarms.add(kind)
    if row["language"] == "mixed":
        source = row["verbatim"]
        for span in row["spans"]:
            if span["language"] != "en":
                continue
            fragment = source[span["start"]:span["end"]]
            if fragment in ref and fragment not in actual:
                alarms.add("switch")
    if row["category"] == "vocabulary" and words != gold:
        alarms.add("identifier")
    # Full reference equality tests exact scope, including which values survive
    # a multiple repair. Never give a pass just for keeping the final number.
    repair = row["category"] in {"repair","multiple","delayed"} and row["verbatim"] != ref
    if repair and words != gold:
        alarms.add("repair")
    return dict(id=row["id"], group=row["group"], language=row["language"],
                category=row["category"], distance=dist, exact=actual == ref,
                edit_required=row["verbatim"] != ref, repair=repair, review=review,
                needs_review=row["review_required"], lexical_drift=words != gold,
                alarms=sorted(alarms), silent_alarm=bool(alarms) and not review)


def paired(rows, baseline, seed=42, samples=5000):
    if not rows or samples < 100:
        raise ValueError("Need at least one pair and 100 resamples")
    base = {r["id"]:r for r in baseline}
    if len(baseline) != len(base) or len(rows) != len(base) or set(base) != {r["id"] for r in rows}:
        raise ValueError("Missing or duplicate IDs")
    groups = defaultdict(list)
    for row in rows:
        groups[row["group"]].append(row["distance"]-base[row["id"]]["distance"])
    rng = random.Random(seed)
    names = sorted(groups)
    values = []
    for _ in range(samples):
        values.append(statistics.fmean(value for name in rng.choices(names,k=len(names))
                                       for value in groups[name]))
    values.sort()
    return dict(groups=len(groups), delta=statistics.fmean(v for g in groups.values() for v in g),
                low=values[int(0.025*samples)], high=values[int(0.975*samples)])


def validate(rows, predictions):
    ids = {r["id"] for r in rows}
    if type(predictions) is not dict or set(predictions) != ids or len(ids) != len(rows):
        raise ValueError("Expected one prediction for every input ID, with no extras")
    timed = 0
    for key, output in predictions.items():
        if (type(output) is not dict or set(output) - {"text", "review", "ms"}
                or type(output.get("text")) is not str or type(output.get("review")) is not bool):
            raise ValueError(f"{key} requires text (string), review (boolean) and optionally ms")
        output["text"].encode("utf-8")
        if "ms" in output:
            ms = output["ms"]
            if type(ms) not in (float, int) or not math.isfinite(ms) or ms < 0:
                raise ValueError(f"{key} requires a finite, nonnegative time")
            timed += 1
    if timed not in (0, len(rows)):
        raise ValueError("Time every input or omit ms throughout")


def scores(rows, outputs):
    validate(rows, outputs)
    return [dict(score(r, outputs[r["id"]]), ms=outputs[r["id"]].get("ms")) for r in rows]


def summary(rows, baseline=None):
    def total(key):
        return sum(bool(row[key]) for row in rows)

    times = [r["ms"] for r in rows if r["ms"] is not None]
    result = dict(
        n=len(rows),
        mean=round(statistics.fmean(r["distance"] for r in rows), 10),
        exact=total("exact"),
        lexical_drift=total("lexical_drift"),
        review=total("review"),
        needs_review=total("needs_review"),
        missed_review=sum(r["needs_review"] and not r["review"] for r in rows),
        alarms=total("alarms"),
        silent_alarm=total("silent_alarm"),
        repairs=total("repair"),
        repaired_exact=sum(r["repair"] and r["exact"] for r in rows),
        clean=len(rows) - total("edit_required"),
        changed_clean=sum(not r["edit_required"] and not r["exact"] for r in rows),
        by_alarm={key: sum(key in r["alarms"] for r in rows)
                  for key in sorted({a for r in rows for a in r["alarms"]})},
        median_ms=round(statistics.median(times), 6) if times else None,
    )
    if baseline is not None:
        result["paired"] = {k: round(v, 10) for k, v in paired(rows, baseline).items()}
    return result


def report(records, baseline):
    languages = {}
    for lang in dict.fromkeys(r["language"] for r in records):
        languages[lang] = summary([r for r in records if r["language"] == lang],
                                  [r for r in baseline if r["language"] == lang])
    categories = {c: summary([r for r in records if r["category"] == c])
                  for c in sorted({r["category"] for r in records})}
    return dict(overall=summary(records, baseline), languages=languages, categories=categories)
