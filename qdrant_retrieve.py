from tools.databases.qdrant import qdrant
from tools.ollama.ollama import ask_sync_ollama
from config.config import QDRANT_CONFIG
from qdrant_client.models import VectorParams, Distance, PointStruct
import requests
import uuid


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

def get_embedding(text: str):
    response = requests.post(
        OLLAMA_EMBED_URL,
        json={"model": EMBEDDING_MODEL_NAME, "prompt": text}
    )
    response.raise_for_status()
    return response.json()["embedding"]

query = "Explain what immediate assertions are and retrieve their basic syntax"
vector = get_embedding(query)

response = qdrant_client.query_points(
    collection_name='docs_official',
    query=vector,
    limit=5
)
print(query)
response_points = response.points
for point in response_points:
    print(point)
    #print(f'\t{point.payload}')