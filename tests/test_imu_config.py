"""[imu] config type validation: bad TOML values must fail before the I2C bus opens.

Validation runs ahead of the smbus2 import, so these need no hardware or extra.
"""
import math

import pytest

from bruhos.body.imu import MPU6050


@pytest.mark.parametrize("kw", [
    {"fall_deg": math.nan},        # TOML: fall_deg = nan -> fallen would always be False
    {"fall_deg": math.inf},
    {"fall_deg": "55"},            # quoted in TOML -> TypeError only in read()
    {"fall_deg": True},
    {"fall_deg": 0},
    {"fall_deg": 180},
    {"forward_sign": "-1"},        # quoted -> TypeError only in read()
    {"forward_sign": 0},           # silently zeroes pitch / fell_forward
    {"forward_sign": True},
    {"bus": True},                 # bool is an int: would silently open bus 1
    {"bus": "1"},
    {"bus": -1},
    {"address": True},
    {"address": 0x80},             # not a 7-bit I2C address
])
def test_rejects_wrong_typed_imu_config(kw):
    with pytest.raises(ValueError):
        MPU6050(**kw)
