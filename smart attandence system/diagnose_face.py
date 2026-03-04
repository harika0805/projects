import cv2
import numpy as np
import sys

print("=== Face Recognition Diagnostic ===\n")

# Load face cascade
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

print("1. Testing with webcam (30 seconds)...")
print("   - Show your face to camera")
print("   - Face should be detected (green box)")
print("   - Press 'q' to quit\n")

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("ERROR: Camera not available")
    sys.exit(1)

detected_count = 0
frame_count = 0

while True:
    ret, frame = camera.read()
    if not ret:
        break
    
    frame_count += 1
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)
    
    # Use improved parameters
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.05, minNeighbors=3, minSize=(30, 30))
    
    if len(faces) > 0:
        detected_count += 1
        print(f"Frame {frame_count}: {len(faces)} face(s) detected")
    
    # Draw rectangles
    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
    
    cv2.imshow('Face Detection Test', frame)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

camera.release()
cv2.destroyAllWindows()

print(f"\nResults:")
print(f"  Total frames: {frame_count}")
print(f"  Frames with detected faces: {detected_count}")
print(f"  Detection rate: {(detected_count/frame_count*100):.1f}%")

if detected_count > 0:
    print("\n✓ Face detection is working!")
    print("\nNext steps:")
    print("  1. Go to http://127.0.0.1:5000/register")
    print("  2. Upload a clear photo of your face")
    print("  3. System will extract features")
    print("  4. Go to home page and allow camera access")
    print("  5. Your face should be recognized!")
else:
    print("\n✗ Face not detected")
    print("\nTroubleshooting:")
    print("  - Check lighting (bright, even light)")
    print("  - Face should be 30-60cm from camera")
    print("  - Look straight at camera")
    print("  - Remove sunglasses/hats")
    print("  - Clear background helps")
