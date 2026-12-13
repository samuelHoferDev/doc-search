from extraction import extract_text, chunk_text


def test_extract_text(uploaded_test_file):
    text = extract_text(uploaded_test_file)
    assert "Nordwind" in text
    assert "Katharina Voss" in text


def test_chunk_text_word_count():
    text = "eins zwei drei vier fünf sechs"
    chunks = chunk_text(text, chunk_size=3)
    assert len(chunks) == 2
    assert chunks[0] == "eins zwei drei"
    assert chunks[1] == "vier fünf sechs"


def test_chunk_text_with_real_document(uploaded_test_file):
    text = extract_text(uploaded_test_file)
    chunks = chunk_text(text, chunk_size=100)
    assert len(chunks) == 5          # 412 words and chunk_size=100
    assert "Nordwind" in chunks[0]