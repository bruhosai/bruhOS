import math

import pytest

from bruhos.schemas import Imu, LineReading


@pytest.mark.parametrize("fell_forward", [True, False])
def test_imu_rejects_fall_direction_when_upright(fell_forward: bool) -> None:
    with pytest.raises(ValueError, match="fell_forward must be None"):
        Imu(fallen=False, fell_forward=fell_forward)


def test_imu_accepts_unknown_direction_when_fallen() -> None:
    assert Imu(fallen=True, fell_forward=None).fallen
    assert Imu(fallen=True, fell_forward=True).fell_forward
    assert not Imu().fallen


@pytest.mark.parametrize("offset", [-1.1, 1.1, math.nan, math.inf, -math.inf])
def test_line_reading_rejects_out_of_range_offset(offset: float) -> None:
    with pytest.raises(ValueError, match="line offset"):
        LineReading(visible=True, offset=offset)


@pytest.mark.parametrize("offset", [-1.0, 0.0, 1.0])
def test_line_reading_accepts_documented_range(offset: float) -> None:
    assert LineReading(visible=True, offset=offset).offset == offset
