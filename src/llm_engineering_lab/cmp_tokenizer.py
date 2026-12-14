import tiktoken

# text = "Kraftfahrzeughaftpflichtversicherung"


# encoding_a = tiktoken.get_encoding("o200k_base")
# encoding_b = tiktoken.get_encoding("cl100k_base")

# print(encoding_a.decode([4055]))
# print(encoding_b.decode([4055]))

# for name in ["o200k_base", "cl100k_base"]:
#     encoding = tiktoken.get_encoding(name)
#     token_ids = encoding.encode(text)

#     print("\nEncoding:", name)
#     print("Character count:", len(text))
#     print("Token IDs:", token_ids)
#     print("Token count:", len(token_ids))

#     for token_id in token_ids:
#         raw_bytes = encoding.decode_single_token_bytes(token_id)
#         print(f"ID: {token_id:<8} Bytes: {raw_bytes!r}")

# print("****")
encoding_a = tiktoken.get_encoding("o200k_base")
encoding_b = tiktoken.get_encoding("cl100k_base")

# print(encoding_a.decode([4055]))
# print(encoding_b.decode([4055]))


print("-----")
text = "Kraftfahrzeughaftpflichtversicherung"

token_ids = encoding_a.encode(text)

result = encoding_b.decode(token_ids)

print(result)