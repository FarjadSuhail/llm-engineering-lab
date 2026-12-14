import tiktoken

encoding_o200k = tiktoken.get_encoding("o200k_base")
encoding_cl100k = tiktoken.get_encoding("cl100k_base")

# text = "The customer has submitted an invoice for processing."
# text = "Der Kunde hat eine Rechnung zur Verarbeitung eingereicht."
# text = "Kraftfahrzeughaftpflichtversicherung"
# text = """{
#   "invoice_id": "INV-001",
#   "currency": "EUR",
#   "total": 249.99,
#   "status": "pending"
# }"""

text =  """async def process_invoice(invoice_id: str):
    result = await fetch_invoice(invoice_id)
    return result"""
    
token_ids = encoding_o200k.encode(text)

token_ids_cl100k = encoding_cl100k.encode(text)

print("Character count:", len(text))
print("Word count:", len(text.split()))
print("Token count:", len(token_ids))
print("Token count cl100k:", len(token_ids_cl100k))
