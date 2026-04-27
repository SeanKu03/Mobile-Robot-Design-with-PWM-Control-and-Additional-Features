import smbus2
import time
from gpiozero import Motor

# Motors
left_wheel  = Motor(forward=23, backward=24, enable=12)
right_wheel = Motor(forward=27, backward=22, enable=13)

# IMU (LSM6DS33 on MinIMU-9 v5)
I2C_BUS      = 1
IMU_ADDR     = 0x6B
GYRO_CFG_REG = 0x11
GYRO_Z_REG   = 0x26

# Gyro config: 208 Hz | 2000 dps → 0x5C
GYRO_CONFIG      = 0x5C
GYRO_SENSITIVITY = 0.07   # dps/LSB at 2000 dps range
CALIBRATION_SAMPLES = 100

# PD gains
Kp = 0.02
Kd = 0.01

# Spin deadband
MIN_POWER      = 0.3
LOOP_HZ        = 50
STOP_ERR_DEG   = 2.0
STOP_VEL_DPS   = 5.0

try:
    bus = smbus2.SMBus(I2C_BUS)
except Exception:
    print("Could not open I2C bus — check wiring and raspi-config.")
    exit(1)


def init_gyro():
    """Configure gyro: 208 Hz output rate, 2000 dps full scale."""
    bus.write_byte_data(IMU_ADDR, GYRO_CFG_REG, GYRO_CONFIG)
    time.sleep(0.1)


def read_gyro_z():
    """Return Z-axis rotation rate in degrees per second."""
    data  = bus.read_i2c_block_data(IMU_ADDR, GYRO_Z_REG, 2)
    raw_z = data[0] | (data[1] << 8)
    if raw_z > 32767:
        raw_z -= 65536
    return raw_z * GYRO_SENSITIVITY


def calibrate_gyro():
    """Average CALIBRATION_SAMPLES readings to get a zero-rate offset."""
    print("Calibrating — keep the robot still...")
    offset = sum(read_gyro_z() for _ in range(CALIBRATION_SAMPLES) if not time.sleep(0.01)) / CALIBRATION_SAMPLES
    print("Calibration done.\n")
    return offset


def clamp(value, lo, hi):
    return max(lo, min(value, hi))


def spin(speed):
    """
    Spin in place. Positive = right, negative = left.
    Applies deadband so tracks always have enough power to move.
    """
    speed = clamp(speed, -1.0, 1.0)

    if speed == 0:
        left_wheel.stop()
        right_wheel.stop()
        return

    if 0 < speed < MIN_POWER:
        speed = MIN_POWER
    elif -MIN_POWER < speed < 0:
        speed = -MIN_POWER

    if speed > 0:
        left_wheel.forward(speed=speed)
        right_wheel.backward(speed=speed)
    else:
        left_wheel.backward(speed=abs(speed))
        right_wheel.forward(speed=abs(speed))


def halt():
    left_wheel.stop()
    right_wheel.stop()


def run(target_deg=90.0):
    init_gyro()
    offset = calibrate_gyro()

    angle     = 0.0
    prev_err  = 0.0
    last_time = time.time()

    print(f"Target: {target_deg}°  |  Kp={Kp}  Kd={Kd}\n")

    try:
        while True:
            now = time.time()
            dt  = now - last_time
            if dt < 1.0 / LOOP_HZ:
                continue
            last_time = now

            rate   = read_gyro_z() - offset
            angle += rate * dt

            error      = target_deg - angle
            derivative = (error - prev_err) / dt
            output     = Kp * error + Kd * derivative

            spin(output)
            prev_err = error

            print(f"angle {angle:6.1f}°  |  error {error:6.1f}°  |  output {output:+.3f}")

            if abs(error) < STOP_ERR_DEG and abs(rate) < STOP_VEL_DPS:
                print(f"\nReached target. Final angle: {angle:.1f}°")
                break

    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        halt()


if __name__ == "__main__":
    run(target_deg=90.0)