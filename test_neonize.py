from neonize.client import NewClient
client = NewClient("test.db")
print("has send_document:", hasattr(client, "send_document"))
print("has build_document_message:", hasattr(client, "build_document_message"))
