def test_retrieve_chunks_monkeypatch(monkeypatch):
    # Fake collection that returns predictable results
    class FakeCollection:
        def query(self, query_texts, n_results):
            return {
                "ids": [["0", "1"]],
                "documents": [["doc0", "doc1"]],
                "metadatas": [[{"start": 0}, {"start": 100}]],
                "distances": [[0.1, 0.2]],
            }

    class FakeClient:
        def __init__(self, *args, **kwargs):
            pass

        def get_collection(self, name):
            return FakeCollection()

    # monkeypatch chromadb module in retriever
    import types
    fake_chroma = types.SimpleNamespace(Client=lambda *args, **kwargs: FakeClient())

    import importlib
    retriever = importlib.import_module("..services.retriever", package="backend.tests")
    monkeypatch.setattr(retriever, "chromadb", fake_chroma)

    results = retriever.retrieve_chunks("file123", "query text", top_k=2)
    assert len(results) == 2
    assert results[0]["document"] == "doc0"
