#!/usr/bin/env python3
"""Put the cards in the HTML itself, so a crawler, an agent or a link preview
that never runs JavaScript still sees the list.

Before this, /catalog/s/law shipped 371 bytes of HTML and the browser built 45
cards; /ai shipped 467 bytes and the browser built 188. Search engines, social
previews and any reader without JS saw an empty page.

The static cards carry the facts a reader needs — the id, the name, the
description, the provider, the verification date and the original link. The
page's own script still runs afterwards and renders the full card (details,
filters, share buttons), so nothing is lost and nothing is duplicated: the
script replaces the container's content.

Usage (repo root):
  python3 tools/prerender_lists.py            # write the cards into the pages
  python3 tools/prerender_lists.py --check    # fail if a page is out of date
"""
import datetime
import html
import json
import os
import re
import sys

CATALOG = 'catalog/data/catalog.json'
RESOURCES = 'resources.json'


AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
             'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']


def ar_date(iso):
    """ISO stays in the data; the card shows the Arabic date the readers use."""
    try:
        d = datetime.date.fromisoformat((iso or '')[:10])
    except ValueError:
        return str(iso or '')
    ar = lambda n: str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))
    return '%s %s %s' % (ar(d.day), AR_MONTHS[d.month - 1], ar(d.year))


def esc(s):
    return html.escape(str(s or ''), quote=True)


def load(path):
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


PLACEHOLDERS = {'غير محدد', 'عالمي / غير محدد', 'غير معروف', 'unknown', '—', '-'}


def mng(x):
    """«عالمي / غير محدد» مش قيمة: الحقل يختفي بدل ما يتحوّل لنص بديل."""
    s = ('' if x is None else str(x)).strip()
    if not s or s in PLACEHOLDERS or 'غير محدد' in s or 'غير معروف' in s:
        return ''
    return s


ISO_IN_TEXT = re.compile(r'\b(20\d{2})-(\d{1,2})-(\d{1,2})\b')


def ar_dates(text):
    """التاريخ في نص الكارت عربي زي باقي الصفحة، والـISO يفضل في الداتا بس.
    المولّد هو اللي بيحوّل، مش الملف المولّد — عشان أي chain يعيد نفس الشكل."""
    def _sub(m):
        try:
            return ar_date('%s-%02d-%02d' % (m.group(1), int(m.group(2)), int(m.group(3))))
        except (ValueError, IndexError):
            return m.group(0)
    return ISO_IN_TEXT.sub(_sub, text or '')


COST_STATE_AR = {'A': 'مجاني بالكامل', 'B': 'مجاني بدون تسجيل', 'C': 'مجاني مع تسجيل',
                'D': 'مجاني بحدود', 'E': 'مفتوح المصدر', 'F': 'مفتوح الوصول',
                'G': 'تجربة مجانية مؤقتة', 'H': 'مدفوع',
                'U': 'السعر غير مؤكد — راجع الموقع'}

