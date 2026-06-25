import numpy as np


def test_embed_texts_monkeypatch(monkeypatch):
    # create a fake model with encode
    class FakeModel:
        def encode(self, texts, show_progress_bar=False, convert_to_numpy=True):
            # return zeros vectors of dim 384
            return np.zeros((len(texts), 384))

    from ..services import embeddings

    monkeypatch.setattr(embeddings, "get_model", lambda name=None: FakeModel())

    texts = ["hello world", "test"]
    vecs = embeddings.embed_texts(texts)
    assert vecs.shape == (2, 384)
