# test_embedding.py
from openai import AzureOpenAI
import os
from dotenv import load_dotenv
load_dotenv()

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version="2024-05-01-preview",
)

response = client.embeddings.create(
    input="test embedding",
    model=os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT"),
)
print("✅ Embedding works! Dimensions:", len(response.data[0].embedding))