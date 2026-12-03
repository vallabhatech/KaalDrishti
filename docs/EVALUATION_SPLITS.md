# Leakage-Safe Evaluation Split Policy

**Status reviewed: 2026-12-03**  
**Current project scope:** rule-based synthetic telemetry lab.  
**Implemented split:** none.  
**Split seed / split command:** not applicable; no train, validation, or test partition has been created.

## Why there is no current split

The simulator cycles through five predefined scenario keys, and the emitted `event_type` already selects the matching rule. These generated events are not independent, independently labeled observations. A random row split would put repeated templates and the same simulator process in multiple partitions, while also testing the rule against the very scenario key that supplies its answer. That would create a misleading evaluation, not a leakage-safe threat-detection benchmark.

CICIDS2017 is documented in [DATASET.md](DATASET.md) as a candidate that was reviewed but not adopted or downloaded. Its files were not inspected, so this repository does not know which record/session/group fields are present in a selected artifact or how to safely map those fields. No split is inferred from the candidate's capture days or labels.

## Leakage controls required before any future dataset evaluation

A future evaluation must be a separately scoped change with an exact dataset artifact and source schema. Before splitting:

1. **Define the prediction unit and label.** Document what each row represents, when its label becomes known, and which fields are identifiers, features, labels, or post-event outcomes.
2. **Choose a group key from fields actually present in that dataset.** Keep records from the same host, session, incident, capture, or other related activity in one partition. Use the narrowest defensible unit that prevents the same activity or near-duplicate records from crossing partitions. Never invent a group identifier.
3. **Use time ordering when the claim is future-time generalization.** Sort by the source event timestamp and hold out later time blocks. If a session spans a boundary, assign the whole session to one side or remove a documented boundary interval. Do not randomly mix adjacent events from a single activity across partitions.
4. **Check overlap before fitting.** Assert that group IDs do not overlap across train/validation/test; report time ranges, row counts, label counts, and any dropped boundary rows. If the dataset lacks a defensible group/time field, explain that limitation and do not claim resistance to session or temporal leakage.
5. **Fit learned preprocessing on training rows only.** Fit imputation values, scaling, encoding vocabularies, feature selection, resampling, thresholds, and other learned transforms on train only. Apply the frozen transforms to validation/test. Select model settings and thresholds using validation only. Use test once for final reporting.
6. **Exclude leakage fields.** Never use ground-truth labels, dataset-provided attack names, post-event outcomes, alert/rule results, target-derived identifiers, or fields unavailable at the claimed decision time as model inputs. Keep identifiers for grouping/auditing and drop them from features unless a justified experiment says otherwise.
7. **Freeze and record the split.** Commit a manifest containing dataset name/version/checksum, source column names, target, group/time key, split method and proportions, random seed (if randomized), row/group counts, time ranges, label counts, preprocessing fit policy, code version, and exact command. Store split membership by stable record IDs or a deterministic script; do not rely on row order alone.

## Reproduction command and seed

There is intentionally no executable split command or seed in this repository today: no compatible real dataset has been selected, and the active synthetic `event_type` field is the scenario selector rather than a valid independent target for model evaluation. Inventing a seed or publishing a command against unverified columns would imply a split exists when it does not.

When a dataset adapter and split implementation are added, the run manifest must include the literal command and seed used. For example, after those tools exist, record a concrete command in this form (the following is a **template, not a runnable command**):

```text
python -m <implemented_split_module> \
  --input <exact_dataset_artifact> \
  --target <verified_label_column> \
  --group <verified_activity_group_column> \
  --seed <recorded_integer_seed> \
  --output <versioned_split_directory>
```

For chronological evaluation, the implementation must instead accept and record verified timestamp and cutoff fields and preserve whole groups across boundaries. The actual command, actual seed (if applicable), and resulting manifest belong in the same commit as that future evaluation. Until then, report “no split; no model evaluation” and do not report model metrics.
