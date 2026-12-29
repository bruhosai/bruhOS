"""Regression tests for skill whitelist validate() rejecting bool-for-number and None/non-str-for-str."""

from bruhos.schemas import SkillCall
from bruhos.skills.registry import SkillError, validate


def _assert_raises_skill_error(call: SkillCall) -> None:
    try:
        res = validate(call)
    except SkillError:
        return
    raise AssertionError(f"Expected SkillError for {call!r}, got {res!r}")


def test_validate_rejects_bool_for_numeric_args():
    _assert_raises_skill_error(SkillCall("follow_line", {"steps": True}))
    _assert_raises_skill_error(SkillCall("follow_line", {"steps": False}))
    _assert_raises_skill_error(SkillCall("walk_toward", {"target": "red_block", "stop_distance_m": False}))
    _assert_raises_skill_error(SkillCall("walk_toward", {"target": "red_block", "stop_distance_m": True}))


def test_validate_rejects_none_and_non_str_for_str_args():
    _assert_raises_skill_error(SkillCall("walk_toward", {"target": None}))
    _assert_raises_skill_error(SkillCall("walk_toward", {"target": ["red_block"]}))
    _assert_raises_skill_error(SkillCall("detect", {"target": None}))


def test_validate_rejects_non_finite_and_fractional_numbers():
    _assert_raises_skill_error(SkillCall("walk_toward", {"target": "red_block", "stop_distance_m": float("nan")}))
    _assert_raises_skill_error(SkillCall("walk_toward", {"target": "red_block", "stop_distance_m": float("inf")}))
    _assert_raises_skill_error(SkillCall("follow_line", {"steps": float("nan")}))
    _assert_raises_skill_error(SkillCall("follow_line", {"steps": float("inf")}))
    # int() would silently truncate 2.9 to 2; a fractional float for an
    # int arg must raise instead of changing the call's meaning.
    _assert_raises_skill_error(SkillCall("follow_line", {"steps": 2.9}))
    c = validate(SkillCall("follow_line", {"steps": 3.0}))
    assert c.args == {"steps": 3}


def test_validate_accepts_valid_args():
    c1 = validate(SkillCall("walk_toward", {"target": "red_block", "stop_distance_m": 0.2}))
    assert c1.args == {"target": "red_block", "stop_distance_m": 0.2}
    c2 = validate(SkillCall("follow_line", {"steps": 5}))
    assert c2.args == {"steps": 5}
    c3 = validate(SkillCall("follow_line", {"steps": "5"}))
    assert c3.args == {"steps": 5}


if __name__ == "__main__":
    test_validate_rejects_bool_for_numeric_args()
    test_validate_rejects_none_and_non_str_for_str_args()
    test_validate_accepts_valid_args()
    print("B2_TEST_PASS")