def cat_card(r):
    """A static catalog card: the same identity and the same facts as the
    scripted one, without the interactive parts."""
    link = r.get('url') or ''
    bits = []
    # (٢٩ ديسمبر) الشارة بتطلع من cost_state — نفس الحقل اللي بيغذّي البيانات.
    # قبل كده البطاقة كانت بتقول «مجاني جزئيًا» وسجل U، وده تناقض على نفس البطاقة.
    _cs = r.get('cost_state')
    if _cs and COST_STATE_AR.get(_cs):
        bits.append('<span class="cost-chip" data-cost-state="%s">%s</span>' % (esc(_cs), esc(COST_STATE_AR[_cs])))
    for _k in ('provider', 'sub', 'country_ar', 'lang_ar'):
        _v = mng(r.get(_k))
        if _v:
            bits.append(esc(_v))
    meta = '<span class="sep">·</span>'.join(bits)
    # A record whose link is not working must not look like the rest: the reader
    # clicks a dead link and blames the library. The state is written in words
    # inside the badge (not colour alone), and the reason rides on title and
    # aria-label so a screen reader hears it too. The link itself stays as it is.
    state = r.get('status3') or 'works'
    reason = (r.get('notes') or r.get('link_detail') or '').strip()
    short = re.sub(r'\s+', ' ', reason)[:160]
    badge = ''
    if state in ('review', 'down', 'recheck'):
        label = {'down': 'متوقف', 'recheck': 'إعادة فحص'}.get(state, 'قيد المراجعة')
        cls = {'down': 'badge-down', 'recheck': 'badge-recheck'}.get(state, 'badge-review')
        badge = '<span class="pill %s" title="%s" aria-label="%s: %s">%s</span>' % (
            cls, esc(short), label, esc(short), label)
    # الترخيص غير المسجّل بيبان على البطاقة، مش في البيانات بس (قاعدة بوابة المصدر)
    if (r.get('license') or '') == 'unrecorded':
        badge += ('<span class="pill badge-license" title="الترخيص غير مسجل" '
                  'aria-label="الترخيص غير مسجل">الترخيص غير مسجل</span>')
    # حدود المجانية: بنعرض بس اللي متأكدين منه — unknown ما بياخدش وسم عشان مايبقاش ادعاء
    if r.get('card_required') == 'yes':
        badge += ('<span class="pill badge-card" title="بيطلب كارت بنكي عند التسجيل" '
                  'aria-label="بيطلب كارت">بيطلب كارت</span>')
    elif r.get('card_required') == 'no':
        badge += ('<span class="pill badge-nocard" title="مش بيطلب كارت" '
                  'aria-label="بلا كارت">بلا كارت</span>')
    # (٣١ ديسمبر) مستوى المراجعة بكلمات الزائر: «رابط متحقق» · «مصدر مفتوح» ·
    # «مراجعة بشرية». الزائر بيفهم الفرق — أحسن من وسم «متحقق» المبهم.
    _lvl = {'link_checked': 'الرابط شغال', 'source_opened': 'مصدر مفتوح',
            'human_reviewed': 'مراجعة آلية بدليل'}.get(r.get('review_level'))
    if _lvl:
        badge += ('<span class="pill badge-level" title="مستوى المراجعة: %s" '
                  'aria-label="مستوى المراجعة: %s">%s</span>' % (_lvl, _lvl, _lvl))
    # «محكم مفتوح الوصول»: الوسم بيتحط بس للسجلات اللي موقعها نفسه قال الاتنين
    if r.get('peer_oa'):
        badge += ('<span class="pill" title="محكم ومفتوح الوصول — متحقق من موقع المجلة" '
                  'aria-label="محكم مفتوح الوصول">محكم مفتوح الوصول</span>')
    if r.get('tier_kind') == 'trial':
        badge += ('<span class="pill badge-trial" title="تجربة مش خطة مجانية دائمة" '
                  'aria-label="تجربة">تجربة</span>')
    if r.get('notes'):
        note = '<p class="rec-note">%s</p>' % esc(ar_dates(r['notes']))
    elif state != 'works' and reason:
        note = '<p class="rec-note">%s</p>' % esc(ar_dates(reason))
    else:
        note = ''
    if r.get('evidence_url'):
        # (٢ يناير ٢٠٢٧، main) الوسم كان بيكتب أي دليل كأنه «نسخة مؤرشفة» — وده
        # كذب على الزائر لسجل دليله صفحة حيّة على موقع المصدر. الأرشيف ليه نصه،
        # والصفحة الحيّة ليها نصها، والتاريخ هو تاريخ القراءة.
        _ev = r['evidence_url']
        _when = r.get('evidence_date') or r.get('evidence_checked') or ''
        _when_ar = (' (%s)' % esc(ar_date(_when))) if _when else ''
        if 'web.archive.org' in _ev:
            note += ('<div class="rec-arch ev"><a href="%s" target="_blank" rel="noopener nofollow">'
                     'دليل التحقق: نسخة مؤرشفة%s</a> <small>بتاريخ النسخة — الأرشيف مش دليل إن الرابط شغال دلوقتي</small></div>'
                     % (esc(_ev), _when_ar))
        else:
            note += ('<div class="rec-arch ev"><a href="%s" target="_blank" rel="noopener nofollow">'
                     'دليل التحقق: صفحة من المصدر%s</a> <small>الصفحة اتقرأت من موقع المصدر نفسه — مش نسخة أرشيف</small></div>'
                     % (esc(_ev), _when_ar))
    # (١ يناير ٢٠٢٧، main) نفس بادج الفهرس بالظبط، من نفس ev_class المحسوب في
    # gen_views — الصفحة اللي بيشوفها الزائر لازم تقول «بلا دليل» على السجل اللي
    # محدش فتحله مصدر، مش تسيبه يبان متحقق.
    def ev_badge(r):
        cls = r.get('ev_class')
        if cls == 'no-evidence':
            return '<span class="sep">·</span><span class="pill pill-empty" title="%s">بلا دليل</span>' % esc(r.get('ev_reason') or 'مفيش دليل مسجّل')
        if cls == 'shallow':
            return '<span class="sep">·</span><span class="pill pill-partial" title="%s">دليل ناقص</span>' % esc(r.get('ev_reason') or '')
        return ''

    # one part per line on purpose: a card whose date changes must not rewrite
    # the whole container line in every diff
    return (
        '<article class="rec" id="%s" data-sec="%s" data-prerendered="1">\n'
        '<div class="rec-h"><span class="rec-id">%s</span><h3>%s</h3></div>\n'
        '%s\n'
        '%s\n'
        '%s\n'
        '<div class="rec-foot">%s<span class="sep">·</span>\n'
        '<span>آخر فحص للرابط: %s</span>%s%s</div>\n'
        '</article>\n'
    ) % (
        esc(r.get('id')), esc(r.get('sec')), esc(r.get('id')), esc(r.get('name')),
        ('<p class="rec-desc">%s</p>' % esc(r.get('desc'))) if r.get('desc') else '',
        ('<div class="rec-meta">%s</div>' % (meta + ev_badge(r))) if meta else '',
        note,
        ('<a href="%s" target="_blank" rel="noopener nofollow">%s</a>' % (
            esc(link), esc(re.sub(r'^https?://', '', link).rstrip('/')))) if link else '<span>بلا رابط خارجي</span>',
        esc(ar_date(r.get('checked')) if r.get('checked') else ''),
        badge,
        # صفحة السجل الثابتة /r/<ID> — موجودة بس للسجلات اللي اتنشرت لها صفحة
        ('<a class="rec-page" href="/r/%s">صفحة السجل</a>' % esc(r.get('id')))
        if os.path.exists(os.path.join('r', '%s.html' % (r.get('id') or ''))) else '',
    )


