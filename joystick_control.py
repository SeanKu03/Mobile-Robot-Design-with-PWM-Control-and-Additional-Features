import asyncio
import websockets
from gpiozero import Motor

left_wheel  = Motor(forward=23, backward=24, enable=12)
right_wheel = Motor(forward=27, backward=22, enable=13)

HOST = "0.0.0.0"
PORT = 8080


def apply_speed(wheel, speed):
    """Drive a single wheel forward, backward, or stop based on signed speed (-1.0 to 1.0)."""
    if speed > 0:
        wheel.forward(speed=speed)
    elif speed < 0:
        wheel.backward(speed=abs(speed))
    else:
        wheel.stop()


def drive(left, right):
    """Send speed values to both wheels."""
    apply_speed(left_wheel, left)
    apply_speed(right_wheel, right)


def halt():
    left_wheel.stop()
    right_wheel.stop()


def parse_joystick(raw):
    """
    Parse 'X,Y' string from the joystick (range -100 to 100).
    Returns (x, y) normalized to -1.0 to 1.0, or None if malformed.
    """
    try:
        x_str, y_str = raw.split(',')
        return float(x_str) / 100.0, float(y_str) / 100.0
    except ValueError:
        return None


def mix(x, y):
    """
    Differential drive mixer — converts joystick axes into wheel speeds.
    Normalizes output so neither wheel exceeds ±1.0.
    """
    left  = y + x
    right = y - x

    peak = max(abs(left), abs(right))
    if peak > 1.0:
        left  /= peak
        right /= peak

    return left, right


async def handle_connection(websocket):
    print("[+] Controller connected.")
    try:
        async for message in websocket:
            coords = parse_joystick(message)
            if coords is None:
                continue

            x, y = coords
            left, right = mix(x, y)
            drive(left, right)

    except websockets.exceptions.ConnectionClosed:
        print("[-] Controller disconnected.")
    finally:
        halt()  # Failsafe: cut power if connection drops


async def main():
    print(f"Joystick server running on {HOST}:{PORT} ...")
    async with websockets.serve(handle_connection, HOST, PORT):
        await asyncio.Future()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nShutting down.")
    finally:
        halt()