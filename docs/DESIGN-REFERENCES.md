# مراجع التصميم — مكتبة عز

كل قرار في `tokens.css` ليه مرجع. الملف ده بيتحدّث مع كل مقترح أسبوعي.
آخر تحديث: ٢٦ ديسمبر ٢٠٢٦.

---

## ١) مراجع مقروءة ومستخدمة فعليًا

| المرجع | الرابط | اللي أخدناه منه |
|---|---|---|
| W3C — Arabic & Persian Layout Requirements (alreq) | https://www.w3.org/TR/alreq/ | متطلبات تخطيط النص العربي في الويب: اتجاه، أرقام، تشكيل، سلوك الأسطر. ده الأساس اللي بنى عليه قرار إن المتن العربي ١٦px بارتفاع سطر ١.٧٥ بدل ١.٥. |
| W3C i18n — Authoring HTML: RTL Scripts | https://www.w3.org/TR/i18n-html-tech-bidi/ | `dir="rtl"` على `<html>`، و`direction:ltr` للأجزاء اللاتينية جوه العربي (أسماء الأدوات، التواريخ الإنجليزية) — مطبّق في `.brand-t small` و`.en-sub` و`.rcard h3 small`. |
| W3C — Understanding SC 1.4.3 Contrast (Minimum) | https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html | حد ٤.٥:١ للنص و٣:١ للنص الكبير. كل نسب التباين في `tokens.css` محسوبة على الأساس ده. |
| Design Tokens Community Group — Format Module 2025.10 | https://www.designtokens.org/tr/drafts/format/ | بنية التوكنز: فصل القيمة الخام عن الدور الدلالي (`--c-gold-600` ← `--text-gold`)، وتسمية بالعائلة والدرجة. |
| W3C DTCG — أول نسخة مستقرة من مواصفة التوكنز (أكتوبر ٢٠٢٥) | https://www.w3.org/community/design-tokens/2025/10/28/design-tokens-specification-reaches-first-stable-version/ | إن نظام التوكنز بقى معيار مش اجتهاد — يعني الملف ده لازم يبقى مرجع الفريق مش ملك شخص. |
| أنيق UI — أفضل خطوط عربية للمواقع (٢٠٢٦) | https://www.aniq-ui.com/ar/blog/arabic-fonts-for-web | IBM Plex Sans Arabic وNoto Sans Arabic أوضح خطوط للنصوص والجداول، Cairo وAlmarai أنعم وأقرب للناس، Noto Kufi وEl Messiri للعناوين، Amiri للنصوص الطويلة. **القرار:** فضّلنا Cairo لأنه مستخدم بالفعل في المكتبة (٨ ملفات خط محمّلة) وواضح في المتن؛ البديل المحفوظ لو احتاجنا عناوين أقوى هو Noto Kufi Arabic. |
| Moayyad Faris — Best Arabic Web Fonts: 20-Font Measured Guide | https://moayyadfaris.com/guides/best-arabic-web-fonts | قياسات حجم ملفات woff2: Tajawal ~١٧.٥KB، وخطوط النسخ (Naskh) هي الأثقل. **القرار:** نحافظ على Cairo كخط واحد بدل تحميل عائلة تانية، ونستخدم `Tajawal` كاحتياطي (أصغر حجمًا) لو احتاجنا تخفيف. |

---

## ٢) مراجع للتوسّع (اتشافّت في البحث، لسه ما اتقريتش بالكامل)

| المرجع | الرابط | ليه محفوظ |
|---|---|---|
| ArabFonts — دليل خطوط الويب العربية (woff2 و@font-face والاتجاه) | https://arab-fonts.com/ar/learn/dalil-khotot-alweb/ | تفاصيل تحميل الخط وتقسيم النطاقات (subset) — يهمّنا لتخفيف `fonts.css`. |
| TextArabi — دليل اختيار خط عربي لواجهات المستخدم ٢٠٢٦ | https://textarabi.com/ar/blog/ui-font-preview-guide/ | معاينات خطوط عربية جاهزة لمقارنة العناوين. |
| W3C — Arabic Script Resources | https://www.w3.org/TR/arab-lreq/ | تفاصيل أعمق للتشكيل والأرقام العربية-الهندية (٠١٢٣) اللي المكتبة بتستخدمها في العدادات. |

---

## ٣) إزاي بيتحوّل المرجع لقرار

مثال عملي من الدفعة الأولى:

1. **المرجع:** W3C alreq + WCAG 1.4.3.
2. **الملاحظة:** المكتبة بتستخدم الذهبي `#C8A45C` كنص على أبيض في ١١ موضع (`.scard .cnt`, `.gcard-id`, `.src-id`, `.ayah .num`…)، والنسبة ٢.٣٥:١ — أقل من ٤.٥:١.
3. **القرار:** الذهبي `#C8A45C` يبقى للزينة وعلى الداكن فقط؛ للنص على الفاتح `--text-gold` = `#8A6D1F` (٤.٩٠:١). اتسجّل كتوكن في `tokens.css` واتبدّل في الملفات.
4. **النتيجة المقيسة:** فشل التباين في الأدب ١٩٥→١، الفرص ١٠٨→٦، الدراسات ٢٤→٠.

---

## ٤) المطلوب في البحث الجاي

- أنماط وتدرجات وأشكال هندسية مستوحاة من الزخرفة العربية (أرابيسك مبسّط) تصلح كخلفيات خفيفة — بمراجع بصرية مش ذوق شخصي.
- لوحات ألوان لمكتبات رقمية أكاديمية (مكتبة الكونجرس، Europeana، مكتبة قطر الرقمية) للمقارنة.
- حركة بسيطة (micro-interactions) للكروت والأزرار — بمراجع موثّقة، وباحترام `prefers-reduced-motion`.
