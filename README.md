# IT Assistant for Windows

برنامج بسيط بواجهة رسومية (Python + Tkinter) يساعدك في مهام IT اليومية على ويندوز.

## المميزات
- تشغيل أوامر شائعة بسرعة:
  - `ipconfig /all`
  - `ping 8.8.8.8`
  - `ipconfig /flushdns`
  - `tasklist`
  - `systeminfo`
- تنفيذ **Network Reset** (مجموعة أوامر إصلاح الشبكة).
- فتح أدوات ويندوز مباشرة:
  - Device Manager
  - Services
- إنشاء **ملاحظة تذكرة دعم** بشكل سريع (Quick Ticket Note).

## المتطلبات
- Windows 10/11
- Python 3.10+

> لا يحتاج مكتبات خارجية، لأنه يستخدم مكتبات Python القياسية فقط.

## التشغيل
من داخل مجلد المشروع:

```bash
python app.py
```

## ملاحظات مهمة
- بعض الأوامر قد تحتاج تشغيل البرنامج بصلاحيات Administrator.
- أوامر `netsh` قد تتطلب إعادة تشغيل الجهاز بعد التنفيذ.
