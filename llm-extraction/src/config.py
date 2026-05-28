import os

try:
    from dotenv import load_dotenv
except ModuleNotFoundError:
    def load_dotenv() -> None:
        return None

load_dotenv()

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")
LLM_TIMEOUT_SECONDS = int(os.getenv("LLM_TIMEOUT_SECONDS", "60"))
LLM_MAX_RETRIES = int(os.getenv("LLM_MAX_RETRIES", "3"))

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
RAW_DATA_DIR = os.path.join(BASE_DIR, "data", "raw")
SCRAPED_DATA_DIR = os.path.join(RAW_DATA_DIR, "scraped")
PROCESSED_DATA_DIR = os.path.join(BASE_DIR, "data", "processed")
LOG_DIR = os.path.join(BASE_DIR, "data", "logs")
GOLDEN_DATA_DIR = os.path.join(BASE_DIR, "data", "golden")
EVAL_DATA_DIR = os.path.join(BASE_DIR, "data", "eval")
SYNTHETIC_DATA_DIR = os.path.join(BASE_DIR, "data", "synthetic")

ENABLE_SEMANTIC_INDEXING = os.getenv("ENABLE_SEMANTIC_INDEXING", "false").lower() in {
    "1",
    "true",
    "yes",
}
VOYAGE_API_KEY = os.getenv("VOYAGE_API_KEY", "")
VOYAGE_EMBED_MODEL = os.getenv("VOYAGE_EMBED_MODEL", "voyage-3-lite")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY", "")
PINECONE_HOST = os.getenv("PINECONE_HOST", "")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "")
PINECONE_NAMESPACE = os.getenv("PINECONE_NAMESPACE", "legal-dockets")

PACER_AUTH_TOKEN = os.getenv("PACER_AUTH_TOKEN", "")
PACER_SESSION_COOKIE = os.getenv("PACER_SESSION_COOKIE", "")
PACER_OAUTH_TOKEN_ENDPOINT = os.getenv("PACER_OAUTH_TOKEN_ENDPOINT", "")
PACER_OAUTH_CLIENT_ID = os.getenv("PACER_OAUTH_CLIENT_ID", "")
PACER_OAUTH_CLIENT_SECRET = os.getenv("PACER_OAUTH_CLIENT_SECRET", "")
PACER_OAUTH_SCOPE = os.getenv("PACER_OAUTH_SCOPE", "")
PACER_LOGIN_ENDPOINT = os.getenv("PACER_LOGIN_ENDPOINT", "")
PACER_USERNAME = os.getenv("PACER_USERNAME", "")
PACER_PASSWORD = os.getenv("PACER_PASSWORD", "")
PACER_SESSION_COOKIE_NAME = os.getenv("PACER_SESSION_COOKIE_NAME", "PACER_SESSION")

NYSCEF_AUTH_TOKEN = os.getenv("NYSCEF_AUTH_TOKEN", "")
NYSCEF_SESSION_COOKIE = os.getenv("NYSCEF_SESSION_COOKIE", "")
NYSCEF_OAUTH_TOKEN_ENDPOINT = os.getenv("NYSCEF_OAUTH_TOKEN_ENDPOINT", "")
NYSCEF_OAUTH_CLIENT_ID = os.getenv("NYSCEF_OAUTH_CLIENT_ID", "")
NYSCEF_OAUTH_CLIENT_SECRET = os.getenv("NYSCEF_OAUTH_CLIENT_SECRET", "")
NYSCEF_OAUTH_SCOPE = os.getenv("NYSCEF_OAUTH_SCOPE", "")
NYSCEF_LOGIN_ENDPOINT = os.getenv("NYSCEF_LOGIN_ENDPOINT", "")
NYSCEF_USERNAME = os.getenv("NYSCEF_USERNAME", "")
NYSCEF_PASSWORD = os.getenv("NYSCEF_PASSWORD", "")
NYSCEF_SESSION_COOKIE_NAME = os.getenv("NYSCEF_SESSION_COOKIE_NAME", "NYSCEF_SESSION")
