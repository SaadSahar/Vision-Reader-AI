import easyocr
import cv2
import numpy as np
from tkinter import Tk, filedialog
import os

# تهيئة EasyOCR
reader = easyocr.Reader(['en'], gpu=False)  # يمكن إضافة لغات أخرى

def select_and_process_image():
    print("📁 فتح نافذة اختيار الملف...")
    
    # فتح نافذة لاختيار الصورة
    root = Tk()
    root.attributes('-topmost', True)
    root.withdraw()
    
    file_path = filedialog.askopenfilename(
        title="اختر صورة",
        filetypes=[("Image files", "*.jpg *.png *.jpeg *.bmp *.tiff *.webp")]
    )
    
    root.destroy()
    
    if not file_path:
        print("❌ لم يتم اختيار أي صورة.")
        return None, None, None
    
    print(f"✅ تم اختيار الصورة: {file_path}")
    
    # قراءة الصورة باستخدام طريقة تعمل مع جميع المسارات
    # الطريقة الأولى: استخدام imread مباشرة
    image = cv2.imread(file_path)
    
    # إذا فشلت الطريقة الأولى، نجرب طريقة بديلة
    if image is None:
        print("⚠️ محاولة قراءة الصورة بطريقة بديلة...")
        try:
            # فتح الملف كبايت ثم فك الترميز
            with open(file_path, 'rb') as f:
                file_bytes = np.asarray(bytearray(f.read()), dtype=np.uint8)
                image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        except Exception as e:
            print(f"❌ فشل قراءة الصورة: {e}")
            return None, None, None
    
    if image is None:
        print("❌ تعذر قراءة الصورة. تحقق من المسار والصورة.")
        return None, None, None
    
    print(f"📊 حجم الصورة: {image.shape[1]}x{image.shape[0]} بكسل")
    
    # استخراج النص باستخدام OCR
    print("🔍 جاري استخراج النص من الصورة...")
    
    # قراءة الصورة مرة أخرى لاستخدامها في EasyOCR (يفضل استخدام بايتات)
    with open(file_path, 'rb') as f:
        file_bytes = f.read()
    
    # تحويل البايتات إلى صيغة numpy array
    nparr = np.frombuffer(file_bytes, np.uint8)
    img_np = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    # استخدام EasyOCR مع الصورة كـ numpy array
    results = reader.readtext(img_np)
    
    full_text = ""
    for (bbox, text, prob) in results:
        full_text += text + " "
        print(f"   نص: '{text}' (دقة: {prob:.2f})")
    
    if full_text.strip():
        print(f"\n📖 النص المستخرج ({len(results)} كتلة نصية):")
        print("=" * 60)
        print(full_text)
        print("=" * 60)
    else:
        print("⚠️ لم يتم العثور على نص في الصورة.")
        full_text = "⚠️ No text found in image"
    
    return image, full_text, file_path

def display_results(original_image, text, filename):
    # الحصول على أبعاد الصورة الأصلية
    img_height, img_width = original_image.shape[:2]
    
    # تحديد حجم نافذة النص
    text_window_height = max(400, img_height)  # حد أدنى 400 بكسل
    text_window_width = 600  # عرض ثابت
    
    # إنشاء نافذة سوداء
    text_display = np.zeros((text_window_height, text_window_width, 3), dtype=np.uint8)
    
    # تقسيم النص إلى أسطر
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.7
    thickness = 1
    color = (255, 255, 255)  # أبيض
    
    # تقسيم النص إلى أسطر
    words = text.split()
    lines = []
    current_line = ""
    
    for word in words:
        test_line = f"{current_line} {word}" if current_line else word
        text_size = cv2.getTextSize(test_line, font, font_scale, thickness)[0]
        
        if text_size[0] < text_window_width - 40:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word
    
    if current_line:
        lines.append(current_line)
    
    # تحديد موقع البدء للكتابة
    line_height = 35
    start_y = 60
    
    # كتابة العنوان
    # cv2.putText(text_display, "النص المستخرج:", (20, 35), font, 0.9, (0, 255, 255), 2)
    
    # كتابة كل سطر
    for i, line in enumerate(lines):
        if start_y + i * line_height < text_window_height - 20:
            cv2.putText(text_display, line, (20, start_y + i * line_height), 
                       font, font_scale, color, thickness)
        else:
            cv2.putText(text_display, "... (نص طويل جداً)", 
                       (20, text_window_height - 30), font, font_scale, (0, 0, 255), thickness)
            break
    
    # تغيير حجم الصورة الأصلية إذا كانت كبيرة جداً
    max_display_height = 600
    if img_height > max_display_height:
        scale_factor = max_display_height / img_height
        new_width = int(img_width * scale_factor)
        original_display = cv2.resize(original_image, (new_width, max_display_height))
    else:
        original_display = original_image
    
    # تغيير حجم نافذة النص لتتناسب مع الصورة
    text_display_resized = cv2.resize(text_display, 
                                     (text_window_width, original_display.shape[0]))
    
    # دمج الصورتين جنباً إلى جنب
    combined = np.hstack((original_display, text_display_resized))
    
    # إضافة عنوان
    title = "الصورة الأصلية | النص المستخرج"
    # cv2.putText(combined, title, (10, 30), font, 0.7, (0, 255, 0), 2)
    
    # عرض اسم الملف
    filename_short = os.path.basename(filename)
    cv2.putText(combined, f"الملف: {filename_short}", 
               (10, combined.shape[0] - 20), font, 0.5, (255, 255, 255), 1)
    
    # عرض النتيجة
    cv2.imshow("نتائج استخراج النص من الصورة", combined)
    
    # حفظ النتيجة
    output_filename = "ocr_result.jpg"
    cv2.imwrite(output_filename, combined)
    print(f"\n💾 النتيجة محفوظة في: {output_filename}")
    print("📢 اضغط على أي مفتاح في نافذة الصورة للإغلاق...")
    
    # الانتظار حتى الضغط على أي مفتاح
    cv2.waitKey(0)
    cv2.destroyAllWindows()

# تشغيل البرنامج
if __name__ == "__main__":
    print("=" * 60)
    print("   برنامج استخراج النص من الصور (OCR)")
    print("=" * 60)
    
    image, text, filepath = select_and_process_image()
    
    if image is not None:
        display_results(image, text, filepath)
    
    print("\n✨ تم الانتهاء من المعالجة.")
    input("اضغط Enter للإغلاق...")