from wot.numbers import to_int


def test_words_and_digits():
    assert to_int("three") == 3
    assert to_int("Ten") == 10
    assert to_int("22") == 22
    assert to_int("05") == 5
    assert to_int("a") is None
    assert to_int("nineteen") == 19
