# Week 6 — Lesson 1: Additional interview questions

Supplement to interview.md; covers the subsequent tokenizer comparison only.

## 1. Why can two tokenizers produce different counts for the same text?

They use different vocabularies and tokenization rules, so they can select different variable-length token sequences. In our measured German compound example, o200k_base produced seven tokens and cl100k_base eleven. This does not establish that one always uses fewer tokens.

## 2. Are token IDs universal? What happens with the wrong decoder?

No. IDs are vocabulary-specific. ID 4055 decoded to `raft` in o200k_base and `pha` in cl100k_base. An incompatible decoder may silently produce incorrect text or raise an exception if the ID is absent. We observed a KeyError for 105950. Valid UTF-8 alone does not establish semantic correctness.

## 3. How would you convert IDs between tokenizers?

Decode the full valid text sequence using the source tokenizer, preferably with strict error handling, then encode the resulting text with the target tokenizer. This is retokenization. Do not pass source IDs directly to the target decoder.

## 4. What metadata would you store with token IDs?

Store the tokenizer identifier, such as `o200k_base`, and relevant library version or tokenizer revision for reproducibility. This preserves the mapping needed to interpret IDs. Retain original text when appropriate and allowed.

## 5. Why can JSON consume more tokens than English with a similar word count?

JSON contains structural syntax, identifiers, punctuation and formatting in addition to content. These contribute to tokens without necessarily increasing whitespace-separated word counts. Tokenizers may group punctuation together; there is no one-punctuation-one-token rule. Our samples had 35 JSON tokens versus nine English tokens in o200k_base.

## 6. How would you improve the exploratory comparison script?

Initialize tokenizer objects once, keep named samples in a dictionary, iterate over them, label counts with encoding names and document the whitespace-based word-count definition. Preserve exact inputs to make comparisons reproducible. The current script is adequate for exploration but manually selects samples and is not yet a reusable production utility.

## 7. Can a small comparison establish that one tokenizer is always cheaper?

No. The five reported samples used 83 versus 94 tokens, an 11.70% reduction relative to cl100k_base. Actual costs depend on model pricing, request overhead, output usage and provider accounting. Use representative datasets and actual usage to validate estimates.

Questions 1–5 reflect the discussion; 6–7 are additional practice based on the code review and measured results, not separately assessed yet.
