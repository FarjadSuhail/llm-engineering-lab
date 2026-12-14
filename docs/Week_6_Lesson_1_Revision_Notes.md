# Phase 2 — LLM Engineering
## Week 6 · Lesson 1 · Revision notes

### 1. How LLMs generate text

An autoregressive LLM predicts a distribution over possible next tokens using the preceding context. A token is selected, appended to the context, and the process repeats until a stopping condition is reached. The model does not normally generate an entire paragraph in one prediction.

Conceptual pipeline: text → tokenizer → token IDs → embeddings → transformer → logits → next-token selection. Embeddings and transformers have not yet been studied in depth.

### 2. Characters, bytes, tokens and token IDs

| Concept | Meaning |
|---|---|
| Character | In Python `str`, a Unicode code point (not necessarily a whole visible grapheme) |
| Byte | Eight bits; a value from 0 to 255 |
| Token | A unit defined by a tokenizer's vocabulary |
| Token ID | Integer identifying a token in that vocabulary |

UTF-8 converts Unicode text to bytes. A byte-level BPE tokenizer groups byte sequences into tokens using learned merge rules and vocabulary. Token boundaries need not match word or character boundaries.

### 3. Encoding and decoding — visual reference

```text
                  Python UTF-8

  String (str)                         Bytes (bytes)
  "€"          ── .encode("utf-8") ──▶  b'\xe2\x82\xac'
               ◀─ .decode("utf-8") ──

                  Tiktoken

  String (str)                         Token IDs (list[int])
  "The"        ── encoding.encode() ─▶ [976]
               ◀─ encoding.decode() ─

                  Individual token inspection

  Token ID (int)                       Bytes (bytes)
  976 ── encoding.decode_single_token_bytes(976) ──▶ b'The'
                                                        │
                                              .decode("utf-8")
                                                        ▼
                                                    "The" (str)
```

| Input | Desired output | Method |
|---|---|---|
| `str` | `list[int]` | `encoding.encode(text)` |
| `list[int]` | `str` | `encoding.decode(ids)` |
| `int` (token ID) | `bytes` | `encoding.decode_single_token_bytes(id)` |
| `str` | `bytes` | `text.encode("utf-8")` |
| `bytes` | `str` | `raw_bytes.decode("utf-8")` |

### 4. Runnable examples

```python
import tiktoken
encoding = tiktoken.get_encoding("o200k_base")

print(encoding.encode("The"))                  # [976]
print(encoding.decode([976]))                   # The
print(encoding.decode_single_token_bytes(976))  # b'The'
print("€".encode("utf-8"))                      # b'\xe2\x82\xac'
print(b'\xe2\x82\xac'.decode("utf-8"))           # €
```

The `b` prefix denotes a Python bytes object; it is not part of the stored content. `!r` in an f-string requests the object's representation (`repr`). `\xNN` denotes a byte in hexadecimal notation.

```python
raw = b'The'
print(list(raw))  # [84, 104, 101]
print(raw.hex())  # 546865
print(len(raw))   # 3 bytes = 24 bits
```

### 5. UTF-8 examples

| Text | Bytes representation | Byte count |
|---|---|---:|
| A | `b'A'` | 1 |
| ä | `b'\xc3\xa4'` | 2 |
| € | `b'\xe2\x82\xac'` | 3 |
| 😊 | `b'\xf0\x9f\x98\x8a'` | 4 |

### 6. Observed tokenizer experiment

Text: `Die Rechnung beträgt 250 €. 😊`

| Token ID | Bytes | Byte count |
|---:|---|---:|
| 8796 | `b'Die'` | 3 |
| 130520 | `b' Rechnung'` | 9 |
| 102669 | `b' betr\xc3\xa4gt'` | 9 |
| 220 | `b' '` | 1 |
| 6911 | `b'250'` | 3 |
| 123852 | `b' \xe2\x82\xac.'` | 5 |
| 156273 | `b' \xf0\x9f\x98\x8a'` | 5 |

Seven tokens were reported. The byte lengths sum to 35. The displayed sentence contains 29 Unicode code points and 35 UTF-8 bytes, verified using Python.

`b' Rechnung'` contains one space and eight ASCII letters: 9 bytes, 9 characters, 1 token.

`b' \xe2\x82\xac.'` contains a space (1 byte), euro symbol (3 bytes), and period (1 byte): 5 bytes, 3 characters, 1 token.

### 7. Why inspect individual token bytes?

A token may contain only part of a UTF-8 character. This is a hypothetical split, not a measured segmentation of the euro symbol:

```text
€ → E2 82 AC → [E2 82] [AC]
                token A  token B
```

```python
a = b'\xe2\x82'
b = b'\xac'
# a.decode("utf-8") raises UnicodeDecodeError
print((a + b).decode("utf-8"))  # €
```

`decode_single_token_bytes()` preserves exact bytes. `encoding.decode()` joins token bytes and decodes the sequence; its default replacement error handling can produce `�` when decoding incomplete UTF-8. Use it for reconstructing text, and use the single-token bytes method for inspecting exact token contents.

### 8. Industry relevance (introduced, not yet assessed)

Token counts affect context budgets, input cost and gateway routing. Raw text token counts are estimates of API usage because message framing, tools and provider-specific overhead can add tokens. Different tokenizers can produce different counts; the comparison experiment is pending.

### 9. Progress and pending interview practice

Completed: five follow-up conversion questions answered correctly after feedback.

Pending questions:

1. What is the difference between a Python string and a bytes object?
2. Why can decoding an individual token produce a replacement character?
3. For token ID 976 and bytes `b'The'`, how many tokens, bytes, characters and bits are represented?
4. Does an LLM generate a paragraph all at once? Explain.
5. Why might `Kraftfahrzeughaftpflichtversicherung` be one word but several tokens?
6. If two models charge the same per million input tokens but tokenize a document differently, what does that imply for an enterprise gateway?

Next only after review: compare `o200k_base` and `cl100k_base`, then proceed with LLM-001 implementation. No implementation completion is claimed.
