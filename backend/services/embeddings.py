from typing import List
from sentence_transformers import SentenceTransformer
import numpy as np
from loguru import logger

_model = None


def get_model(name: str = "all-MiniLM-L6-v2"):
    global _model
    if _model is None:
        logger.info(f"Loading embedding model {name}")
        _model = SentenceTransformer(name)
    return _model


def embed_texts(texts: List[str]):
    model = get_model()
    # model.encode returns numpy array when convert_to_numpy=True
    vectors = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
    # ensure 2D
    arr = np.array(vectors)
    if arr.ndim == 1:
        arr = arr.reshape(1, -1)
    return arr
