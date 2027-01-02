#!/usr/bin/env python3
"""Video free-tier facts, batch 2 (2026-12-23): PixVerse, VEED, Pika, InVideo."""
import json
CANON='data/canonical.json'
CK='2026-12-23'
DATA={
 'AI-0036': dict(  # PixVerse
  d='توليد فيديو من نص أو صورة. المجاني بالظبط: خطة Basic بـ٠ دولار — ٦٠ كريديت عند التسجيل + ٣٠ كريديت يوميًا (بتتصفر آخر اليوم ومش بتترحّل). أقصى دقة: 540p في المجاني، و720p و4K للمشتركين. العلامة المائية: موجودة، وإزالتها للمشتركين بس. الاستخدام التجاري: ⚠️ ممنوع في المجاني — الشروط بتحصر استخدام المخرجات في غير التجاري إلا اللي اتولد على الخدمات المدفوعة.',
  t='⚠️ التجاري ممنوع في المجاني · ٦٠ كريديت بداية + ٣٠ يوميًا · 540p · علامة مائية',
  n='تحقق ٢٣ ديسمبر ٢٠٢٦: app.pixverse.ai/subscribe · pixverse.ai/en/help-center/models-features · pixverse.ai/en/terms-of-service (بند ٤.١: non-commercial إلا للمدفوع)'),
 'MEDIA-42': dict(  # VEED
  d='محرر فيديو أونلاين بأدوات ذكاء اصطناعي. المجاني بالظبط: تصدير 720p، وفيديوهات لحد ١٠ دقايق، وعلامة مائية على كل تصدير مجاني، وتجارب لمرة واحدة لأدوات AI. الاستخدام التجاري: ✅ مسموح — VEED بتقول إنها مش بتفرض قيود على الاستخدام التجاري للمخرجات.',
  t='✅ التجاري مسموح · تصدير 720p · علامة مائية على المجاني',
  n='تحقق ٢٣ ديسمبر ٢٠٢٦: support.veed.io/en/articles/10531327 (Free = 720p export) · support.veed.io/en/articles/11029688 (سؤال: commercial use — yes) · veed.io/tools/video-editor'),
 'AI-200': dict(  # Pika
  d='توليد فيديو قصير من نص أو صورة. المجاني بالظبط: خطة Free موجودة، لكن عدد الكريديت مش منشور في صفحة الأسعار (الجهة لا تنشر). العلامة المائية: مفيش علامة مائية في المجاني. الاستخدام التجاري: ⚠️ ممنوع في المجاني — «Commercial license» مش متضمنة.',
  t='⚠️ التجاري ممنوع في المجاني (بدون ترخيص تجاري) · من غير علامة مائية · عدد الكريديت غير منشور',
  n='تحقق ٢٣ ديسمبر ٢٠٢٦: pika.art/pricing (Free: No watermark included — Commercial license not included)'),
 'AI-199': dict(  # InVideo
  d='توليد فيديو كامل من فكرة أو سكربت بتعليق صوتي ومشاهد. الحالة: صفحة الأسعار الرسمية فيها خطط مدفوعة بس (Starter وPlus وMax) من غير خطة مجانية، والمدونة بتقول إن فيه خطة مجانية بحدود — الأدلة متضاربة، فمفيش أرقام محطوطة هنا. بدائل مجانية متحققة: VEED (720p بعلامة مائية، والتجاري مسموح) وCapCut.',
  t='⚠️ الجهة لا تنشر خطة مجانية حاليًا — الأدلة متضاربة',
  n='تحقق ٢٣ ديسمبر ٢٠٢٦: invideo.io/pricing (خطط مدفوعة بس) مقابل مدونة invideo.io (بتذكر خطة مجانية ١٠ دقايق/أسبوع) — تضارب، مفيش أرقام منقولة.',
  ld='صفحة الأسعار الرسمية مفيش فيها خطة مجانية وقت التحقق (٢٣ ديسمبر ٢٠٢٦)، والمدونة بتذكر خطة مجانية — متضارب. بدائل مجانية متحققة: VEED https://www.veed.io/ (تصدير 720p، علامة مائية، التجاري مسموح) وCapCut https://www.capcut.com/'),
}
def main():
    d=json.load(open(CANON,encoding='utf-8'))
    n=0
    for e in d['entries']:
        spec=DATA.get(e.get('eid'))
        if not spec: continue
        v=e.get('views') or {}; c=v.get('catalog'); l=v.get('library')
        if c:
            c['desc']=spec['d']; c['terms']=spec['t']; c['notes']=spec['n']; c['checked']=CK
            if spec.get('ld'): c['link_detail']=spec['ld']
        if l:
            l['d']=spec['d'][:150]; l['f']='خطة مجانية'; l['v']=CK
        n+=1
    open(CANON,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,indent=1))
    print('updated',n)
if __name__=='__main__': main()
