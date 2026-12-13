from embeddings import embed


def test_embed_returns_list_of_floats():
    vector = embed("Das ist ein Testsatz.")
    assert isinstance(vector, list)
    assert all(isinstance(x, float) for x in vector)


def test_embed_has_consistent_length():
    v1 = embed("Kurzer Text.")
    v2 = embed("Ein anderer, deutlich längerer Beispieltext zum Testen.")
    assert len(v1) == len(v2)        # every embedding has a fixed dimension
    assert len(v1) == 384            # for all-MiniLM-L6-v2 thats 384


def test_similar_texts_have_similar_embeddings():
    """A rough semantic check: 'Urlaub' and 'Ferien' should be closer
    to each other than 'Urlaub' and 'Kartoffelsuppe'. Euclidean
    distance as a simple measure of similarity."""
    def distance(a, b):
        return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5

    urlaub = embed("Ich nehme im Sommer Urlaub.")
    ferien = embed("Ich mache im Sommer Ferien.")
    suppe = embed("Ich koche eine Kartoffelsuppe.")

    assert distance(urlaub, ferien) < distance(urlaub, suppe)