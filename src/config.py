"""Central configuration. Change values here and nowhere else."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

# Paths
RAW_DIR = ROOT / "data" / "raw"
CHROMA_DIR = ROOT / "chroma_db"
COLLECTION_NAME = "tunisia_tourism"

# Reorder text blocks by position on the page. Keep False unless a PDF comes out in the wrong order.
SORT_TEXT_BLOCKS = False
# Embeddings (multilingual, 384 dimensions, 512-token limit)
EMBED_MODEL = "intfloat/multilingual-e5-small"

# Chunking (unit: characters)
CHUNK_SIZE = 700
CHUNK_OVERLAP = 100
MIN_CHUNK_CHARS = 60

# Retrieval
TOP_K = 4
# Minimum cosine similarity of the best chunk. Calibrate it with scripts/calibrate.py.
MIN_SCORE = 0.845

# Generation (Groq). The key is read from the .env file, never written in the code.
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
TEMPERATURE = 0.1
MAX_TOKENS = 1500  # les modèles à raisonnement dépensent une partie de ce budget avant de répondre

# Missing-answer handling
NO_INFO_MARKER = "INSUFFICIENT_INFO"
NO_INFO_MESSAGE = (
    "Information insuffisante dans le corpus pour répondre à cette question. "
    "/ Not enough information in the corpus to answer this question."
)
# Original address of each document, shown as a link under the answer. Fill in the real URLs.
# A file left empty is shown as plain text.
SOURCE_URLS = {
    "djerba_en.pdf": "https://en.wikivoyage.org/wiki/Djerba",
    "sousse_fr.pdf": "https://fr.wikivoyage.org/wiki/Sousse",
    "tozeur_en.pdf": "https://en.wikivoyage.org/wiki/Tozeur",
    "gastronomie_tunisienne_fr.pdf": "https://www.discovertunisia.com/sites/default/files/gastronomie_tunisie.pdf",
    "brochure_generale_fr.pdf": "https://brochures.discovertunisia.com/Catalogue_ontt_brochure_generale/img/catalogue-brochure_generale.pdf",
}
ENABLE_WEB_FALLBACK = True
WEB_MAX_RESULTS = 5
PLACE_FILTER = True