from src.standard.translators import _split_text


def test_long_run_on_sentence_is_split():
    long_text = "This is a very long run-on sentence without any periods " * 200
    chunks = _split_text(long_text, max_len=4500)
    assert len(chunks) > 1
    assert all(len(chunk) <= 4500 for chunk in chunks)
    assert " ".join(chunks).split() == long_text.split()


def test_mixed_short_and_long_text():
    text = "Hello world. " + "word " * 1000
    chunks = _split_text(text, max_len=4500)
    assert all(len(chunk) <= 4500 for chunk in chunks)
    assert " ".join(chunks).split() == text.split()


def test_normal_text_is_unchanged():
    assert _split_text("Hello world. This is a test.") == [
        "Hello world. This is a test."
    ]


def test_short_text():
    assert _split_text("Hi") == ["Hi"]


def test_empty_text():
    assert _split_text("") == [""]


def test_single_long_word_is_cut():
    word = "a" * 5000
    chunks = _split_text(word, max_len=4500)
    assert all(len(chunk) <= 4500 for chunk in chunks)
    assert "".join(chunks) == word


def test_leading_dot_stays_together():
    assert _split_text(". Hello world") == [". Hello world"]