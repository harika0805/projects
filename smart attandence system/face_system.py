import cv2
import numpy as np
from PIL import Image
import hashlib

# Load the face cascade classifier for detection
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

def get_face_encoding(image_path):
    """
    Extract face features from an image file.
    Uses histogram comparison instead of deep learning.
    Returns a feature vector or None if no face is found.
    """
    try:
        # Load the image
        image = cv2.imread(image_path)
        if image is None:
            print(f"Failed to load image: {image_path}")
            return None
        
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Enhance the image for better detection
        gray = cv2.equalizeHist(gray)
        
        # Detect faces with more sensitive parameters for registration
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.05, minNeighbors=3, minSize=(30, 30))
        
        if len(faces) > 0:
            # Get the first (primary) face
            (x, y, w, h) = faces[0]
            face_roi = gray[y:y+h, x:x+w]
            
            # Compute histogram as feature vector
            hist = cv2.calcHist([face_roi], [0], None, [256], [0, 256])
            hist = cv2.normalize(hist, hist).flatten()
            
            return hist
        else:
            print(f"No face found in {image_path}")
            return None
            
    except Exception as e:
        print(f"Error processing image {image_path}: {e}")
        return None


def process_frame_for_faces(frame, known_encodings, known_ids, known_names, tolerance=0.5):
    """
    Process a video frame to detect and recognize faces.
    
    Args:
        frame: OpenCV frame (numpy array)
        known_encodings: List of face encodings from database
        known_ids: List of student IDs corresponding to encodings
        known_names: List of student names corresponding to encodings
        tolerance: Distance threshold for face matching (lower = stricter)
    
    Returns:
        frame: Annotated frame with bounding boxes and labels
        found_face_ids: List of student IDs that were recognized
    """
    found_face_ids = []
    
    # Convert to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # Enhance image for better detection
    gray = cv2.equalizeHist(gray)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)
    
    # Detect faces with improved parameters (more sensitive)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.05, minNeighbors=3, minSize=(30, 30))
    
    for (x, y, w, h) in faces:
        # Extract face region
        face_roi = gray[y:y+h, x:x+w]
        
        # Compute histogram
        hist = cv2.calcHist([face_roi], [0], None, [256], [0, 256])
        hist = cv2.normalize(hist, hist).flatten()
        
        name = "Unknown"
        face_id = None
        min_distance = float('inf')
        
        # Compare with known encodings
        for i, known_hist in enumerate(known_encodings):
            if known_hist is not None:
                # Use multiple comparison methods for better accuracy
                chi_sq = cv2.compareHist(hist, known_hist, cv2.HISTCMP_CHISQR)
                corr = 1.0 - cv2.compareHist(hist, known_hist, cv2.HISTCMP_CORREL)
                intersect = 1.0 - cv2.compareHist(hist, known_hist, cv2.HISTCMP_INTERSECT)
                
                # Average the distances for more robust matching
                distance = (chi_sq * 0.4 + corr * 0.3 + intersect * 0.3)
                
                if distance < min_distance:
                    min_distance = distance
                    
                    if distance < tolerance:
                        name = known_names[i]
                        face_id = known_ids[i]
        
        if face_id is not None:
            found_face_ids.append(face_id)
        
        # Draw rectangle and label
        color = (0, 255, 0) if name != "Unknown" else (0, 0, 255)
        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        
        label = f"{name}"
        cv2.rectangle(frame, (x, y - 35), (x + w, y), color, cv2.FILLED)
        cv2.putText(frame, label, (x + 6, y - 6), 
                   cv2.FONT_HERSHEY_DUPLEX, 0.6, (255, 255, 255), 1)
    
    return frame, found_face_ids


def register_face_from_camera(student_id, num_samples=5):
    """
    Capture face samples from camera for a student.
    
    Args:
        student_id: ID of the student
        num_samples: Number of face samples to capture
    
    Returns:
        average_encoding: Average of all captured face encodings
    """
    camera = cv2.VideoCapture(0)
    captured_encodings = []
    samples_collected = 0
    
    while samples_collected < num_samples:
        ret, frame = camera.read()
        
        if not ret:
            print("Failed to capture from camera")
            break
        
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        # Draw bounding boxes
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        
        # Capture encoding if face detected
        if len(faces) > 0:
            face_roi = gray[faces[0][1]:faces[0][1]+faces[0][3], 
                           faces[0][0]:faces[0][0]+faces[0][2]]
            hist = cv2.calcHist([face_roi], [0], None, [256], [0, 256])
            hist = cv2.normalize(hist, hist).flatten()
            captured_encodings.append(hist)
            samples_collected += 1
            text = f"Captured: {samples_collected}/{num_samples}"
            cv2.putText(frame, text, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        else:
            cv2.putText(frame, "No face detected", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        
        cv2.imshow(f'Registering Student {student_id}', frame)
        
        # Press 'q' to quit, 's' to capture (or auto-capture)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
    
    camera.release()
    cv2.destroyAllWindows()
    
    if len(captured_encodings) > 0:
        # Average the encodings for more robust recognition
        average_encoding = np.mean(captured_encodings, axis=0)
        return average_encoding
    
    return None
