# Title/abstract screening instruction: reconstruction

**Status: reconstruction, not the original prompt.** The verbatim prompt and generation
settings used with Claude Opus 4.8 (Anthropic) during title/abstract screening were not
archived. This file restates, in prompt form, the decision rules the model was asked to
apply. It was written in December 2026 from three archived sources:

1. the eligibility criteria in `inclusion_exclusion.md` (I1-I5, E1-E7);
2. the decision labels the model actually produced (`include-candidate`, `exclude`,
   `known-in-corpus`), preserved in
   `../07_reviewer_audit/reviewer_screening_disagreements_for_adjudicator_20260704.csv`
   (column `llm_decision_raw`);
3. the reason labels the model actually produced (column `llm_reason`):
   `EEG cross-subject emotion (journal)`, `not-eeg-emotion`, `not-cross-subject`,
   `off-depression`, `off-stress`, `off-motionsickness`, `nonprimary-review`,
   `nonprimary-survey`, `duplicate`.

The wording below may differ from the original. It is provided so that readers can see the
decision rules in operational form and can re-run an equivalent screening pass. It was not
used to produce any decision reported in the article.

---

## Reconstructed instruction

You are screening bibliographic records for a systematic review of cross-subject EEG
emotion recognition. For each record you receive a title, abstract, venue, year and DOI.
Decide from the title and abstract only.

**Include as `include-candidate` if the record plausibly satisfies all of:**

- I1. It uses EEG to recognize emotion or affective state. Multimodal studies qualify
  if EEG results are reported separately.
- I2. It evaluates generalization to people or recordings not used for training:
  cross-subject, subject-independent, leave-one-subject-out, cross-session, domain
  adaptation, domain generalization, source-free adaptation, few-shot target adaptation,
  or cross-dataset transfer.
- I3. It reports at least one quantitative performance metric.
- I4. It uses a public dataset or a dataset described well enough to identify it.
- I5. It is likely to describe the protocol in enough detail to classify the split and
  any use of target-subject data.

**Exclude (`exclude`) if any of the following is clear from the title/abstract:**

- not EEG, or EEG used for a task other than emotion/affect recognition
  (reason `not-eeg-emotion`; use `off-depression`, `off-stress` or
  `off-motionsickness` when the target is a clinical or other non-emotion state);
- only subject-dependent evaluation, with no cross-subject or transfer result
  (reason `not-cross-subject`);
- a review, survey, editorial or other non-primary report
  (reason `nonprimary-review` or `nonprimary-survey`);
- a duplicate of a record already screened (reason `duplicate`).

**If the record is already in the review corpus**, answer `known-in-corpus`.

**When in doubt, include.** Do not exclude because the protocol is unclear or because a
leakage risk is suspected; those questions are settled at full text.

**Output** one line per record: `record_id, decision, reason`, where the reason for an
included record is `EEG cross-subject emotion (journal)`.
