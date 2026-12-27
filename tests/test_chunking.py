from scripts.import_kb import split_into_chunks


def test_long_paragraph_is_split_with_overlap() -> None:
    text = "Passwort-Reset " * 80

    chunks = split_into_chunks(text)

    assert [len(chunk) for chunk in chunks] == [794, 494]
