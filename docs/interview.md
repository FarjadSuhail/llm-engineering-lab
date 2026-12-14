# Week 6 --- Lesson 1: Interview preparation

Phase 2 --- LLM Engineering \| Checkpoint A

## 1. What is the difference between a Python string and a bytes object?

**Interview answer:** A Python `str` is an immutable sequence of Unicode
code points representing text. A `bytes` object is an immutable sequence
of integers from 0 to 255 representing binary data. UTF-8 encoding
converts text into bytes; decoding converts valid UTF-8 bytes back into
text. Bytes may also represent non-text data, such as images.

``` python
text = "€"
raw = text.encode("utf-8")
assert len(text) == 1
assert len(raw) == 3
assert raw == b'\xe2\x82\xac'
assert raw.decode("utf-8") == text
```

## 2. Why might decoding a single LLM token produce a replacement character?

**Interview answer:** Token boundaries do not necessarily align with
Unicode character boundaries. A UTF-8 character can span multiple
tokens. Decoding an incomplete byte sequence with replacement error
handling produces a replacement character (`�`); strict decoding raises
`UnicodeDecodeError`. Retrieve exact token bytes and combine them before
decoding, or decode the full token sequence together.

Illustrative split (not a measured tokenizer result):

``` text
Euro symbol: E2 82 AC
Token A:     E2 82
Token B:           AC

Decode independently (replace): � + �
Combine bytes then decode:       €
```

### How to detect invalid or incomplete UTF-8

``` python
raw = b'\xe2\x82'
try:
    print(raw.decode("utf-8", errors="strict"))
except UnicodeDecodeError as error:
    print(error.reason)  # unexpected end of data

assert (raw + b'\xac').decode("utf-8") == "€"
```

  Error mode   Behaviour
  ------------ ---------------------------------------------
  `strict`     Raises UnicodeDecodeError for invalid UTF-8
  `replace`    Inserts replacement characters
  `ignore`     Discards invalid bytes

Python `bytes.decode()` defaults to strict; `tiktoken`
`encoding.decode()` defaults to replace. Avoid silently losing bytes
during debugging.

``` python
import tiktoken
encoding = tiktoken.get_encoding("o200k_base")
original_text = "Die Rechnung beträgt 250 €. 😊"
ids = encoding.encode(original_text)

for token_id in ids:
    raw = encoding.decode_single_token_bytes(token_id)
    try:
        print(token_id, raw.decode("utf-8", errors="strict"))
    except UnicodeDecodeError as error:
        print(token_id, raw, error.reason)

text = encoding.decode(ids, errors="strict")
joined = b"".join(encoding.decode_single_token_bytes(i) for i in ids)
assert joined.decode("utf-8", errors="strict") == original_text
assert text == original_text
```

A failed standalone decode does not prove a token is corrupt: it may be
a valid fragment of a character. A successful strict decode proves UTF-8
validity, not semantic correctness or equality to the intended text.
Compare with the original if available. For incremental raw-byte
streams, use an incremental UTF-8 decoder or buffer incomplete
sequences; do not independently decode arbitrary fragments.

## 3. Given token ID 976 and b'The', how many tokens, characters, bytes and bits?

**Interview answer:** One token, three Unicode code points, three UTF-8
bytes and 24 bits of byte payload. The tokenizer maps the entire byte
sequence to one token ID; each ASCII character requires one byte and
each byte contains eight bits. The 24 bits refer to the text bytes, not
the storage size of the Python object or token ID.

## 4. Does an LLM generate a paragraph at once?

**Interview answer:** A typical autoregressive LLM predicts a
distribution over its vocabulary, selects a next token according to its
decoding strategy, appends that token to the context and repeats until a
stopping condition. Streaming is separate: it delivers generated output
incrementally to the client. Generation remains autoregressive even when
streaming is disabled; streaming chunks need not correspond to
individual tokens.

``` text
The customer -> The customer has -> The customer has submitted -> ...
```

## 5. Why can Kraftfahrzeughaftpflichtversicherung be one word but many tokens?

**Interview answer:** Tokenization uses a vocabulary and algorithm to
produce variable-length units. A long compound may be split into several
subword tokens even though it is one linguistic word. Tokenizers do not
split at fixed three- or four-character intervals. Character length
alone cannot determine token count; measure using the relevant
tokenizer.

``` python
count = len(encoding.encode("Kraftfahrzeughaftpflichtversicherung"))
```

## 6. Why do model-specific token counts matter for an enterprise gateway?

**Interview answer:** At the same input price of \$2 per million tokens,
Model A (10,000 tokens) costs \$0.02 and Model B (15,000 tokens) costs
\$0.03. A gateway uses the model-compatible tokenizer to estimate costs,
enforce budgets, check context limits and inform routing. Changing the
local tokenizer does not change provider billing. Consider quality,
latency and security alongside cost.

``` text
Input cost = input tokens / 1,000,000 × price per million
A: 10,000 / 1,000,000 × $2 = $0.02
B: 15,000 / 1,000,000 × $2 = $0.03
```

These are hypothetical input-only costs. Actual API usage can include
message framing, system instructions, tool schemas and output tokens.
Reconcile estimates against provider-reported usage.

## Quick reference: five conversion methods

``` text
Python UTF-8:
str       -- .encode("utf-8") --> bytes
str       <-- .decode("utf-8") -- bytes

Tiktoken:
str       -- encoding.encode() --> list[int]
str       <-- encoding.decode() -- list[int]

Individual token inspection:
int       -- encoding.decode_single_token_bytes() --> bytes
```

  Input         Output        Method
  ------------- ------------- ----------------------------------------
  str           list\[int\]   encoding.encode(text)
  list\[int\]   str           encoding.decode(ids)
  int           bytes         encoding.decode_single_token_bytes(id)
  str           bytes         text.encode("utf-8")
  bytes         str           raw.decode("utf-8")

Choose the method by identifying the input and desired output types. The
`b` prefix is Python notation for bytes, not part of the content.
Leading spaces count as bytes. Token IDs are vocabulary-specific.

## Progress

All six interview questions reviewed. Next practical activity: compare
`o200k_base` and `cl100k_base` on the same text. No comparison results
have been measured yet in this lesson.
