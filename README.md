# Mobile Robot with PWM Control, IMU Heading Control and Live Video

A differential-drive mobile robot built on a Raspberry Pi for a robotics course. It can be driven from a browser through an on-screen joystick, streams live camera video, and uses a gyroscope to make precise in-place turns.

## Hardware

- Raspberry Pi (main controller)
- 2 DC motors driven through an L298N motor driver with PWM speed control
- Pololu MinIMU-9 v5 (LSM6DS33 accelerometer and gyroscope), connected over I2C
- Camera (Pi camera or USB)

## What each file does

| File | Description |
|------|-------------|
| `motor_control.py` | Basic PWM motor control and a torque/friction test: forward and reverse at different duty cycles. |
| `IMU_control.py` | Heading control with the gyroscope. Configures the LSM6DS33 over I2C (208 Hz, ±2000 dps), calibrates the gyro zero-rate bias from 100 still samples, integrates the Z-axis angular rate to estimate heading, and uses a PD controller with a motor deadband to turn the robot to a target angle (90° by default). |
| `joystick_control.py` | WebSocket server on the Pi. It receives joystick X/Y values from the browser and converts them into left/right wheel speeds with a differential-drive mixer. |
| `index.html` | Browser joystick interface (works on phone or laptop), with connection status and an emergency stop button. |
| `realtime_video.py` | Flask server that streams camera frames as MJPEG over HTTP. |

## Running

```bash
pip install gpiozero smbus2 websockets flask opencv-python

python3 motor_control.py      # motor test
python3 IMU_control.py        # turn 90° using the gyro
python3 joystick_control.py   # joystick server on port 8080, then open index.html
python3 realtime_video.py     # video stream at http://<pi-ip>:5000
```

## Limitations and next steps

Heading is estimated by integrating the gyro alone, so it drifts over time. The natural next step is to fuse the accelerometer and gyroscope with a complementary, Madgwick or Kalman filter, so that orientation stays stable over longer runs.
