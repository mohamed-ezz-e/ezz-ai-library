#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LibreTexts كسجل برخصة مختلطة (2026-12-28) — سكربت تطبيق قابل للتكرار.

بيعمل تلات حاجات على نسخة نضيفة من المستودع:
  1. يضيف قيمة `mixed` في data/licenses.json بنص «رخصة مختلطة — كل كتاب برخصته».
  2. يضيف اختيار «مفتوح الوصول برخص مختلطة» لفلتر المجانية في كل صفحة قسم فيها <select id="ffree">.
  3. يصلّح EDU-0101 (LibreTexts): رخصة mixed، وصف بيفرّق بين الوصول والاستخدام،
     ويضيف كارت في المكتبة الرئيسية بحقل وصول «مفتوح الوصول برخص مختلطة».

بعد السكربت: python3 tools/chain.py ثم bash tools/check_canonical.sh لحد «OK: no drift».
"""
import json, re, glob, sys, os

F = 'مفتوح الوصول برخص مختلطة'
D = '2026-12-28'
DESC = ('مكتبة مفتوحة المصادر التعليمية من جامعة كاليفورنيا (ديفيس) وشركائها: أكثر من ٤٠٠٠ كتاب جامعي '
        'و٣٢٠ ألف سؤال واجبات في العلوم والهندسة والرياضيات والإنسانيات. الوصول مجاني بالكامل، لكن '
        'الاستخدام مش مجاني دائمًا: كل كتاب في المكتبة له رخصته الخاصة (منها CC BY-NC اللي بيمنع '
        'الاستخدام التجاري)، والرخصة بتتأكد من صفحة الكتاب نفسه قبل أي استخدام تجاري.')

def main(root):
    os.chdir(root)
    # 1) license vocabulary
    p = 'data/licenses.json'
    d = json.load(open(p, encoding='utf-8'))
    if 'mixed' not in d['values']:
        d['values']['mixed'] = {"ar": "رخصة مختلطة — كل كتاب برخصته", "free": True,
            "note": "كل كتاب له رخصته الخاصة؛ بتتأكد من صفحة الكتاب، والاستخدام التجاري مش مضمون."}
        d['updated'] = D
        json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('licenses: added mixed')

    # 2) filter option on every section page
    opt = '<option value="%s">%s</option>' % (F, F)
    n = 0
    for page in glob.glob('*.html'):
        h = open(page, encoding='utf-8').read()
        m = re.search(r'(<select[^>]*id="ffree"[^>]*>)(.*?)(</select>)', h, re.S)
        if not m or opt in m.group(2):
            continue
        body = m.group(2).rstrip() + '\n          ' + opt + '\n        '
        open(page, 'w', encoding='utf-8').write(h[:m.start(2)] + body + h[m.end(2):])
        n += 1
    print('filter option added to %d page(s)' % n)

    # 3) EDU-0101 correction + library card
    p = 'data/canonical.json'
    c = json.load(open(p, encoding='utf-8'))
    ent = next((e for e in c['entries'] if e['eid'] == 'EDU-0101'), None)
    if not ent:
        sys.exit('ERROR: EDU-0101 not found — the record id changed, check before applying')
    cat = ent['views']['catalog']
    cat.update({"desc": DESC, "cost": "free", "cost_ar": "مجاني",
                "terms": "الوصول مجاني · الرخصة مختلطة لكل كتاب · الاستخدام التجاري مش مضمون",
                "license": "mixed", "source_url": "https://libretexts.org/",
                "checked": D, "tier": "verified", "tier_ar": "متحقق في المكتبة", "status3": "works",
                "notes": ("من الموقع ٢٨ ديسمبر ٢٠٢٦: 4000+ Textbooks، 320K+ Homework Questions، "
                          "Open Education Without the Profit. والرخصة لكل كتاب على حدة، فمسجلة mixed "
                          "والوصف بيفرّق بين الوصول والاستخدام.")})
    lib = ent['views'].get('library') or {"id": "libretexts"}
    lib.update({"id": "libretexts", "n": "ليبر تكستس", "e": "LibreTexts", "s": "education",
                "c": "selflearning", "d": DESC, "u": "https://libretexts.org/", "t": "مكتبة",
                "l": "إنجليزي", "f": F, "r": False, "v": D, "st": "تم التحقق", "hot": True})
    ent['views']['library'] = lib
    ent['match'] = 'exact'
    if ent['eid'] not in c['views']['library']['order']:
        c['views']['library']['order'].append(ent['eid'])
    c['views']['library']['meta']['updated'] = D
    json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('EDU-0101 corrected and attached to the library')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
