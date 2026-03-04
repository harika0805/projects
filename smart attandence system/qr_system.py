import qrcode
import cv2
import os

# Try to import pyzbar, but provide fallback if not available
try:
    from pyzbar.pyzbar import decode
    PYZBAR_AVAILABLE = True
except (ImportError, OSError) as e:
    print(f"Warning: pyzbar not available ({e}). QR scanning will use fallback method.")
    PYZBAR_AVAILABLE = False

def generate_qr(data, output_folder, filename):
    """
    Generate a QR code from data and save it.
    
    Args:
        data: The data to encode (e.g., roll number)
        output_folder: Directory to save the QR code
        filename: Name of the output file
    
    Returns:
        qr_path: Full path to the saved QR code image
    """
    try:
        # Create QR code instance
        qr = qrcode.QRCode(
            version=1,  # Controls the size of the QR code
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        
        qr.add_data(data)
        qr.make(fit=True)
        
        # Create image
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Ensure output folder exists
        os.makedirs(output_folder, exist_ok=True)
        
        # Save image
        qr_path = os.path.join(output_folder, filename)
        img.save(qr_path)
        
        print(f"QR code generated: {qr_path}")
        return qr_path
        
    except Exception as e:
        print(f"Error generating QR code: {e}")
        return None


def scan_qr_from_frame(frame):
    """
    Scan QR codes from a video frame.
    
    Args:
        frame: OpenCV frame (numpy array)
    
    Returns:
        frame: Annotated frame with QR code bounding boxes
        qr_data: The data decoded from the first QR code (or None if not found)
    """
    qr_data = None
    
    try:
        if not PYZBAR_AVAILABLE:
            # Fallback: just display a message
            cv2.putText(frame, "QR scanning not available", (50, 50),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            return frame, qr_data
        
        # Decode QR codes
        decoded_objects = decode(frame)
        
        if decoded_objects:
            for obj in decoded_objects:
                # Extract QR code data
                qr_data = obj.data.decode('utf-8')
                
                # Get bounding box coordinates
                (x, y, w, h) = obj.rect
                
                # Draw rectangle around QR code
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                
                # Display QR data
                cv2.putText(frame, f"QR: {qr_data}", (x, y - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                
                # Only process the first QR code found
                break
        
    except Exception as e:
        print(f"Error scanning QR code: {e}")
    
    return frame, qr_data


def generate_bulk_qr_codes(students_data, output_folder):
    """
    Generate QR codes in bulk for multiple students.
    
    Args:
        students_data: List of tuples (roll_no, name)
        output_folder: Directory to save all QR codes
    
    Returns:
        results: Dictionary mapping roll_no to QR code path
    """
    results = {}
    
    for roll_no, name in students_data:
        filename = f"{roll_no}.png"
        qr_path = generate_qr(roll_no, output_folder, filename)
        if qr_path:
            results[roll_no] = qr_path
    
    return results


def verify_qr_data(qr_data, roll_no):
    """
    Verify if the scanned QR data matches the expected roll number.
    
    Args:
        qr_data: Data decoded from QR code
        roll_no: Expected roll number
    
    Returns:
        is_valid: Boolean indicating if the data matches
    """
    return qr_data == roll_no
