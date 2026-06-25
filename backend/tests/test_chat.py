from ..services import generator


def test_generate_answer_simple():
    retrieved = [
        {"id": "0", "document": "This role requires Python and Docker.", "distance": 0.1},
        {"id": "1", "document": "Experience with AWS is a plus.", "distance": 0.2},
    ]
    out = generator.generate_answer("How do I prepare?", retrieved)
    assert "Python" in out["answer"] or "prepare" in out["answer"].lower()
    assert isinstance(out["sources"], list)