def lib_card(r):
    """A static library card: name, English name, description, the free tier and
    the link — everything the reader needs before any script runs."""
    _LVL = {'link_checked': 'الرابط شغال', 'source_opened': 'مصدر مفتوح',
            'human_reviewed': 'مراجعة آلية بدليل'}
    tags = ''.join('<span class="tag">%s</span>' % esc(t) for t in
                   [r.get('f'), r.get('t'), r.get('l'), _LVL.get(r.get('rl'))] if t)
    return (
        '<article class="rcard" data-id="%s" data-sec="%s" data-prerendered="1">'
        '<div class="rcard-top"><h3>%s<small>%s</small></h3></div>'
        '<p>%s</p>'
        '<div class="tags">%s</div>'
        '<div class="rcard-foot"><a class="btn btn-primary" href="%s" target="_blank" rel="noopener noreferrer">فتح المصدر ↗</a></div>'
        '</article>'
    ) % (
        esc(r.get('id')), esc(r.get('s')), esc(r.get('n')), esc(r.get('e')),
        esc(r.get('d')), tags, esc(r.get('u')),
    )


PRERENDERED = re.compile(r'<article\b[^>]*data-prerendered="1"[^>]*>.*?</article>', re.S)


def strip_prerendered(text):
    """Remove any cards a previous run wrote, so a rerun can never stack a
    second copy on top of the first (that is how a 45-card page became 133)."""
    return PRERENDERED.sub('', text)


def insert_cards(text, container, cards):
    """Put the cards directly inside the container, right after its open tag."""
    i = text.find(container)
    if i < 0:
        return text
    j = i + len(container)
    return text[:j] + cards + text[j:]


