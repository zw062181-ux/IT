# IT Assistant

برنامج بسيط بسطر الأوامر لمساعدة فريق الـ IT في المهام اليومية السريعة:

- عرض معلومات النظام
- فحص استخدام القرص مع threshold للتحذير
- اختبار الاتصال بالشبكة عبر `ping`
- عرض أعلى العمليات استهلاكًا للذاكرة
- توليد تقرير صحي كامل بصيغة JSON

## التشغيل

```bash
python3 it_assistant.py --help
```

## أمثلة

```bash
python3 it_assistant.py system-info
python3 it_assistant.py disk --path / --threshold 80
python3 it_assistant.py ping 8.8.8.8 --count 2
python3 it_assistant.py top-procs --limit 10
python3 it_assistant.py report --path / --ping-target 1.1.1.1 --output report.json
```

## ملاحظات

- أمر `ping` يحتاج أن يكون متاحًا في النظام.
- الأداة تعتمد على أدوات لينكس القياسية مثل `ps`.
