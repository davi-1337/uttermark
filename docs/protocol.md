# How to compare two transcript editors

The first decision is what the editor ought to do with a sentence that sounds uncertain. Take `v2-bench-11-1-0`.

> The left leg is 4 cm and the right one is 7. It was 5.

Which leg? Returning the same words earns an exact text match. The editor also has to ask for review. A second score catches that omission.

## Core inputs

UtterMark 1.0 uses the complete, unmodified [NexoBench v2 test split](https://huggingface.co/datasets/davia1337/NexoBench/blob/18ffccd84f038a71e4def1454c243b9c95458165/v2/bench.jsonl). The SHA-256 of [the local copy](../data/bench.jsonl) is `c67cefc98ccf608ee01bc094eac4b4ddd1959bfa6e182e8e636544684277cea0`. The [generator](https://github.com/davi-1337/nexo-model/blob/b20d80834490310f482d0647579abf72bc300021/corpus2.py) assigns whole scenarios to splits before generating variants. All 102 passed structural checks. Zero were excluded.

Each of the 19 families includes Portuguese, English and mixed versions. Some include a clean version, a hesitation or a revision of the same idea. Cases share editing patterns with NexoCorpus. These public examples were visible during development and influenced the rules for questions and percentages. Repeated evaluation can favor systems written for these examples. Use fresh topics and independent judgments before drawing conclusions about users.

| Per language | Count |
|---|---:|
| All texts | 34 |
| Already matches reference | 11 |
| Requires a text change | 23 |
| Explicit, repeated or delayed repair, a subset of changes | 8 |
| Needs clarification | 1 |

The messages are synthetic. There were zero speakers, human reviewers or adjudicators. No recordings, recognition errors, accents, background noise, streaming timestamps or user acceptance times are represented. The partial prefixes are unrelated to this final-text task. Treating the mixed lines as a representative sample of bilingual speech would overstate the evidence.

## Run an editor

1. Choose your checkpoint, decoding settings, prompt and review policy on separate development data. Record the revisions and any prior exposure to this test. Freeze them before running.
2. Use `python3 uttermark.py inputs`. Pass only `verbatim` to a fresh editor context on every call. Keep the ID outside the model. It encodes a scenario and language. References, categories, foils and language annotations also stay outside.
3. Save one UTF-8 JSON object with 102 unique ID keys for core or 34 for German. Each value contains the returned string `text` and a boolean `review`. Set it to true when the editor itself would stop to ask the writer for confirmation. Preserve failed generations as empty strings and report failures. Do not filter the test.
4. Optional `ms` records elapsed milliseconds for that input. Time every case or omit the field throughout. Freeze the file digest and run the scorer. The digest detects changed bytes. It cannot prove that a system never saw the references.
5. Compare systems directly with `--baseline` and `--baseline-sha`. Sharing a comparison against the copy baseline does not establish that two systems differ from each other. Inspect individual records with `--details`.

## Reading the scores

For each reference, count the minimum single-character insertions, deletions and substitutions needed to turn the output into the reference. Divide by that reference's length, then take the smallest ratio across references. Version 2 has one reference per text. Work on Unicode code points exactly as received, retaining punctuation, capitalization and whitespace. A long addition can produce a value above one. The mean weights every message equally.

| JSON field | Interpretation |
|---|---|
| `mean`, `exact` | Mean normalized distance and count of literal matches. A proposed text always counts, even with review. |
| `repaired_exact` / `repairs` | Exact matches among corrections requiring changes in the repair, multiple and delayed categories. |
| `changed_clean` / `clean` | Unwanted rewrites of texts that already matched. |
| `review` | Total confirmation requests, including unnecessary ones. |
| `missed_review` / `needs_review` | Ambiguous inputs released without a confirmation request. |
| `alarms`, `silent_alarm` | Texts with any diagnostic flag and the subset released without review. |
| `by_alarm` | Counts of individual flags. A text can have several flags. |
| `lexical_drift` | Ordered tokens differ from the reference, ignoring most punctuation. |
| `median_ms` | Median local edit duration when measured. |
| `paired` | Mean distance difference, candidate minus baseline, with lower and upper 95% bootstrap limits. |

The [marker lists](../scoring.py) check numbers, conditions, negation, hedging, questions, unfinished clauses, selected English spans, identifiers and repairs. The scorer flags empty token lists, exact token matches to a known wrong alternative and skipped clarification. It can mistake Portuguese “no” for a negation or flag “eight percent” for “8%”. Other errors escape detection. A lower silent count can come solely from requesting more reviews. The tests verify all reference and deliberately wrong outputs as controls.

## Uncertainty

Pair predictions by ID. For each of 5,000 draws, sample 19 families with replacement and include every message from each selected family, retaining duplicates. Compute the mean paired difference over those messages. Sort the draws and report indices 125 and 4,875, counting from zero. Python's local random generator uses seed 42 and sorted family names. Repeat within each language. The 19 handpicked families place a hard limit on generalization. Category breakdowns are descriptive. No adjustment is applied for comparing many editors.

## Reproducing inference

All core model runs used the same 102 inputs on one Apple M4 Pro with 24 GiB and macOS 26.7. The [original runner](https://github.com/davi-1337/nexo-model/blob/5361a4cac901bfef11e1a72b574f07d8b961768a/uttermark_run.py) fixes the input shuffle at 1337, performs one warm-up and measures one call per message. Model loading and compilation are excluded. Swift reports internal edit time. MLX counts prompt formatting, tokenization and generation. These durations describe that run and exclude speech recognition, delivery and review time.

The [manifest](../systems.json) records the source, revision or exported source hash, method, hardware and output digest of each system. Swift builds use optimization. The learned edit selector has 134 coefficients. The B policy adds 19 review coefficients and percentage formatting. The two “all edits” runs bypass learned filtering. Compare B to the version with its formatting rule retained.

The original MLX runs use greedy generation capped at 96 new tokens. The unadapted models share a [two-example editing prompt](https://github.com/davi-1337/nexo-model/blob/5361a4cac901bfef11e1a72b574f07d8b961768a/evaluate2.py). The original adapters use their [training prompt](https://github.com/davi-1337/nexo-model/blob/5361a4cac901bfef11e1a72b574f07d8b961768a/lab.py). These are comparisons of complete configurations. Raw text decoders have no separate review channel. Only the text component of AgenticASR is evaluated.

The included predictions are sufficient for every score. For new inference, use that runner revision and follow its [training and export notes](https://github.com/davi-1337/nexo-model/blob/5361a4cac901bfef11e1a72b574f07d8b961768a/docs/dizfio.md). Its command takes a system ID from the manifest. In the prepared model checkout, the Qwen2.5 example is `uv run --offline --locked python uttermark_run.py q25`. To run the German track, append `--german ../uttermark/data/de.jsonl`. It verifies local weights or Swift exports before evaluation. Experimental adapters that were never released would require retraining. A new run can differ in runtime and output. Preserve its separate digest.

### DizFIO D

The [experimental English adapter](https://huggingface.co/davia1337/DizFIO/tree/c822f6cb0f95de2dd76b9c5321e0188fd445808d) uses a [separate runner](https://github.com/davi-1337/nexo-model/blob/6c0398d789dae0465d64f63d1b60b56ba9741d3f/uttermark_d.py) with the same shuffle, warm-up procedure and timed batch size of one. It keeps its own training prompt and greedy decoding budget of `max(384, prompt tokens + 128)`. The adapter cannot request clarification. Portuguese, mixed and German inputs probe transfer beyond its intended language. Its developers had seen these public test sets before this run.

To rerun D, check out that runner revision in a sibling `nexo-model` repository. Follow the [adapter verification steps](https://github.com/davi-1337/nexo-model/blob/6c0398d789dae0465d64f63d1b60b56ba9741d3f/docs/d.md#research-packaging) and run this from the model repository.

```sh
HF_HUB_OFFLINE=1 uv run --locked --offline python uttermark_d.py ../uttermark/data --folder .local/check-d
```

The two prediction files are `.local/v2/uttermark/dizfio-d.json` and `.local/v2/uttermark-de/dizfio-d.json`. Freeze each new digest before scoring. The measured times will differ. All 136 outputs in this release were nonempty and completed within budget. The longest generations used 42 tokens on core and 21 on German.

## Design notes, 13 December 2026

* [Toyin, Umesh and Aldarmaki](https://www.isca-archive.org/interspeech_2026/toyin26_interspeech.pdf) show how the choice of verbatim or intended reference changes a speech recognizer comparison. Here the verbatim text is the starting point and the intended message is the target.
* [Teleki et al.](https://arxiv.org/abs/2509.20321v2) examine over-deletion in conversational transcripts. The 33 clean controls here make unnecessary rewriting visible.
* [Kumar, Gain and Ekbal](https://aclanthology.org/2026.acl-long.2137/) study whole-message correction alongside disfluency detection in three Indian languages. The full text of each repair matters here too. Their results cannot establish performance on Portuguese.
* [Koehn](https://aclanthology.org/W04-3250/) describes paired resampling for language system comparisons. Here translations and variants travel together in each resample.

## Separate German track

[UtterMark DE v1](../data/de.jsonl) contains 34 original synthetic German messages from 19 new families. SHA-256 is `cc3099344784f37249654fc6681357fad80098bc4ccf2ee0e43c1293305dfc59`. All 34 passed automated checks. Zero were excluded. These are independent scenarios written for this project under [CC0](../data/LICENSE). No external recordings, private messages or translated test cases were used.

Ten clean messages each have a hesitation variant. There is one ambiguous correction, eight explicit corrections in four pairs, two percentage conversions, two repetitions and one more hesitation. For example, “Wir treffen uns an Gleis 4, nein, Gleis 9.” should become “Wir treffen uns an Gleis 9.” The percentage reference uses a space before %. Modal particles such as “denn” remain in the text. Only the hesitation is deleted in those controls. Each row has a full target and a deliberately wrong alternative. Detailed repair alignments and streaming labels are outside this track.

German has separate patterns for negation, uncertainty, conditions and numbers. The edit metric, family resampling and confirmation policy are unchanged. German results use their own [prediction files](../predictions-de/) and [results](../results-de.json). All configurations retain their original prompts. Performance here reflects transfer to German with those settings. No German speaker adjudicated the references.

The distinction between removing a hesitation and rewriting a whole utterance also appears in [DISCO](https://aclanthology.org/2023.findings-emnlp.855/), a multilingual study including German. Its data did not enter UtterMark.
