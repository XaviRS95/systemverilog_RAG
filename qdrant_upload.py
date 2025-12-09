from tools.databases.qdrant import qdrant
from tools.ollama.ollama import ask_sync_ollama
from config.config import QDRANT_CONFIG
from qdrant_client.models import VectorParams, Distance, PointStruct
import requests
import uuid
import os

DISTANCE_STRATEGY = Distance.COSINE
EMBEDDING_MODEL_OUTPUT_SIZE = 1024
QDRANT_IP = 'localhost'
QDRANT_PORT = 6333

OLLAMA_EMBED_URL = "http://localhost:11434/api/embeddings"
EMBEDDING_MODEL_NAME = 'mxbai-embed-large' #CONSIDER USING CODEBERT, https://arxiv.org/pdf/2002.08155 MIGHT BE USEFUL FOR NL-PL applications such as natural language code search, code documentation generation
READER_MODEL_NAME = "deepseek-coder-v2:lite"
TKNS_PER_CHUNK_SIZE = 1024 # We choose a chunk size adapted to our model (again, recommended to try different models and # of tkns per chunk)
DATA_PATH = 'data/'

# 📡 Connect to Qdrant
qdrant_client = qdrant.CLIENT

#qdrant_client.delete_collection(collection_name='verification ')

#collections = ['docs_official', 'code_snippets', 'verification', 'debug_reports', 'best_practices', 'workflows', 'faq']

#for collection in collections:
#    # 🧱 Create collection (or reset)
#    if not qdrant_client.collection_exists(collection):
#        qdrant_client.create_collection(
#            collection_name=collection,
#            vectors_config=VectorParams(
#                size=EMBEDDING_MODEL_OUTPUT_SIZE,
#                distance=Distance.COSINE,
#            )
#        )

import json
import glob

print(qdrant_client.get_collections())

# # Collect all json files in the directory
json_files = glob.glob(f"assertions/*.json")
points= [] #Auxiliar function to upload all the documents in 1 go.

def get_embedding(text: str):
    response = requests.post(
        OLLAMA_EMBED_URL,
        json={"model": EMBEDDING_MODEL_NAME, "prompt": text}
    )
    response.raise_for_status()
    return response.json()["embedding"]

for file in json_files:
    with open(file, "r", encoding="utf-8") as f:
        data = json.load(f)
        for chunk in data:
            embedded_text = get_embedding(chunk['description'])
            points.append(PointStruct(
                id=str(uuid.uuid4()),
                vector=embedded_text,
                payload=chunk['metadata']
            ))

        qdrant_client.upsert(collection_name='docs_official', points=points)