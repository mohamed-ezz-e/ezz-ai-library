#!/usr/bin/env python3
"""Refresh video-tool cards with verified free-tier facts (2026-12-23).

Updates catalog desc/terms/notes/checked and library d/f for the given eids.
Run the usual chain afterwards.
"""
import json

CANON = 'data/canonical.json'
CHECKED = '2026-12-23'

DATA = {
 'AI-0032': dict(  # CapCut
   d='محرر فيديو وقوالب وأدوات ذكاء اصطناعي. المجاني بالظبط: المحرر والقوالب المجانية والأدوات الأساسية، وكريديت الـAI مش مجاني (بيتاخد من اشتراك أو شراء، وفيه Activity credits مجانية من حملات). أقصى مدة/دقة: حسب الخطة والموديل. العلامة المائية: حسب القالب والأصل المستخدم (غالبًا من كليب النهاية أو عنصر القالب). الاستخدام التجاري: الجهة لا تنشر — راجع قبل الاستخدام التجاري.',
   t='⚠️ الجهة لا تنشر — راجع قبل الاستخدام التجاري · كريديت AI بفلوس',
   n='تحقق ٢٣ ديسمبر ٢٠٢٦ من صفحات CapCut: capcut.com/pricing · capcut.com/help/credit-types · capcut.com/resource/ai-video-generator-free',
   f='خطة مجانية'),
 'AI-0033': dict(  # Kling AI
   d='توليد فيديو من نص أو صورة (Kling 2.6 و4.x). المجاني بالظبط: خطة Basic بـ٠ دولار بدون كريديت شهري، وكريديت يومي عند تسجيل الدخول (المقدار حسب إعلان المنصة وبيتصفر الساعة ٢٤:٠٠). أقصى مدة/دقة: 480p Draft في Kling 4.5 Preview؛ و1080p/4K للمشتركين بس. العلامة المائية: موجودة، وإزالتها ميزة مدفوعة. الاستخدام التجاري: ⚠️ ممنوع في المجاني — الاستخدام التجاري مكتوب كامتياز للمشتركين فقط.',
   t='⚠️ التجاري ممنوع في المجاني · كريديت يومي بس · علامة مائية',
   n='تحقق ٢٣ ديسمبر ٢٠٢٦: kling.ai/app/membership/membership-plan · kling.ai/docs/payment-policy (بند ٧.٢) · kling.ai/blog/kling-video-3-0-credit-cost-guide (جدول Basic: generated content is not for commercial use)',
   f='خطة مجانية'),
 'AI-0037': dict(  # Google Flow
   d='فيديو سينمائي بصوت بنموذج Veo من جوجل. المجاني بالظبط: ٥٠ كريديت يوميًا مش بتترحّل + ١٠٠ كريديت لمرة واحدة، ومتاحين لموديلات Veo 3.1 بس (Veo 2 وIngredients to Video مش متاحين). أقصى مدة/دقة: ٣–١٠ ثواني على Omni Flash أو ٤/٦/٨ ثواني بدقة 720p على Veo 3.1 Lite؛ والترقية لـ1080p للمشتركين. العلامة المائية: SynthID غير مرئية على كل مخرجات جوجل، وفيه علامة مرئية اختيارية. الاستخدام التجاري: ✅ مسموح — جوجل مش بتدّعي ملكية المخرجات.',
   t='✅ التجاري مسموح · ٥٠ كريديت يوميًا · حتى 720p',
   n='تحقق ٢٣ ديسمبر ٢٠٢٦: support.google.com/flow/answer/16353333 · support.google.com/flow/answer/16526234 · support.google.com/flow/answer/16352836 · labs.google/flow/about',
   f='خطة مجانية'),
 'AI-0043': dict(  # HeyGen
   d='مقدّم افتراضي واقعي بيتكلم بصوت طبيعي، مناسب لفيديوهات التوعية والأخبار. المجاني بالظبط: ٣ فيديوهات شهريًا، كل فيديو لحد دقيقة واحدة. أقصى دقة: تصدير 1080p في الخطط المدفوعة. العلامة المائية: موجودة على المجاني. الاستخدام التجاري: ⚠️ ممنوع في المجاني — الشروط بتنسب ملكية المخرجات للخطط المدفوعة (Creator/Pro/Business).',
   t='⚠️ التجاري ممنوع في المجاني · ٣ فيديوهات شهريًا · دقيقة كحد أقصى · علامة مائية',
   n='تحقق ٢٣ ديسمبر ٢٠٢٦: heygen.com/pricing (Free: 3 videos a month, watermarked, up to 1 minute each) · heygen.com/terms (ownership for Creator, Pro and Business plans)',
   f='خطة مجانية'),
 'AI-0044': dict(  # Hailuo AI
   d='فيديو وصورة من MiniMax. المجاني بالظبط: ٠ دولار وصفر كريديت شهري، بس كريديت ترحيبية لمرة واحدة بتنتهي بعد ٣ أيام، وموديلات Hailuo بس، وطابور ٣ مهام وفيديو واحد في المرة. أقصى مدة/دقة: حسب الموديل (768p و1080p في الخطط المدفوعة). العلامة المائية: موجودة على تحميلات المجاني. الاستخدام التجاري: ⚠️ للمشتركين فقط حسب شروط الدفع.',
   t='⚠️ التجاري للمشتركين فقط · كريديت ترحيبية لمرة واحدة · علامة مائية',
   n='تحقق ٢٣ ديسمبر ٢٠٢٦: hailuoai.video/subscribe · hailuoai.video/doc/payment-policy.html (بند ٧ و٨: الووترمارك وحقوق الاستخدام التجاري للمشتركين)',
   f='خطة مجانية'),
}


def main():
    with open(CANON, encoding='utf-8') as fh:
        d = json.load(fh)
    n = 0
    for e in d['entries']:
        spec = DATA.get(e.get('eid'))
        if not spec:
            continue
        v = e.get('views') or {}
        c = v.get('catalog')
        l = v.get('library')
        if c:
            c['desc'] = spec['d']
            c['terms'] = spec['t']
            c['notes'] = spec['n']
            c['checked'] = CHECKED
        if l:
            l['d'] = spec['d'][:150]
            l['f'] = spec['f']
            l['v'] = CHECKED
        n += 1
    with open(CANON, 'w', encoding='utf-8') as fh:
        fh.write(json.dumps(d, ensure_ascii=False, indent=1))
    print(f'updated {n} card(s)')


if __name__ == '__main__':
    main()
