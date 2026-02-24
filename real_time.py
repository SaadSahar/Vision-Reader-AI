import cv2
import easyocr
import pyttsx3
import threading
import urllib.request

import time
url = "http://10.144.164.90:8080/shot.jpg"
cap = cv2.VideoCapture(url)
# تهيئة EasyOCR للغة الإنجليزية والعربية
reader = easyocr.Reader(['en'], gpu=False)

# تهيئة محرك النطق
engine = pyttsx3.init()
engine.setProperty('rate', 150)  # سرعة الكلام
engine.setProperty('volume', 1.0)  # الصوت

# لتجنب تكرار القراءة المستمرة
last_read_text = ""

def speak_text(text):
    """دالة لتشغيل النص صوتياً في ثريد منفصل"""
    global engine
    engine.say(text)
    engine.runAndWait()

# فتح كاميرا اللابتوب
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("❌ لم يتم فتح الكاميرا!")
    exit()

while True:
    # im_arr = np.array(bytearray(urllib.request.urlopen(url).read()), dtype=np.uint8)
    # frame = cv2.imdecode(im_arr, -1)
    # frame = cv2.resize(frame, (640, 480))
    _,frame=cap.read()

    # frame = cv2.flip(frame, 1)  # قلب الصورة للعرض الطبيعي
    h, w, _ = frame.shape

    # تحديد منطقة وسط الشاشة (يمكن تعديلها حسب الحاجة)
    x1, y1 = w//4, h//4
    x2, y2 = 3*w//4, 3*h//4
    crop = frame[y1:y2, x1:x2]

    # تحويل للصورة الرمادية لتحسين OCR
    gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
    _, th = cv2.threshold(gray, 120, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    # قراءة النصوص
    results = reader.readtext(th)

    detected_text = ""
    for (bbox, text, prob) in results:
        detected_text += text + " "

    detected_text = detected_text.strip()
    if detected_text and detected_text != last_read_text:
        last_read_text = detected_text
        print("Detected:", detected_text)
        # تشغيل النص في ثريد منفصل لتجنب توقف الفيديو
        threading.Thread(target=speak_text, args=(detected_text,)).start()

    # رسم مستطيل المنطقة
    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 255), 2)
    cv2.putText(frame, detected_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    cv2.imshow("Real-Time OCR Reader", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):  # اضغط q للخروج
        break

cap.release()
cv2.destroyAllWindows()
