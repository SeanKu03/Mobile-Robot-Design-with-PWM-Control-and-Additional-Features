from gpiozero import Motor
from time import sleep

# Motor setup (L298N driver)
left_wheel  = Motor(forward=23, backward=24, enable=12)
right_wheel = Motor(forward=27, backward=22, enable=13)

SLOW  = 0.6
FAST  = 0.9
PAUSE = 1.5
RUN   = 3.0


def both(action, speed=None):
    """Apply the same action to both wheels simultaneously."""
    if speed is not None:
        action(left_wheel, speed)
        action(right_wheel, speed)
    else:
        action(left_wheel)
        action(right_wheel)


def drive_forward(speed):
    left_wheel.forward(speed=speed)
    right_wheel.forward(speed=speed)


def drive_backward(speed):
    left_wheel.backward(speed=speed)
    right_wheel.backward(speed=speed)


def halt():
    left_wheel.stop()
    right_wheel.stop()


def torque_diagnostic():
    print("=== L298N Torque & Friction Diagnostic ===\n")

    print("[1/5] Forward — 60% speed (initial torque)")
    drive_forward(SLOW)
    sleep(RUN)

    print("[2/5] Forward — 90% speed (peak torque)")
    drive_forward(FAST)
    sleep(RUN)

    print("[3/5] Full stop")
    halt()
    sleep(PAUSE)

    print("[4/5] Reverse — 60% speed (overcoming static friction)")
    drive_backward(SLOW)
    sleep(RUN)

    print("[5/5] Full stop")
    halt()

    print("\n=== Diagnostic complete ===")


if __name__ == "__main__":
    try:
        torque_diagnostic()
    except KeyboardInterrupt:
        print("\nInterrupted by user.")
    finally:
        halt()