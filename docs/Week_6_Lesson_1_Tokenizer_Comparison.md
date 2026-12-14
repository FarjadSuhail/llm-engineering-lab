# Week 6 — Lesson 1: Tokenizer comparison

Phase 2 · Checkpoint A · Supplement to the existing revision notes and interview.md.

## 1. Comparing vocabularies

`o200k_base` and `cl100k_base` use different vocabularies and tokenization rules. Token lengths are variable; IDs are not universal.

Observed compound: `Kraftfahrzeughaftpflichtversicherung` (36 characters, 36 UTF-8 bytes, one whitespace-separated word).

```text
o200k_base: K | raft | fahr | zeug | haft | pflicht | versicherung
            7 tokens
cl100k_base: K | raft | f | ahr | zeug | haft | pf | licht | vers | icher | ung
             11 tokens
```

The differences in `fahr`, `pflicht` and `versicherung` account for four additional tokens. Reduction relative to cl100k_base: (11 − 7) / 11 = 36.36%.

## 2. Incompatible tokenizer failures

```python
import tiktoken
a = tiktoken.get_encoding('o200k_base')
b = tiktoken.get_encoding('cl100k_base')
print(a.decode([4055]))  # raft
print(b.decode([4055]))  # pha
```

Both strings are valid, but the second is wrong for the intended source: silent data corruption. The learner also observed `KeyError: 'Invalid token for decoding: 105950'` when decoding the full source sequence with cl100k_base. Strict UTF-8 validation cannot detect every wrong-tokenizer result.

### Retokenization

```text
Source token IDs (7)
        | source.decode(..., errors='strict')
        v
Original Unicode text
        | target.encode(...)
        v
Target token IDs (11)
```

```python
ids = a.encode('Kraftfahrzeughaftpflichtversicherung')
text = a.decode(ids, errors='strict')
new_ids = b.encode(text)
assert b.decode(new_ids, errors='strict') == text
```

Store the tokenizer identifier with token IDs; retain library version and tokenizer revision where relevant for reproducibility. Prefer retaining original text when appropriate and permitted by data retention policy.

```json
{"encoding_name":"o200k_base","token_ids":[42,4055,23587,22857,39856,57792,105950]}
```

## 3. Learner-reported comparison results

| Sample | Characters | Whitespace units | o200k_base | cl100k_base |
|---|---:|---:|---:|---:|
| English | 53 | 8 | 9 | 9 |
| German | 57 | 8 | 11 | 16 |
| German compound | 36 | 1 | 7 | 11 |
| JSON | 92 | 10 | 35 | 35 |
| Python | 106 | 10 | 21 | 23 |
| Total | 344 | 37 | 83 | 94 |

These are reported measurements, not independently reproduced. Exact whitespace and text affect results; retain exact fixtures for reproducibility. Overall reduction for these samples: 11/94 = 11.70%. This is not a universal benchmark or a guarantee of savings.

JSON includes braces, double quotation marks, colons, commas, underscores, hyphens and formatting. These contribute to token consumption, but punctuation does not necessarily form separate tokens. `len(text.split())` counts whitespace-separated units, not linguistic words. English had 9/8 = 1.125 tokens per unit; JSON had 35/10 = 3.5 using o200k_base.

## 4. Code review

The learner initialized both tokenizers once, encoded the active sample and counted characters, whitespace units and tokens with `len()`. Correct for exploration. Improvements: use a dictionary and loop instead of commenting/uncommenting samples; label both token counts explicitly; document the word-count convention. No independent execution or production readiness assessment was performed.

## 5. Engineering relevance and progress

Use the model-compatible tokenizer for estimates; choosing a different local tokenizer does not change provider billing. Raw text counts exclude possible request framing and tool overhead. Compare costs using actual model pricing and reported usage where available.

Checkpoint A: comparison and conceptual review completed; exploratory script reviewed. Next: reusable token analysis utility (not implemented yet). Pydantic, edge cases and tests remain pending.