def fill(html_text, container_re, cards):
    """Replace whatever is inside the list container with the static cards.

    الإغلاق لازم يكون `</div>` **المطابق** للحاوية، مش أول `</div>` بعدها.
    قبل كده كان بيقفل على أول واحد، فالكروت القديمة كانت بتفضل بعد الكروت
    الجديدة — وده اللي كان بيعمل ١٣٥٤ سطر فاضي + كروت مكررة في كل تشغيل.
    """
    m = re.search(container_re, html_text)
    if not m:
        return None
    start, open_tag = m.start(), m.group(0)
    depth = 1
    for t in re.finditer(r'<(/?)div\b[^>]*>', html_text[m.end():], re.I):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            close_at = m.end() + t.start()
            return (html_text[:start] + open_tag + ''.join(cards).rstrip('\n')
                    + html_text[close_at:])
    return None


CODE_TOKENS = ('global', 'ar', 'en', 'unknown')
META_RE = re.compile(r'(<div class="rec-meta">)(.*?)(</div>)', re.S)


def scrub_meta_codes(text):
    """أكواد الدولة/اللغة (global/en/ar) مش نص للزائر: بتتشال من سطر الميتا."""
    def fix(m):
        inner = m.group(2)
        for tok in CODE_TOKENS:
            inner = inner.replace('<span class="sep">·</span>%s' % tok, '')
            inner = inner.replace('%s<span class="sep">·</span>' % tok, '')
        return m.group(1) + inner + m.group(3)
    return META_RE.sub(fix, text)


STATUS = {'live': ('متاح', 'pill-live'),
          'partial': ('روابط مفحوصة فقط', 'pill-partial'),
          'empty': ('قيد التعبئة', 'pill-empty')}


def sec_card(sec):
    """نفس كارت القسم اللي catalog.js بيرسمه — بس في الـHTML وقت البناء.

    السبب (٣١ ديسمبر ٢٠٢٦): /catalog/ كانت بتفتح بـ٢٦ قسم فاضي، والجافاسكريبت
    بيرسمهم بعد التحميل، فكل حاجة تحتهم بتنزلق — CLS ٠٫٣٣٣ (الميزانية ٠٫١).
    الكروت في الـHTML = مفيش إزاحة، والزائر اللي من غير JS يشوف الأقسام كمان.
    """
    st = STATUS.get(sec.get('status') or '', ('', 'pill-partial'))
    count = sec.get('count') or 0
    foot = ('<span class="cnt">%s</span> مصدرًا' % ar_num(count)) if count else 'لا مصادر منشورة'
    return ('<a class="sec-card" href="s/%s.html"><span class="num">%s</span>'
            '<h3>%s</h3><p>%s</p><div class="foot">%s<span class="sep">·</span>'
            '<span class="pill %s">%s</span></div></a>'
            % (esc(sec.get('slug') or ''), ar_num(sec.get('n') or 0), esc(sec.get('title') or ''),
               esc(sec.get('desc') or ''), foot, st[1], esc(st[0])))


