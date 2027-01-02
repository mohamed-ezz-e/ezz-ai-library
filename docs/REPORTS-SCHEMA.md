# مجموعة `reports` — المخطط المرجعي

المصدر: تصميم المشرف (٢٦ ديسمبر ٢٠٢٦، ٩:٢٥م). الملف ده مرجع واحد للشكل، و`report.js` هو اللي بيكتب.

## الحقول

| الحقل | النوع | مين بيكتبه | ملاحظة |
|---|---|---|---|
| `report_id` | معرّف المستند | Firestore | auto — **لسه محتاج قرار**: `report.js` الحالي بيستخدم `uid_type_i` (شوف «التعارض» تحت) |
| `type` | `broken_link` \| `suggestion` | الزائر | |
| `url` | نص | الزائر | الرابط اللي البلاغ عنه |
| `note` | نص ≤ 500 | الزائر | اختياري |
| `email` | نص \| null | الزائر | اختياري |
| `browser_id` | نص | الزائر | هوية المتصفح المجهولة (`uid`) — مفيش بريد ولا اسم |
| `source_page` | نص | الزائر | الصفحة اللي اتبعت منها البلاغ |
| `status` | `new` \| `in_review` \| `resolved` \| `rejected` | الوكيل | الزائر بيبدأ `new` بس |
| `opened_at` | timestamp | الزائر (`serverTimestamp`) | القواعد بتشترط `== request.time` |
| `triaged_at` | timestamp \| null | الوكيل | |
| `closed_at` | timestamp \| null | الوكيل | الزائر بيبعته `null` |
| `resolution` | نص | الوكيل | اللي اتعمل |
| `resolution_ref` | نص | الوكيل | رابط كوميت/PR أو معرّف سجل |
| `status_changed_by` | نص | الوكيل | |
| `reopen_count` | عدد | الوكيل | يزيد ١ عند `resolved → in_review` |

## الانتقالات المسموحة

`new → in_review → resolved | rejected` · `resolved → in_review` مع `reopen_count += 1`. أي انتقال تاني مرفوض.

## الأمان

- الزائر: `create` فقط، وبشرط `status == 'new'` و`closed_at == null` و`opened_at == request.time`. ممنوع عليه `update` و`delete`.
- الوكيل: يعدّل `status` · `closed_at` · `resolution` · `resolution_ref` · `triaged_at` بس.

## الفهارس

- `(status, opened_at)`
- `(browser_id, opened_at)`

## التعارض المفتوح مع الكود الحالي

`report.js` بيكتب على معرّفات ثابتة `uid_type_i` (٣ خانات لكل نوع). الآلية دي هي اللي بتفرض:
حد ٣ بلاغات لكل نوع لكل متصفح، والـ١٠ دقايق بين البلاغ والتاني، وقائمة الردود اللي الزائر بيقراها.

لو المعرّف بقى auto، التلاتة دول محتاجين مستند عدّاد لكل متصفح + قواعد أطول.
**مفيش تغيير في `report.js` قبل ما القرار يتاخد.**
