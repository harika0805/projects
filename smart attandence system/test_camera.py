import cv2
import time

print("=== Camera Test & Face Detection Diagnostic ===\n")

# Test 1: Check if camera is available
print("Test 1: Checking camera availability...")
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("ERROR: Camera not found or cannot be accessed!")
    print("Solutions:")
    print("  1. Check if webcam is connected")
    print("  2. Check if another app is using the camera")
    print("  3. Check camera permissions in Windows Settings")
    exit()

print("✓ Camera found!\n")

# Test 2: Capture a frame
print("Test 2: Capturing frame from camera...")
ret, frame = camera.read()

if not ret:
    print("ERROR: Cannot read from camera")
    exit()

print(f"✓ Frame captured! Size: {frame.shape[1]}x{frame.shape[0]}\n")

# Test 3: Load face cascade
print("Test 3: Loading face detection model...")
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

if face_cascade.empty():
    print("ERROR: Face cascade not loaded")
    exit()

print("✓ Face detection model loaded!\n")

# Test 4: Try detecting faces in current frame
print("Test 4: Attempting face detection...")
gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
gray = cv2.equalizeHist(gray)

faces = face_cascade.detectMultiScale(gray, 1.1, 5, minSize=(40, 40))

print(f"Faces detected in current frame: {len(faces)}")

if len(faces) > 0:
    print("✓ Face detection working!\n")
else:
    print("⚠ No faces detected in current frame")
    print("Suggestions:")
    print("  1. Move closer to camera (30-60cm)")
    print("  2. Ensure good lighting")
    print("  3. Face should be straight-on, not tilted")
    print("  4. Clear background helps\n")

# Test 5: Live detection test
print("Test 5: Live face detection test (30 seconds)...")
print("Show your face to the camera. Face will be highlighted with a box.")
print("Press 'q' to quit early.\n")

start_time = time.time()
faces_detected = 0
frames_checked = 0

while time.time() - start_time < 30:
    ret, frame = camera.read()
    if not ret:
        break
    
    frames_checked += 1
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)
    
    faces = face_cascade.detectMultiScale(gray, 1.1, 4, minSize=(40, 40))
    
    # Draw rectangles around faces
    for (x, y, w, h) in faces:
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        faces_detected += 1
    
    # Display frame with faces highlighted
    cv2.imshow('Face Detection Test', frame)
    
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break

camera.release()
cv2.destroyAllWindows()

print(f"\nResults:")
print(f"  Frames analyzed: {frames_checked}")
print(f"  Faces detected: {faces_detected}")

if faces_detected > 0:
    print(f"  Success rate: {(faces_detected/frames_checked)*100:.1f}%")
    print("\n✓ Camera and face detection are working!")
else:
    print("\n✗ Face detection failed")
    print("\nTroubleshooting:")
    print("  - Check lighting conditions")
    print("  - Ensure webcam is not blocked")
    print("  - Try different camera angles")
    print("  - Check if camera driver is updated")

print("\n=== Test Complete ===")
