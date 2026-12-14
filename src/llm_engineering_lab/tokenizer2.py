import tiktoken

encoding = tiktoken.get_encoding("o200k_base")

text = "Die Rechnung beträgt 250 €. 😊"

token_ids = encoding.encode(text)

print("Original text:", text)
print("Character count:", len(text))
print("Byte count:", len(text.encode("utf-8")))
print("Token count:", len(token_ids))

for token_id in token_ids:
    raw_bytes = encoding.decode_single_token_bytes(token_id)

    print(
        f"ID: {token_id:<8} "
        f"Bytes: {raw_bytes!r:<25} "
        f"Byte count: {len(raw_bytes):<4} "
        f"Decoded: {encoding.decode([token_id])!r}"
    )