import cv2
import easyocr
import pyttsx3
import threading
import numpy as np
import time

# تهيئة EasyOCR للغة الإنجليزية والعربية
reader = easyocr.Reader(['en', 'ar'], gpu=False)

# تهيئة محرك النطق
engine = pyttsx3.init()
engine.setProperty('rate', 150)  # سرعة الكلام
engine.setProperty('volume', 1.0)  # الصوت

last_read_text = ""
motion_threshold = 5000  

def speak_text(text):
    global engine
    engine.say(text)
    engine.runAndWait()

# فتح كاميرا اللابتوب
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ لم يتم فتح الكاميرا!")
    exit()

# صورة الإطار السابق للمقارنة لاكتشاف الحركة
ret, prev_frame = cap.read()
prev_frame = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
prev_frame = cv2.GaussianBlur(prev_frame, (21, 21), 0)

while True:
    ret, frame = cap.read()
    if not ret:
        continue

    frame = cv2.flip(frame, 1)  # قلب الصورة للعرض الطبيعي
    h, w, _ = frame.shape

    # تحديد منطقة وسط الشاشة
    x1, y1 = w//4, h//4
    x2, y2 = 3*w//4, 3*h//4
    crop = frame[y1:y2, x1:x2]

    # اكتشاف الحركة
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    gray_blur = cv2.GaussianBlur(gray, (21, 21), 0)
    frame_diff = cv2.absdiff(prev_frame[y1:y2, x1:x2], gray_blur)
    _, thresh = cv2.threshold(frame_diff, 25, 255, cv2.THRESH_BINARY)
    motion_score = np.sum(thresh) / 255

    prev_frame[y1:y2, x1:x2] = gray_blur

    detected_text = ""
    if motion_score > motion_threshold:
        # قراءة النصوص فقط عند وجود حركة
        results = reader.readtext(gray)
        for (bbox, text, prob) in results:
            detected_text += text + " "
        detected_text = detected_text.strip()

        if detected_text and detected_text != last_read_text:
            last_read_text = detected_text
            print("Detected:", detected_text)
            threading.Thread(target=speak_text, args=(detected_text,)).start()

    # رسم المستطيل والمنطقة
    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 255), 2)
    cv2.putText(frame, detected_text, (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
    cv2.imshow("Real-Time OCR Reader with Motion", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
