"""Regression: Detection.matches must treat canonically equivalent Unicode as equal."""
from bruhos.schemas.obs import Detection

COMPOSED = "caf\u00e9"      # café, single code point U+00E9
DECOMPOSED = "cafe\u0301"   # café, e + combining acute U+0301


def test_composed_label_matches_decomposed_target():
    assert Detection(label=COMPOSED).matches(DECOMPOSED)


def test_decomposed_label_matches_composed_target():
    assert Detection(label=DECOMPOSED).matches(COMPOSED)


def test_casefold_and_fullwidth_targets_match():
    assert Detection(label="straße").matches("STRASSE")
    assert Detection(label="block", color="red").matches("ｒｅｄ_block")


def test_plain_ascii_matching_unchanged():
    d = Detection(label="block", color="red")
    assert d.matches("red_block") and d.matches("red") and d.matches("block")
    assert not d.matches("blue_block") and not d.matches("")


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"ok {name}")
    print("ok: 4 tests passed")
