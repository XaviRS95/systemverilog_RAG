from tools.databases.qdrant import qdrant
from tools.ollama.ollama import ask_sync_ollama
from config.config import QDRANT_CONFIG
import qdrant_client.models as models
import requests
import uuid


DISTANCE_STRATEGY = models.Distance.COSINE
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

qdrant_client.set_payload(
    collection_name="docs_official",
    payload={
        "references": [],
        "content": "<immediate_assertion_statement> ::= \n      <simple_immediate_assertion_statement>\n    | <deferred_immediate_assertion_statement>\n\n<simple_immediate_assertion_statement> ::= \n      'assert' <statement_or_null>\n    | 'assume' <statement_or_null>\n    | 'cover'  <statement_or_null>\n\n<deferred_immediate_assertion_statement> ::= \n      'assert' '#' '0' <statement_or_null>\n    | 'assert' 'final' <statement_or_null>\n    | 'assume' '#' '0' <statement_or_null>\n    | 'assume' 'final' <statement_or_null>\n    | 'cover'  '#' '0' <statement_or_null>\n    | 'cover'  'final' <statement_or_null>    \n\n<statement_or_null> ::= \n      <statement>\n    | ';'\n\n<statement> ::= \n      <blocking_assignment>\n    | <nonblocking_assignment>\n    | <procedural_timing_control_statement>\n    | <conditional_statement>\n    | <case_statement>\n    | <loop_statement>\n    | <jump_statement>\n    | <seq_block>\n    | <par_block>\n    | <disable_statement>\n    | <event_trigger>\n    | <wait_statement>\n    | <procedural_assertion_statement>\n    | <procedural_continuous_assignment>\n    | <procedural_force_release_statement>\n    | <system_task_enable>\n    | <task_enable>\n    | <let_statement>\n    | <assertion_action_block>\n\n<assertion_action_block> ::= \n      'begin' <statement_or_null> [ 'else' <statement_or_null> ] 'end'\n    | <statement_or_null> [ 'else' <statement_or_null> ]"
    },
    points=models.Filter(
        must=[
            models.FieldCondition(
                key="task_id",
                match=models.MatchValue(value="SV_IMM_02"),
            ),
        ],
    ),
)