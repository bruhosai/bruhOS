import pytest

from bruhos.body.imu import MPU6050


@pytest.mark.parametrize("bus", [-1, 1.5, "1", True, None])
def test_imu_rejects_a_bus_i2c_cannot_use(bus):
    # Validation runs before smbus2 is imported/opened, so no hardware is needed.
    with pytest.raises(ValueError, match="imu bus"):
        MPU6050(bus=bus)


@pytest.mark.parametrize("address", [0, 0x02, 0x78, 999, -1, 104.0, "0x68", True, None])
def test_imu_rejects_an_address_outside_the_7bit_range(address):
    with pytest.raises(ValueError, match="imu address"):
        MPU6050(address=address)