def ar_num(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def process_catalog_home(root, write=True):
    """كروت الأقسام في /catalog/ نفسها، بدل ما تترسم بعد التحميل."""
    page = os.path.join(root, 'catalog', 'index.html')
    if not os.path.exists(page):
        return 0
    cat = load(os.path.join(root, CATALOG))
    cards = ''.join(sec_card(s) for s in cat.get('sections') or [])
    if not cards:
        return 0
    html_text = open(page, encoding='utf-8').read()
    new = fill(html_text, r'<div class="secgrid" id="secgrid">', [cards])
    if new is None or new == html_text:
        return 0
    if write:
        open(page, 'w', encoding='utf-8').write(new)
    return len(cat.get('sections') or [])


def process_catalog(root):
    try:
        cat = load(os.path.join(root, CATALOG))
    except OSError:
        return 0, []
    by_sec = {}
    for r in cat.get('records') or []:
        by_sec.setdefault(r.get('sec'), []).append(r)
    written, problems = 0, []
    for sec in cat.get('sections') or []:
        slug, key = sec.get('slug'), sec.get('key')
        page = os.path.join(root, 'catalog', 's', '%s.html' % slug)
        if not slug or not os.path.exists(page):
            continue
        records = by_sec.get(key) or []
        text = open(page, encoding='utf-8').read()
        text = strip_prerendered(text)
        new = insert_cards(text, '<div class="recs" id="recs">',
                           ''.join(cat_card(r) for r in records))
        # strip_prerendered بيشيل الكروت ويسيب أسطرها الفاضية جوه الحاوية فبتتراكم
        new = re.sub(r'\n{3,}', r'\n\n', new)
        new = scrub_meta_codes(new)
        if new == text and records:
            problems.append(page)
        elif new != text:
            open(page, 'w', encoding='utf-8').write(new)
            written += 1
    return written, problems


def process_library(root):
    try:
        lib = load(os.path.join(root, RESOURCES))
    except OSError:
        return 0, []
    by_sec = {}
    for r in lib.get('resources') or []:
        by_sec.setdefault(r.get('s'), []).append(r)
    written, problems = 0, []
    for sid, records in by_sec.items():
        page = os.path.join(root, '%s.html' % sid)
        if not os.path.exists(page):
            continue
        text = open(page, encoding='utf-8').read()
        text = strip_prerendered(text)
        new = insert_cards(text, '<div class="grid-cards" id="grid">',
                           ''.join(lib_card(r) for r in records))
        new = re.sub(r'\n{3,}', r'\n\n', new)
        if new == text:
            problems.append(page)
        else:
            open(page, 'w', encoding='utf-8').write(new)
            written += 1
    return written, problems


def main(argv):
    check = '--check' in argv
    root = next((a for a in argv[1:] if not a.startswith('--')), '.')
    os.chdir(root)
    # كروت الأقسام في /catalog/ نفسها — نفس فكرة صفحات القوائم: المحتوى في الـHTML.
    home = process_catalog_home('.', write=not check)
    if check:
        # a dry run: everything must already be in place
        before = {}
        for p in ('catalog/s', '.'):
            pass
        written_c, prob_c = process_catalog_dry()
        written_l, prob_l = process_library_dry()
        bad = written_c + written_l
        if home:
            bad = bad + ['catalog/index.html (كروت الأقسام مش في الـHTML)']
        if bad:
            print('FAIL  %d list page(s) carry no cards in their HTML: %s' % (len(bad), ', '.join(bad[:6])))
            return 1
        print('PASS  every list page ships its cards in the HTML')
        return 0
    wc, pc = process_catalog('.')
    wl, pl = process_library('.')
    print('prerendered %d catalog page(s) and %d library page(s)' % (wc, wl))
    if home:
        print('catalog home: %d بطاقة قسم اتكتبت في الـHTML' % home)
    for p in (pc + pl)[:8]:
        print('  no cards written for', p)
    return 0


def _needs_work(page, container_re, count):
    """A page needs work when it does not carry one static card per record."""
    text = open(page, encoding='utf-8').read()
    if not re.search(container_re, text, re.S):
        return False
    return text.count('data-prerendered="1"') < count


def process_catalog_dry():
    bad = []
    try:
        cat = load(CATALOG)
    except OSError:
        return bad, []
    by_sec = {}
    for r in cat.get('records') or []:
        by_sec.setdefault(r.get('sec'), []).append(r)
    for sec in cat.get('sections') or []:
        page = 'catalog/s/%s.html' % sec.get('slug')
        if not os.path.exists(page):
            continue
        n = len(by_sec.get(sec.get('key')) or [])
        if _needs_work(page, r'<div class="recs" id="recs">.*?</div>', n):
            bad.append(page)
    return bad, []


def process_library_dry():
    bad = []
    try:
        lib = load(RESOURCES)
    except OSError:
        return bad, []
    by_sec = {}
    for r in lib.get('resources') or []:
        by_sec.setdefault(r.get('s'), []).append(r)
    for sid, records in by_sec.items():
        page = '%s.html' % sid
        if not os.path.exists(page):
            continue
        if _needs_work(page, r'<div class="grid-cards" id="grid">.*?</div>', len(records)):
            bad.append(page)
    return bad, []


if __name__ == '__main__':
    sys.exit(main(sys.argv))
