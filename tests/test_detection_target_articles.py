from bruhos.schemas import Detection, Observation


def test_matches_accepts_articles_and_space_separated_targets():
    red_block = Detection(label="block", color="red")
    assert red_block.matches("red_block")
    assert red_block.matches("the_red_one")
    assert red_block.matches("a_red_block")
    assert red_block.matches("red block")
    assert red_block.matches("a red block")
    assert red_block.matches("an red-block")
    assert not red_block.matches("a blue block")
    assert not red_block.matches("a")


def test_find_resolves_space_separated_target():
    obs = Observation(t=0.0, frame=1, objects=[Detection(label="block", color="red")])
    assert obs.find("a red block") is not None
