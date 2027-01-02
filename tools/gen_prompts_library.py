#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""docs/PROMPTS-LIBRARY.md — كل برومبتات المكتبة في ملف واحد للنص الكامل.

(٢ يناير ٢٠٢٧، main — أمر محمد ١١:٢٢): البرومبتات اللي في المكتبة تتجمّع في ملف
واحد نضيف يتسلّم لكلود/الميديا. الملف بيتولّد من بيانات المكتبة نفسها، فمفيش
نسخة مكتوبة بالإيد تتقادم:

  • `data/prompt_templates.json` — قوالب البرومبت (مصدرها محمد ٣١/١٢/٢٠٢٦)
  • أي سجل في الفهرس عنده `prompt_ar` أو `prompt_en` (سجلات نوعها «برومبت»)

ممنوع أي قص: نص البرومبت بيتكتب كامل جوّه بلوك كود.

  python3 tools/gen_prompts_library.py [root]          # اكتب الملف
  python3 tools/gen_prompts_library.py [root] --check   # فشل لو الملف قديم
"""
import io
import json
import os
import sys

OUT = 'docs/PROMPTS-LIBRARY.md'
TPL = 'data/prompt_templates.json'
IMG = 'data/prompt_image_templates.json'
CATALOG = 'catalog/data/catalog.json'

HEAD = """# مكتبة البرومبتات — النص الكامل

> ملف مولَّد آليًا من بيانات مكتبة عز. **متعدّلش بالإيد**: عدّل المصدر وشغّل
> `python3 tools/gen_prompts_library.py`. الملف ده للنقل لكلود/أدوات التصميم.

**المحتوى:** {n} برومبت — {ni} برومبت صور منشورات (مجرَّبة على شات جي بي تي)،
و{nt} قالب برومبت من مكتبة القوالب، و{nr} برومبت من سجلات الفهرس. النص كامل بلا قص.

**المصادر:** `data/prompt_templates.json` (وصلت من محمد ٣١ ديسمبر ٢٠٢٦) +
سجلات الفهرس اللي فيها حقل برومبت.

---
"""


def load(p, default):
    try:
        with io.open(p, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def build(root):
    tpl = load(os.path.join(root, TPL), {})
    cat = load(os.path.join(root, CATALOG), {})
    secs = {s.get('key'): s.get('title') for s in (cat.get('sections') or [])}

    templates = []
    for it in (tpl.get('items') or []):
        title = (it.get('title') or '').strip()
        body = (it.get('prompt') or '').strip()
        if title and body:
            templates.append((title, body, None))

    records = []
    for r in (cat.get('records') or []):
        body = (r.get('prompt_ar') or r.get('prompt_en') or '').strip()
        if not body:
            continue
        records.append(((r.get('name') or r.get('id') or '').strip(), body,
                        (r.get('sec'), (r.get('url') or '').strip())))

    def ar(x):
        return str(x).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))
    img = load(os.path.join(root, IMG), {})
    img_items = [i for i in (img.get('items') or []) if (i.get('prompt') or '').strip()]
    out = [HEAD.format(n=ar(len(templates) + len(records) + len(img_items)),
                       ni=ar(len(img_items)), nt=ar(len(templates)), nr=ar(len(records)))]
    if img_items:
        out.append('## برومبتات صور المنشورات (مجرَّبة على شات جي بي تي)\n')
        if img.get('note'):
            out.append('> %s\n' % img['note'])
        if img.get('common_rules'):
            out.append('**القواعد المشتركة (تتحط في آخر أي برومبت):**\n')
            out.append('```text\n%s\n```\n' % img['common_rules'])
        if img.get('numbers_rule'):
            out.append('**%s**\n' % img['numbers_rule'])
        for i, it in enumerate(img_items, 1):
            t = it.get('tested') or {}
            head = '### ص%s. %s' % (ar(i), it.get('title') or '')
            meta = []
            if it.get('goal'):
                meta.append('**الهدف:** %s' % it['goal'])
            if it.get('sizes'):
                meta.append('**المقاسات:** %s' % ' · '.join(it['sizes']))
            if it.get('vars'):
                meta.append('**المتغيرات:** %s' % ' · '.join(it['vars'].values()))
            if t:
                meta.append('**التجربة:** %s (%s) — %s' % (t.get('result', ''), t.get('on', ''), t.get('note', '')))
            out.append(head + '\n')
            if meta:
                out.append('\n'.join(meta) + '\n')
            out.append('```text\n%s\n```\n' % it['prompt'].strip())
        if img.get('presets'):
            out.append('### نصوص جاهزة (استبدل المحتوى)\n')
            for pr in img['presets']:
                lines = ' · '.join('«%s»' % v for v in (pr.get('lines') or {}).values())
                f = (' → `%s`' % pr['file']) if pr.get('file') else ''
                out.append('- **%s** (قالب %s): %s%s' % (pr.get('title'), pr.get('template'), lines, f))
            out.append('')
        if img.get('review_rule'):
            out.append('**%s**\n' % img['review_rule'])
    if templates:
        out.append('## قوالب برومبت (مكتبة القوالب)\n')
        for i, (title, body, _) in enumerate(templates, 1):
            out.append('### %s. %s\n' % (ar(i), title))
            out.append('```text\n%s\n```\n' % body)
    if records:
        out.append('## برومبتات من سجلات الفهرس\n')
        for i, (title, body, meta) in enumerate(records, 1):
            sec_key, url = meta or (None, '')
            sec_ar = secs.get(sec_key) or sec_key or ''
            line = '### %s. %s\n' % (ar(i), title)
            if sec_ar:
                line += '\n**القسم:** %s' % sec_ar
            if url:
                line += ' · **المصدر:** %s' % url
            out.append(line + '\n')
            out.append('```text\n%s\n```\n' % body)
    return '\n'.join(out).rstrip() + '\n'


def main(argv):
    root = [a for a in argv[1:] if not a.startswith('--')]
    root = root[0] if root else '.'
    check = '--check' in argv
    text = build(root)
    path = os.path.join(root, OUT)
    cur = ''
    try:
        cur = io.open(path, encoding='utf-8').read()
    except OSError:
        cur = ''
    if check:
        if cur != text:
            print('FAIL %s قديم — شغّل tools/gen_prompts_library.py' % OUT)
            return 1
        print('OK %s محدّث (%d سطر)' % (OUT, text.count('\n')))
        return 0
    if cur == text:
        print('بدون تغيير %s' % OUT)
        return 0
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    io.open(path, 'w', encoding='utf-8').write(text)
    print('كتبت %s (%d بايت)' % (OUT, len(text.encode('utf-8'))))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
