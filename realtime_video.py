import cv2
from flask import Flask, Response

app = Flask(__name__)

# Initialize the camera
# 0 is usually the built-in Pi camera; if using USB, it might be 1 or 2
camera = cv2.VideoCapture(0)

def generate_frames():
    while True:
        # Capture frame-by-frame
        success, frame = camera.read()
        if not success:
            break
        else:
            # Optional: Resize the frame to reduce lag (Task 3/4 friendly)
            frame = cv2.resize(frame, (640, 480))
            
            # Encode the frame in JPEG format
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()

            # Yield the output frame in the byte format required for streaming
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@app.route('/video_feed')
def video_feed():
    # Return the response generated along with the specific media type (mime type)
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/')
def index():
    # Simple HTML page to display the stream
    return "<h1>Robot Camera Stream</h1><img src='/video_feed' width='100%'>"

if __name__ == '__main__':
    # Start the server on your Pi's IP, Port 5000
    app.run(host='0.0.0.0', port=5000, threaded=True)