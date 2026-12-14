import tiktoken

encoding = tiktoken.get_encoding("o200k_base")

text = "The customer has submitted an invoice for processing."

token_ids = encoding.encode(text)

print("Original text:", text)
print("Token IDs:", token_ids)
print("Token count:", len(token_ids))
print("Decoded text:", encoding.decode(token_ids))

for token_id in token_ids:
    token_bytes = encoding.decode_single_token_bytes(token_id)

    print(
        f"ID: {token_id:<8} "
        f"Bytes: {token_bytes!r}"
        f"Bytes: {token_bytes.decode("utf-8")}"
    )