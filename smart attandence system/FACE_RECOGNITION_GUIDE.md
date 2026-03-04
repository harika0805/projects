# Face Recognition Troubleshooting Guide

## ✓ What I've Improved

1. **Face Detection Parameters**
   - More sensitive detection (scaleFactor: 1.1 → 1.05)
   - Lower minimum neighbors (4 → 3) 
   - Smaller minimum face size (40x40 → 30x30)

2. **Matching Tolerance**
   - Increased tolerance from 0.3 to 0.5 (more lenient)

3. **Histogram Matching**
   - Now uses 3 comparison methods (Chi-Square, Correlation, Intersection)
   - Weighted average for more robust matching

## 🔧 How to Use Properly

### Step 1: Register a Student
1. Go to http://127.0.0.1:5000/register
2. Fill in: Name, Roll Number, Course
3. **IMPORTANT**: Upload a **clear, well-lit photo**
   - Face should be straight-on, not tilted
   - Good lighting (no shadows on face)
   - Centered in photo
   - Size at least 100x100 pixels

### Step 2: Test Face Recognition
1. Go back to http://127.0.0.1:5000
2. Allow camera access when prompted
3. Show your face to camera
4. Face should be outlined with GREEN box if recognized
5. RED box means unknown face

## ✓ For Best Results

**Lighting:**
- Use bright, even lighting
- Avoid backlighting (light behind you)
- Avoid harsh shadows
- Natural daylight is ideal

**Position:**
- Face centered in frame
- 30-60cm distance from camera
- Look straight at camera
- No tilting or turning

**Photo:**
- Clear, focused image
- Solid background
- Natural lighting
- Front-facing pose

## 🚀 Testing

Run this command to test your camera:
```bash
cd "c:\Users\rishi\OneDrive\Desktop\smart attandence system"
python diagnose_face.py
```

It will show you real-time face detection with the improved parameters.

## 📊 Troubleshooting

| Problem | Solution |
|---------|----------|
| No face detected in photo | Use better lighting, clearer photo |
| Video feed blank | Check camera permissions in Windows |
| Face detected but not recognized | Registration photo needs better lighting/quality |
| False positives (objects detected as faces) | This is normal with Haar Cascade, system filters them |

## 💡 Tips

1. **For registration**: Use a professional headshot-style photo
2. **For recognition**: Keep similar lighting conditions
3. **Multiple angles**: Photo from slightly different angle can help
4. **Improve accuracy**: Register multiple times with different photos

## 🔄 If Still Not Working

Try this:
1. Delete database.db (start fresh)
2. Register with a clearer photo
3. Test in better lighting
4. Check camera is not used by another app

The system is now much more sensitive and should detect faces better!
