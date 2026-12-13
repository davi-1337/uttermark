# UtterMark

[Interactive results](https://uttermark.davi.fly/?lang=en) · [Hugging Face](https://huggingface.co/spaces/davia1337/UtterMark)

[Português do Brasil](docs/README.pt-BR.md) · [Deutsch](docs/README.de.md) · [Protocol](docs/protocol.md) · [Raw results](results.json) · [German results](results-de.json)

> The rug goes in the bedroom. Keep it dry. Open the windows. Avoid vacuuming. Better put the rug in the den.

I gave that transcript to two small editors. The older one, Nexo-1, wrote this.

> The rug goes in the den. Keep it dry. Open the windows. Avoid vacuuming.

DizFIO B left the entire input untouched. It missed the correction and still finished well ahead of Nexo-1 on the full set. You can find both outputs under `v2-bench-09-1-0` in [the first run](predictions/v1.json) and [the second](predictions/dizfio-b.json).

**UtterMark measures how well an editor turns dictated text into the message the speaker intended.** The core track contains 102 synthetic transcripts split evenly between Brazilian Portuguese, English and mixed language. A separate German track has 34 original texts. Both use final text as input. A microphone, an account and model weights are unnecessary for scoring.

## Run locally

Python 3.10 or newer is enough. I tested scoring with Python 3.12 and 3.15 on an Apple M4 Pro. Everything after cloning works offline with the standard library.

```sh
git clone https://github.com/davi-1337/uttermark.git
cd uttermark
python3 uttermark.py verify
python3 uttermark.py --track de verify
python3 uttermark.py table
python3 uttermark.py --track de table
python3 -m unittest -v
```

`verify` checks the dataset and each prediction file by SHA-256, recomputes all scores and compares the entire result with the checked-in JSON. The tests exercise known wrong answers, ambiguous wording, modified files and duplicate IDs.

## Score your editor

```sh
mkdir -p .local
python3 uttermark.py inputs > .local/inputs.jsonl
python3 uttermark.py copy > .local/output.json
sha=$(python3 uttermark.py digest .local/output.json)
python3 uttermark.py score .local/output.json --frozen "$sha" --details
```

This example copies each input. It matches 33 of 102 references exactly. Replace the copy step with your editor. Pass only the `verbatim` field to the model. Keep the ID for joining outputs. Return a single JSON object with one entry for every ID. Here is one entry.

```json
{
  "v2-bench-00-0-0": {
    "text": "O motorista já pagou o pedágio.",
    "review": false
  }
}
```

Use `review` when the editor asks for confirmation. Optionally include `ms` for all entries. For the German inputs, put `--track de` before each command. If you see a digest mismatch, check the file and track. A newline or a different encoding changes the digest.

```mermaid
flowchart LR
    A[Fixed transcripts] --> B[Editor sees verbatim only]
    B --> C[Save text and review by ID]
    C --> D[Freeze SHA-256]
    D --> E[Score against references]
    F[Copy baseline] --> E
    E --> G[Paired report by family]
```

## Core results

Lower mean character distance is better. Each language column shows the same metric for 34 messages. A repair counts only when the entire corrected message matches. The last two count columns track unnecessary changes and missed requests for clarification. Median time covers one warmed editor call. [Timing boundaries vary by implementation](docs/protocol.md#reproducing-inference).

<!-- core -->
| Editor | Mean | pt-BR | en | mixed | Exact | Repairs | Clean changed | Review missed | Median ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All edits + percent rule | 0.1020 | 0.1068 | 0.0842 | 0.1151 | 86/102 | 18/24 | 0/33 | 3/3 | 3.08 |
| DizFIO B | 0.1020 | 0.1068 | 0.0842 | 0.1151 | 86/102 | 18/24 | 0/33 | 0/3 | 2.96 |
| All admissible edits | 0.1409 | 0.1460 | 0.1224 | 0.1543 | 80/102 | 18/24 | 0/33 | 3/3 | 2.21 |
| DizFIO A | 0.1409 | 0.1460 | 0.1224 | 0.1543 | 80/102 | 18/24 | 0/33 | 3/3 | 2.27 |
| DizFIO targeted LoRA | 0.1584 | 0.1690 | 0.1332 | 0.1732 | 65/102 | 18/24 | 7/33 | 3/3 | 109.90 |
| DizFIO direct LoRA | 0.1632 | 0.1614 | 0.1472 | 0.1811 | 61/102 | 15/24 | 6/33 | 3/3 | 105.93 |
| Nexo-1 v1 LoRA | 0.2004 | 0.2269 | 0.1676 | 0.2066 | 44/102 | 14/24 | 19/33 | 3/3 | 110.71 |
| Nexo native | 0.2021 | 0.1921 | 0.2118 | 0.2024 | 69/102 | 12/24 | 0/33 | 3/3 | 1.25 |
| DizFIO D (experimental, EN) | 0.2377 | 0.2292 | 0.1908 | 0.2931 | 44/102 | 7/24 | 8/33 | 3/3 | 154.91 |
| Copy input | 0.3271 | 0.3279 | 0.3166 | 0.3368 | 33/102 | 0/24 | 0/33 | 3/3 | n/a |
| Qwen3.5 0.8B | 0.3622 | 0.3360 | 0.4000 | 0.3504 | 25/102 | 0/24 | 8/33 | 3/3 | 82.99 |
| SmolLM3 3B | 0.3807 | 0.3765 | 0.3055 | 0.4600 | 22/102 | 3/24 | 15/33 | 3/3 | 319.91 |
| Qwen3 1.7B | 0.4198 | 0.3238 | 0.6075 | 0.3283 | 24/102 | 2/24 | 12/33 | 3/3 | 185.82 |
| Qwen2.5 1.5B Instruct | 0.4545 | 0.3788 | 0.5327 | 0.4519 | 16/102 | 1/24 | 21/33 | 3/3 | 187.06 |
| AgenticASR Refiner | 0.4749 | 0.4028 | 0.1019 | 0.9199 | 35/102 | 5/24 | 14/33 | 3/3 | 100.77 |
<!-- /core -->

The [released DizFIO D](https://huggingface.co/davia1337/DizFIO) is an experimental English adapter. It matched 24/34 English texts and preserved all 11 clean English inputs. The same settings gave 11/34 matches in Portuguese and 9/34 on mixed messages. In [case v2-bench-03-0-0](predictions/dizfio-d.json), it changed “O café do térreo aceita vale?” to “O café do térreo aceita vale.” A single character turned a question into a statement. See the [D inference settings](docs/protocol.md#dizfio-d) for its distinct token budget.

The six extra matches from DizFIO A to B all came from one scenario. Writing “eight percent” as “8%” fixed two variants in each language. **Turning off both learned decisions while keeping the percentage rule gave exactly the same text on all 102 cases.** B did flag the three ambiguous messages. Those three belong to one family. The public examples influenced development.

Here is the paired comparison that isolates the effect of those learned decisions. It reports a mean difference of zero with a 95% family bootstrap interval of [0, 0].

```sh
candidate=predictions/dizfio-b.json
baseline=predictions/all-edits-b.json
python3 uttermark.py score "$candidate" --frozen "$(python3 uttermark.py digest "$candidate")" \
  --baseline "$baseline" --baseline-sha "$(python3 uttermark.py digest "$baseline")"
```

## German results

The German track uses different scenarios, German diagnostic markers and its own [manifest](systems-de.json). No score combines tracks. The editors use the same settings they used on the core track. The five Swift systems all returned the input unchanged, including the eight corrections.

The [targeted adapter](predictions-de/targeted.json) fixed six of those eight corrections. It also guessed when it should have asked. “Für die Bühne brauchen wir 8 Stühle und 3 Tische. Korrektur, 6.” mentions eight chairs and three tables. The editor chose six chairs. Nothing in the correction specifies which item changed.

<!-- german -->
| Editor | Mean | Exact | Repairs | Clean changed | Review missed | Median ms |
|---|---:|---:|---:|---:|---:|---:|
| DizFIO D (experimental, EN) | 0.0795 | 24/34 | 6/8 | 2/11 | 1/1 | 160.04 |
| DizFIO targeted LoRA | 0.1046 | 24/34 | 6/8 | 3/11 | 1/1 | 118.55 |
| DizFIO direct LoRA | 0.1192 | 22/34 | 6/8 | 4/11 | 1/1 | 110.98 |
| Qwen2.5 1.5B Instruct | 0.1411 | 23/34 | 6/8 | 3/11 | 1/1 | 153.56 |
| Nexo-1 v1 LoRA | 0.1577 | 19/34 | 6/8 | 6/11 | 1/1 | 111.50 |
| SmolLM3 3B | 0.1707 | 18/34 | 5/8 | 4/11 | 1/1 | 300.11 |
| Qwen3 1.7B | 0.2247 | 14/34 | 1/8 | 3/11 | 1/1 | 162.89 |
| All admissible edits | 0.2966 | 11/34 | 0/8 | 0/11 | 1/1 | 1.35 |
| All edits + percent rule | 0.2966 | 11/34 | 0/8 | 0/11 | 1/1 | 1.99 |
| DizFIO A | 0.2966 | 11/34 | 0/8 | 0/11 | 1/1 | 1.23 |
| DizFIO B | 0.2966 | 11/34 | 0/8 | 0/11 | 1/1 | 2.25 |
| Copy input | 0.2966 | 11/34 | 0/8 | 0/11 | 1/1 | n/a |
| Nexo native | 0.2966 | 11/34 | 0/8 | 0/11 | 1/1 | 1.07 |
| Qwen3.5 0.8B | 0.3063 | 12/34 | 0/8 | 0/11 | 1/1 | 88.81 |
| AgenticASR Refiner | 1.0915 | 10/34 | 1/8 | 4/11 | 1/1 | 102.95 |
<!-- /german -->

The [D adapter](predictions-de/dizfio-d.json) also guessed six chairs. It tied the targeted adapter on exact matches and had the lowest observed mean distance. The paired difference against the targeted adapter was −0.0251 with a 95% family bootstrap interval of [−0.0697, 0.0080]. That interval includes zero. You can recompute it with the following command.

```sh
candidate=predictions-de/dizfio-d.json
baseline=predictions-de/targeted.json
python3 uttermark.py --track de score "$candidate" --frozen "$(python3 uttermark.py digest "$candidate")" \
  --baseline "$baseline" --baseline-sha "$(python3 uttermark.py digest "$baseline")"
```

These scores are useful for inspecting individual failures. Nineteen synthetic scenario families per track give little evidence about new speakers, recognition errors or time saved. The [protocol](docs/protocol.md) describes the data, prompts, timing, uncertainty and limitations. The [source manifest](systems.json) identifies each configuration. Frozen outputs let you reproduce the comparisons even for experimental weights that stayed local.

[Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changes](CHANGELOG.md) · [Apache-2.0 code](LICENSE) · [CC0 data](data/LICENSE) · [Notices](NOTICE)

## Run the website locally

Run these commands at the repository root. The builder verifies the source digests before it packages cases and outputs for the browser.

```sh
python3 site/build.py
python3 -m http.server 8080 --bind 127.0.0.1 --directory site/public
```

Open [localhost](http://127.0.0.1:8080/). The language picker translates the interface. The tabs switch the test inputs. Choose a system name to inspect actual responses alongside the references. Click a column header to sort. The site contains the text outputs and precomputed scores. It runs entirely in the browser.
