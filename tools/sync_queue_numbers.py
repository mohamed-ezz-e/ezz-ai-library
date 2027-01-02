#!/usr/bin/env python3
"""Keep the numbers inside data/post_queue.json captions equal to the data files.

Reads data/stats.json (library totals) and the opps data files (opportunity
counts), then rewrites the caption lines that quote them. Run after any data
change; `--check` fails instead of writing.
"""
import glob
import json
import re
import sys

ROOT = __file__.rsplit('/tools/', 1)[0]


def ar_digits(n):
    """الكابشن ده مكتوب بالأرقام العربية-الهندية؛ الأرقام اللي بندخلها منه لازم
    تبقى بنفس الشكل، وإلا الجملة تبقى نص-نص."""
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def numbers():
    stats = load(ROOT + '/data/stats.json')
    kinds = {}
    for path in sorted(glob.glob(ROOT + '/opps/assets/data/opps-*.json')):
        for o in load(path).get('opportunities', []):
            kinds[o.get('kind')] = kinds.get(o.get('kind'), 0) + 1
    # القسم الإسلامي: نفس المصدر اللي بيقراه gen_islamic (islamic_sources.json)
    # عشان الكابشن يقول الرقم اللي الصفحة بتقوله، مش رقم مكتوب بالإيد.
    isl = load(ROOT + '/data/islamic_sources.json')
    return {
        'isl_verified': isl['totals']['verified'],
        'isl_subs': len(isl['subsections']),
        'catalog_records': stats['catalog']['records'],
        'catalog_sections': stats['catalog']['sections'],
        'libraries': stats['libraries']['count'],
        'resources': stats['library']['resources'],   # ٧٨٧ — المكتبة الرئيسية (الأرقام المعتمدة، ٢ يناير ٢٠٢٧)
        'subs': stats['libraries']['subcategories'],
        'opps_total': sum(kinds.values()),
        'opps_kinds': len(kinds),
        'course': kinds.get('course', 0),
        'scholarship': kinds.get('scholarship', 0),
        'fellowship': kinds.get('fellowship', 0),
        'internship': kinds.get('internship', 0),
        'job': kinds.get('job', 0),
    }


