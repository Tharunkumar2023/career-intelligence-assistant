from pathlib import Path
import shutil
import logging
import traceback

try:
    import chromadb
except Exception:
    chromadb = None

logger = logging.getLogger(__name__)

BACKEND_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CHROMA_DIR = BACKEND_ROOT / "data" / "chroma"


def _is_legacy_chroma_error(exc: Exception) -> bool:
    message = str(exc).lower()
    return "deprecated configuration" in message or "migration" in message


def _cleanup_chroma_dir(path: Path) -> None:
    if path.exists():
        logger.warning("Removing legacy Chroma persistence directory: %s", path)
        try:
            shutil.rmtree(path, ignore_errors=True)
        except Exception:
            logger.exception("Error while removing legacy Chroma directory: %s", path)
    path.mkdir(parents=True, exist_ok=True)


def get_chroma_client(persist_dir: Path | str | None = None):
    if chromadb is None:
        raise RuntimeError("chromadb not installed")

    path = Path(persist_dir or DEFAULT_CHROMA_DIR)
    _cleanup_path = False

    for attempt in range(2):
        logger.info("get_chroma_client: attempt=%s persist_dir=%s", attempt, path)
        try:
            if attempt == 1:
                _cleanup_chroma_dir(path)
            client = chromadb.PersistentClient(str(path))
            try:
                # quick sanity check
                client.list_collections()
            except Exception:
                logger.debug("PersistentClient created but list_collections failed on %s", path)
            logger.info("PersistentClient created for %s", path)
            return client
        except Exception as exc:
            tb = traceback.format_exc()
            logger.exception("Error creating PersistentClient (attempt=%s) for %s: %s", attempt, path, exc)
            # if this looks like the legacy migration/deprecation error, try cleanup once
            if _is_legacy_chroma_error(exc) and attempt == 0:
                logger.warning("Detected legacy Chroma persistence at %s. Will reset and retry.", path)
                continue
            raise
