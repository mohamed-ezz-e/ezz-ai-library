# مولّد صفحات السجل — المرجع الرسمي الوحيد

`record_page_generator.py` هو المولّد الوحيد لصفحات `/r/<ID>`. أي دفعة جديدة تخرج منه،
وماتعدّلش صفحات `r/*.html` بإيدك — التعديل اليدوي بيضيع في الدفعة اللي بعدها.

## الاستخدام

```bash
python3 tools/record_page_generator.py \
  --canon data/canonical.json \
  --pri data/record_pages_priority.json \
  --out r \
  --limit 100
```

- `--canon` ملف الفهرس (`data/canonical.json`) — القراءة منه هي مصدر كل حقل في الصفحة.
- `--pri` قائمة الأولويات: `{"records": [{"id": "AI-0001", "section": "ai", "section_ar": "الذكاء الاصطناعي"}, …]}`.
  **الملف ده مش في المستودع** — بيتولّد برّه مع كل دفعة، ولازم يتحط في `data/` قبل التشغيل.
- `--out` مجلد الخروج (افتراضي `r`).
- `--limit` عدد الصفحات في الدفعة (٠ = الكل).

## اللي القالب بيتكفل بيه

`skip link` · `<main id="main">` · `/a11y.js` · شريط «تابعنا» · `soc.css` ·
`manifest.webmanifest` · `apple-touch-icon` · وسكربت العدّاد بمسار `../count.js`.

## البوابات

بعد أي دفعة:

```bash
python3 tools/audit_a11y.py     # لازم يخرج صفر ملاحظات (main#main + skip + a11y.js في كل صفحة)
python3 tools/chain.py          # بيولّد sitemap-records.xml وpage_dates
bash tools/check_canonical.sh   # لازم يقول OK: no drift
```

`audit_a11y.py` بيمسك أي صفحة سجل تخرج من غير التلاتة دول قبل النشر، فمفيش دفعة
ناقصة بتوصل للايف.
