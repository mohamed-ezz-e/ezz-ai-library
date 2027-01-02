# صيغة UTM موحّدة — مكتبة عز

**القاعدة:** كل رابط للمكتبة بينشر بره الموقع لازم ياخد UTM، عشان نعرف مصدر كل زائر بدل التخمين. الروابط جوه الموقع نفسه من غير UTM.

| المتغير | القيم المسموحة |
|---|---|
| `utm_source` | `youtube` · `tiktok` · `telegram` · `facebook` · `instagram` · `linkedin` · `whatsapp` · `rss` · `site` |
| `utm_medium` | `short` (فيديو) · `post` (منشور نصي) · `bio` (لينك البروفايل) · `channel` · `email` |
| `utm_campaign` | معرّف الفيديو أو التاريخ: `sh-2026-12-27-am` · `daily-2026-12-27` |
| `utm_content` | اختياري: مكان الزرار (`caption` · `bio` · `pinned` · `description`) |

**أمثلة جاهزة:**
```
https://ezz-library.pages.dev/?utm_source=tiktok&utm_medium=short&utm_campaign=sh-2026-12-27-am&utm_content=caption
https://ezz-library.pages.dev/?utm_source=youtube&utm_medium=short&utm_campaign=sh-2026-12-27-pm&utm_content=description
https://ezz-library.pages.dev/?utm_source=telegram&utm_medium=channel&utm_campaign=daily-2026-12-27
https://ezz-library.pages.dev/?utm_source=facebook&utm_medium=post&utm_campaign=fb-2026-12-26
```
**قواعد:**
- حروف صغيرة كلها، بدون مسافات، والشرطة `-` هي الفاصل.
- الـ`utm_campaign` لازم يطابق `id` الفيديو في `daily_list_*.json` عشان الأرقام تتقارن.
- اللينك في بايو كل حساب: `utm_medium=bio` و`utm_campaign=profile`.
- ممنوع UTM على روابط خارجية (المواقع الرسمية للسجلات) — بيبوّظ الروابط عند الطرف التاني.
