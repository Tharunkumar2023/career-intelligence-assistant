from ..services.chunker import chunk_text


def test_chunk_sizes_and_overlap():
    # create text length ~1200
    text = "A" * 1200
    chunks = chunk_text(text, chunk_size=500, overlap=100)
    # expected chunk starts: 0, 400, 800
    assert len(chunks) == 3
    assert chunks[0]["start"] == 0
    assert chunks[1]["start"] == 400
    assert chunks[2]["start"] == 800
    # sizes
    assert len(chunks[0]["text"]) == 500
    assert len(chunks[1]["text"]) == 500
    # last chunk may be shorter
    assert len(chunks[2]["text"]) <= 500
