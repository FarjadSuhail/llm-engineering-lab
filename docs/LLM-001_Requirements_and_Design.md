# LLM-001 — Token Analysis Utility

Phase 2 · Week 6 · Lesson 1 · Checkpoint B

## Scope and business scenario

Build a reusable Python component for a future enterprise multi-provider LLM gateway serving German and English content. Raw text token counts support cost estimation and context management; they are not guaranteed to equal billable API usage because message framing, tools and provider accounting may add overhead. Gateway integration is future work.

## Repository and workflow

Continue in `llm-engineering-lab`, on `feature/llm-001-token-analysis`. Review and commit exploratory work as appropriate before branching. Requirements → design → implementation → tests → lint/CI → review → human approval → merge. No implementation has been reviewed for this utility yet.

## Business requirements

| ID | Requirement |
|---|---|
| BR-01 | Support arbitrary text, including German and English. |
| BR-02 | Calculate character count, whitespace-based word count, token count and tokens per word. |
| BR-03 | Support `o200k_base` and `cl100k_base`. |
| BR-04 | Handle empty and whitespace-only input safely. |
| BR-05 | Return structured reusable results using Pydantic. |
| BR-06 | Provide raw text token counts for downstream estimation. |

## Design decisions

| ID | Decision | Rationale |
|---|---|---|
| DD-001 | Return `None` for tokens per word when word count is zero. | Preserve valid metrics; ratio is undefined. |
| DD-002 | Raise `ValueError` for unsupported encoding names; no silent fallback. | Fail fast rather than produce misleading estimates. |
| DD-003 | Do not explicitly round the ratio in the backend. | Preserve calculated precision; presentation layer formats it. |
| Proposed DD-004 | Strict Pydantic validation for internally generated results. | Detect incorrect types early; awaiting learner agreement. |

## Output data contract

Proposed model name: `TokenAnalysis`.

| Field | Type |
|---|---|
| encoding_name | str |
| character_count | int |
| word_count | int |
| token_count | int |
| tokens_per_word | float or None |

## Behavioral acceptance criteria

### AC-01 — Empty input (BR-04, DD-001)
Given an empty string and `o200k_base`, when analyzed, then character, word and token counts are all zero, ratio is `None`, and no exception is raised.

### AC-02 — Whitespace-only input (BR-04, DD-001)
Given exactly three spaces and `o200k_base`, when analyzed, then character count is 3, word count is 0, token count is 1, ratio is `None`, and no exception is raised.

### AC-03 — Word counting (BR-02)
Given words separated by whitespace, when counted, then spaces, tabs and newlines are recognized as separators; consecutive, leading and trailing whitespace do not create extra words. Use `text.split()` rather than `text.split(" ")`.

### AC-04 — Unsupported encoding (BR-03, DD-002)
Given valid text and `unknown_base`, when analyzed, then raise `ValueError` with a message identifying the unsupported encoding, without fallback.

### AC-05 — Numerical precision (BR-02, DD-003)
Given 8 words and 11 tokens, when calculating the ratio, then return 1.375 without explicit rounding.

### AC-06 — Structured output (BR-05)
Given valid text and a supported encoding, when analyzed, then return a Pydantic `TokenAnalysis` model containing all five fields conforming to their declared types; invalid field values must raise `ValidationError`. Exact strictness and additional constraints remain to be finalized.

### AC-07 — Tokenizer comparison (pending)
Define testable behavior for both supported encodings using English, German, German compound, JSON and Python samples. Finalize in the next step.

## Revision notes

- Business requirements describe needs; acceptance criteria define testable outcomes. Given–When–Then specifies context, action and expected result.
- Traceability connects requirements, decisions, acceptance criteria, implementation and tests. Update affected artifacts when requirements change.
- `len(text)` counts Unicode code points; `len(text.split())` counts whitespace-separated units, not linguistic words.
- `"   ".split()` returns `[]`; `"Hello   world".split(" ")` returns `['Hello', '', '', 'world']`; `"Hello\tworld".split(" ")` returns a one-element list.
- Separation of Concerns: backend computes the ratio, presentation formats it (e.g. 1.375 displayed as 1.38). Python floats still have finite precision.
- `ValueError` indicates an inappropriate value; `TypeError` an inappropriate type; `KeyError` a missing mapping key; `ZeroDivisionError` division by zero.
- Ordinary dictionaries do not enforce field types. Multiplying `"eleven"` by a float raises `TypeError`.
- Pydantic validates at model construction. Default integer validation accepts `11` and coerces `"11"` to `11`, but rejects `"eleven"`. Strict integer validation rejects both strings. Coercion happens during validation, not arithmetic.

## Interview practice

1. How do business requirements differ from acceptance criteria? Needs versus measurable outcomes.
2. Why return `None` for a zero-word ratio? The ratio is undefined but other metrics remain valid.
3. Why reject unsupported encodings? Silent fallback risks inaccurate token estimates; fail fast.
4. How does Separation of Concerns apply here? Preserve calculated values in the backend and format in the presentation layer.
5. Why use `split()` instead of `split(" ")`? Default whitespace splitting handles runs, tabs and newlines without empty fields.
6. Why use Pydantic rather than an ordinary dictionary? A declared data contract and runtime validation at the producer boundary.
7. What is type coercion? Conversion of compatible values during validation; strict validation rejects inappropriate types rather than coercing them.

## Remaining work

Finalize AC-07 and strictness decision; design the reusable interface; implement independently; test empty/whitespace, multilingual text, JSON, Python, unsupported encodings and schema behavior; document API estimation limitations; run pytest, lint and CI; review before merge. The five-sample exploratory experiment is complete by learner report, but utility implementation and automated verification are pending.