def floor_to(n, step):
    """أكبر مضاعف لـstep أصغر من n فعلاً (عشان «أكثر من» تبقى صحيحة دايمًا)."""
    return max(0, ((int(n) - 1) // step) * step)


def library_line(n):
    """السطر المعتمد لأرقام المكتبة (أمر محمد، ٢ يناير ٢٠٢٧): الفهرس الشامل أولًا
    بعدد تقريبي لأعلى رقم مئوي تحته، وبعده عدد الأقسام، وبعده المكتبة الرئيسية.
    الأرقام كلها من data/stats.json مش مكتوبة بالإيد."""
    rec = int(n['catalog_records'])
    approx = floor_to(rec, 100)
    # (٢ يناير ٢٠٢٧، أمر محمد ١٠:٤٧) أي رقم بيتحرك مع البيانات يتكتب بحد أدنى آمن
    # («أكثر من») — الأقسام والموارد كانوا بيتكتبوا بالرقم المضبوط فيبقوا قديمين بعد أي إضافة.
    return ('المكتبة: أكثر من %s سجل في الفهرس الشامل · أكثر من %s قسمًا · أكثر من %s موردًا في المكتبة الرئيسية.'
            % ('{:,}'.format(approx), floor_to(int(n['catalog_sections']), 10),
               floor_to(int(n['resources']), 100)))


def links_block():
    """بلوك الروابط الستة من data/channels.json — للإعلانات والمنشورات الدعائية
    بس (قاعدة محمد: المنشور اليومي العادي بيفضل زي ما هو)."""
    try:
        d = load(ROOT + '/data/channels.json')
    except OSError:
        return ''
    links = (d.get('canonical_links') or {}).get('links') or []
    if len(links) < 6:
        return ''
    out = ['🔗 المكتبة على كل المنصات:']
    for l in links:
        out.append('• %s: %s' % (l['name_ar'], l['url']))
    return '\n'.join(out)


def rewrite(text, n):
    t = text
    # «متحققة» محجوزة للسجل اللي عنده مصدر مكتوب؛ اللي بنفحصه فعليًا هو الرابط.
    t = re.sub(r'✅ متحققة في المكتبة بتاريخ ([0-9]{4}-[0-9]{2}-[0-9]{2})، والرابط شغال وقت التحقق\.',
               r'✅ آخر فحص للرابط في المكتبة بتاريخ \1، والرابط كان شغالًا وقتها.', t)
    # (٢ يناير ٢٠٢٧، main) مفيش جروب خالص — بنشيل سطر الدعوة للجروب لو لسه
    # موجود في نص قديم في الطابور، من غير ما نحتاج نكتب رابطه هنا.
    t = re.sub(r'\n*انضم لجروب المكتبة:[^\n]*$', '\n', t)
    t = re.sub(r'في \d+ مكتبة متخصصة', f"في {n['libraries']} مكتبة متخصصة", t)
    t = re.sub(r'\d+ مكتبة متخصصة', f"{n['libraries']} مكتبة متخصصة", t)
    t = re.sub(r'✅ \d+ مورد(ًا)?( موثقًا)? في مكتبة عز كلها', f"✅ {n['resources']} مورد في مكتبة عز كلها", t)
    t = re.sub(r'✅ \d+ مورد(ًا)?( موثقًا)?\.', f"✅ {n['resources']} مورد.", t)
    t = re.sub(r'\d+ تصنيفًا فرعيًا', f"{n['subs']} تصنيفًا فرعيًا", t)
    # (٢ يناير ٢٠٢٧) السطر القديم «N موردًا في N مكتبة متخصصة، وN تصنيفًا فرعيًا»
    # اتشال بالكامل — الأرقام المعتمدة بقت سطر واحد من library_line().
    t = re.sub(r'المكتبة كلها:\s*[^\n]*', library_line(n), t)
    # سطر «✅ N مورد في مكتبة عز كلها، في N مكتبة متخصصة.» — نفس الأرقام القديمة
    t = re.sub(r'✅[^\n]*مكتبة عز كلها[^\n]*', library_line(n), t)
    # «✅ N تصنيفًا فرعيًا في المكتبة كلها.» — التصنيفات مش من الأرقام المعتمدة
    t = re.sub(r'✅[^\n]*تصنيفًا فرعيًا[^\n]*', library_line(n), t)
    t = re.sub(r'المكتبة:\s*أكثر من[^\n]*', library_line(n), t)
    # القسم الإسلامي: الكابشن كان بيقول «١٢٨ مورد في ٢٠ تصنيف» — «مورد» مش
    # «مصدر متحقق»، و«تصنيف» مش «قسم». الصفحة بتقول «١٢٨ مصدرًا متحققًا في ٢٠
    # قسمًا»، فالكابشن بياخد نفس الصياغة ونفس الأرقام من الداتا (٣١ ديسمبر ٢٠٢٦).
    t = re.sub(r'\d+ مورد في \d+ تصنيف',
               f"{ar_digits(n['isl_verified'])} مصدرًا متحققًا في {ar_digits(n['isl_subs'])} قسمًا", t)
    # opportunities block
    t = re.sub(r'📖 \d+ أنواع من الفرص، \d+ فرصة موثقة:', f"📖 {n['opps_kinds']} أنواع من الفرص، {n['opps_total']} فرصة موثقة:", t)
    t = re.sub(r'✅ \d+ فرصة موثقة في بوابة الفرص\.', f"✅ {n['opps_total']} فرصة موثقة في بوابة الفرص.", t)
    # the same line also appears as "في مكتبة الفرص", which the rule above missed
    t = re.sub(r'✅ \d+ فرصة موثقة في مكتبة الفرص\.', f"✅ {n['opps_total']} فرصة موثقة في مكتبة الفرص.", t)
    if '🔹 دورات تدريبية.' in t or re.search(r'🔹 \d+ دورات تدريبية\.', t):
        t = re.sub(r'🔹 \d+ دورات تدريبية\.', f"🔹 {n['course']} دورات تدريبية.", t)
        t = re.sub(r'🔹 \d+ منح دراسية\.', f"🔹 {n['scholarship']} منح دراسية.", t)
        t = re.sub(r'🔹 \d+ برنامجا تدريب\.', f"🔹 {n['internship']} برنامجا تدريب.", t)
        if '🔹 وظيفة واحدة.' not in t and '🔹 وظائف.' not in t and n['job'] == 1:
            t = t.replace('🔹 برنامجا تدريب.', '🔹 برنامجا تدريب.\n🔹 وظيفة واحدة.')
    return t


def section_counts():
    """How many cards each library section actually has, straight from the view
    the site renders. A caption that quotes a section total ("78 موردًا في مكتبة
    البرمجة والتكنولوجيا") has to quote today's number, not the one it had when
    the slot was written."""
    try:
        with open(ROOT + '/resources.json', encoding='utf-8') as f:
            res = json.load(f)['resources']
    except OSError:
        return {}
    out = {}
    for r in res:
        sid = r.get('s')
        if sid:
            out[sid] = out.get(sid, 0) + 1
    return out


def rewrite_section(text, slug, counts):
    """Replace the per-section total for the section the post is about."""
    if not slug or slug not in counts:
        return text
    # سطر القسم هو اللي بيتغيّر، وسطر إجمالي المكتبة («في مكتبة عز كلها»)
    # لازم يفضل زي ما هو. قبل ٣٠ ديسمبر النمط كان بيمسك الاتنين: كابشن
    # «تطوير الذات» بقى فيه سطر ٢٧ مرتين وإجمالي ١١٠٦ اختفى خالص — نفس
    # الجملة «موردًا موثقًا في مكتبة» في السطرين. عشان كده: استثناء صريح
    # لإجمالي المكتبة، وتغيير أول سطر بس.
    return re.sub(r'✅ \d+ مورد(?:ًا)? موثقًا في مكتبة (?!عز كلها)[^.\n]+\.',
                  '✅ %d موردًا موثقًا في %s.' % (counts[slug], section_name(slug)),
                  text, count=1)


def section_name(slug):
    try:
        with open(ROOT + '/resources.json', encoding='utf-8') as f:
            for sec in json.load(f)['sections']:
                if sec.get('id') == slug:
                    return sec.get('title', slug)
    except OSError:
        pass
    return slug


AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو',
             'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
DATE_LINE = 'أرقام المكتبة بتاريخ'


def ar_date(iso):
    y, m, d = iso.split('-')
    return '%d %s %s' % (int(d), AR_MONTHS[int(m) - 1], y)


def with_date_line(text, iso_day):
    """Every caption carries the date its figures belong to."""
    line = '%s %s' % (DATE_LINE, ar_date(iso_day))
    if DATE_LINE in text:
        return re.sub(re.escape(DATE_LINE) + r'[^\n]*', line, text)
    return text.rstrip() + '\n\n' + line


def main():
    check = '--check' in sys.argv
    n = numbers()
    counts = section_counts()
    path = ROOT + '/data/post_queue.json'
    data = load(path)
    changed = 0
    for slot in data['slots']:
        if 'description' not in slot:
            continue
        # (١ يناير ٢٠٢٧) كابشن التهنئة نص محمد بالحرف: مفيش أرقام فيه، وسطر
        # «أرقام المكتبة بتاريخ …» تحته بيقلبها منشور مكتبة. الوسم صريح.
        if slot.get('greeting'):
            continue
        # the per-section line ("N موردًا موثقًا في مكتبة X") was never synced:
        # rewrite_section existed but nothing called it, so the queue kept the
        # count it was written with while the feed published a fresher one.
        # the link ends in `<section>.html`; without stripping it the slug never
        # matched a section id and both tools silently judged nothing.
        slug = (slot.get('link') or '').rstrip('/').split('/')[-1].replace('.html', '')
        text = rewrite_section(slot['description'], slug, counts)
        new = with_date_line(rewrite(text, n), slot.get('slot', '')[:10])
        # (٢ يناير ٢٠٢٧) بلوك الروابط الستة للمنشورات الدعائية بس — منشور
        # «مكتبة X» التعريفي إعلان، ومنشور «أداة اليوم» مش إعلان فبيفضل زي ما هو.
        if 'مش مجرد مكتبة إلكترونية' in new and 'youtube.com/@ezzlibraryai' not in new:
            blk = links_block()
            if blk:
                new = new.rstrip() + '\n\n' + blk + '\n'
        if new != slot['description']:
            changed += 1
            slot['description'] = new
        # (٢ يناير ٢٠٢٧، مراجعة الميديا) وصف يوتيوب كان بيتنشر بأرقام قديمة:
        # ٦ سجلات لسه بتقول «المكتبة كلها: 1105 موردًا … 17 مكتبة … 153 تصنيفًا»
        # بينما الكابشن بيقول السطر المعتمد. الرقم على قناة تانية برضه رقم منشور،
        # فبيتزامن من نفس المصدر — بلا بلوك الروابط (ده خاص بالفيسبوك).
        yt = slot.get('youtube_description')
        if yt:
            newyt = with_date_line(rewrite(rewrite_section(yt, slug, counts), n),
                                   slot.get('slot', '')[:10])
            if newyt != yt:
                changed += 1
                slot['youtube_description'] = newyt
    judged = sum(1 for slot in data['slots'] if slot.get('description'))
    if judged == 0:
        print('FAIL: مفيش كابشنات في الكيو — الفحص على صفر مدخلات مش نجاح', file=sys.stderr)
        return 1
    if check:
        print('FAIL' if changed else 'OK', f'{changed} caption(s) out of sync with the data ({judged} judged)')
        return 1 if changed else 0
    if changed:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    print(f'updated {changed} caption(s)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
