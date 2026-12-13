# Contributing an editor

Start with the [protocol](docs/protocol.md). Keep the 102 public messages out of tuning and disclose any prior use. Reuse the published inputs without changing spelling or punctuation. Submit only outputs from these public inputs.

Include the editor source or invocation, immutable revision, license, prompt, decoding settings, hardware, warm-up policy and any failures. Document how the editor asks for review. Save predictions under a new lowercase ID in `predictions/` and add the matching entry to `systems.json`. Use `python3 uttermark.py digest` followed by the file name to compute its checksum.

Regenerate `results.json` with the results command. Replace the corresponding table in the English README with the output of the table command. Then run verification and tests. Keep previous runs intact, including ties and regressions. A change to data, labels or scoring requires a separate protocol version and a comparison against the previous one. New examples should be original, cleared for reuse and independent of existing families.

For German, use `predictions-de/`, `systems-de.json` and `results-de.json`. Run the same commands with `--track de` before the command name. The two sets have distinct IDs and input hashes.
