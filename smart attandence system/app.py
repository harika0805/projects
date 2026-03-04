import os
import cv2
import pickle
from datetime import datetime, date
from flask import Flask, render_template, request, redirect, url_for, Response, flash
from flask_sqlalchemy import SQLAlchemy

# Import our new modules
import face_system
import qr_system

# --- Configuration ---
app = Flask(__name__)
app.secret_key = "institutional_secret_key_change_in_production"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Folders for storage
UPLOAD_FOLDER = 'static/faces'
QR_FOLDER = 'static/qrcodes'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(QR_FOLDER, exist_ok=True)

db = SQLAlchemy(app)

# --- Database Models ---
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    roll_no = db.Column(db.String(50), unique=True, nullable=False)
    course = db.Column(db.String(50), nullable=False)
    face_encoding = db.Column(db.PickleType, nullable=True) # Stores the numpy array
    qr_code_path = db.Column(db.String(200))
    photo_path = db.Column(db.String(200))

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    date = db.Column(db.Date, nullable=False, default=date.today)
    time = db.Column(db.Time, nullable=False, default=datetime.now().time)
    method = db.Column(db.String(20)) # 'Face' or 'QR'
    
    student = db.relationship('Student', backref=db.backref('attendance_records', lazy=True))

# Initialize DB
with app.app_context():
    db.create_all()

# --- Helper Logic ---
def mark_attendance_logic(student_id, method):
    """Checks for duplicates and marks attendance."""
    today = date.today()
    existing = Attendance.query.filter_by(student_id=student_id, date=today).first()
    
    if not existing:
        new_record = Attendance(student_id=student_id, method=method, time=datetime.now().time())
        db.session.add(new_record)
        db.session.commit()
        return True
    return False

# --- Video Streaming Generator ---
def gen_frames():
    camera = cv2.VideoCapture(0) # 0 is usually the default webcam
    
    # Load all encodings into memory once (when stream starts)
    known_encodings = []
    known_ids = []
    known_names = []
    
    with app.app_context():
        students = Student.query.all()
        for s in students:
            if s.face_encoding is not None:
                known_encodings.append(s.face_encoding)
                known_ids.append(s.id)
                known_names.append(s.name)

    while True:
        success, frame = camera.read()
        if not success:
            break
            
        # 1. PROCESS FACES (Using face_system module)
        # We pass the frame and the known data lists
        frame, found_face_ids = face_system.process_frame_for_faces(
            frame, known_encodings, known_ids, known_names
        )
        
        # Mark attendance for any faces found
        for sid in found_face_ids:
            with app.app_context():
                if mark_attendance_logic(sid, "Face"):
                    print(f"Marked Face Attendance: ID {sid}")

        # 2. PROCESS QR CODES (Using qr_system module)
        frame, qr_data = qr_system.scan_qr_from_frame(frame)
        
        if qr_data:
            with app.app_context():
                # Assuming QR data contains the Roll No
                student = Student.query.filter_by(roll_no=qr_data).first()
                if student:
                    if mark_attendance_logic(student.id, "QR"):
                        print(f"Marked QR Attendance: {student.name}")
                    # Visual feedback for QR match
                    cv2.putText(frame, f"QR VERIFIED: {student.name}", (50, 80), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

        # Encode frame for web
        ret, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

# --- Routes ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    return Response(gen_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        roll_no = request.form['roll_no']
        course = request.form['course']
        
        if 'photo' not in request.files:
            flash('No photo uploaded')
            return redirect(request.url)
            
        file = request.files['photo']
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)

        if file:
            # Check if student already exists
            existing_student = Student.query.filter_by(roll_no=roll_no).first()
            if existing_student:
                flash(f'Student with roll number {roll_no} already exists! Use a different roll number or update the existing student.')
                return redirect(request.url)
            
            # Save Image
            filename = f"{roll_no}_{file.filename}"
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)
            
            # Generate Face Encoding (Using module)
            face_encoding = face_system.get_face_encoding(filepath)
            
            if face_encoding is not None:
                # Generate QR (Using module)
                qr_path = qr_system.generate_qr(roll_no, QR_FOLDER, f"{roll_no}.png")
                
                # Save to DB
                new_student = Student(
                    name=name, 
                    roll_no=roll_no, 
                    course=course,
                    face_encoding=face_encoding,
                    photo_path=filepath,
                    qr_code_path=qr_path
                )
                db.session.add(new_student)
                db.session.commit()
                flash('Student Registered Successfully!')
                return redirect(url_for('index'))
            else:
                flash('No face detected in photo. Please upload a clear portrait.')
                # Optional: delete the invalid file
                os.remove(filepath)
                
    return render_template('register.html')

@app.route('/report')
def report():
    records = Attendance.query.order_by(Attendance.date.desc(), Attendance.time.desc()).all()
    return render_template('report.html', records=records)

if __name__ == '__main__':
    app.run(debug=True, threaded=True)