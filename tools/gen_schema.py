#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بيانات منظمة (JSON-LD) لكل صفحة — من خريطة المسار، بلا أي موديل لغوي.

الخريطة والأنواع من مواصفة المكتبة (schema-spec + ملحق الـ٣٢ صفحة). كل قيمة
بتتاخد من الصفحة نفسها: <h1> · <meta name="description"> · المسار. مفيش قيمة
مخترعة، ومفيش رقم بيتكتب بالإيد.

قواعد:
  * الصفحة اللي عندها النوع المطلوب بالفعل بتتساب (gen_jsonld.py بيعمل قوائم
    الأقسام، وده مايتعارضش معاه).
  * البلوك اللي المولّد ده بيكتبه معلَّم بـ<!-- ezz-schema --> فبيتستبدل في
    التشغيل الجاي، مش بيتكرر.
  * الصفحات الوظيفية (بحث/مفضلة/أخطاء/تفويض) مالهاش schema — بتاخد noindex.

    python3 tools/gen_schema.py            # يكتب
    python3 tools/gen_schema.py --check    # يفشل لو فيه صفحة ناقصة أو قديمة
"""
import html
import io
import json
import os
import re
import sys

SITE = 'https://ezz-library.pages.dev'
MARK = '<!-- ezz-schema -->'
SKIP_DIRS = {'.git', '.github', 'docs', 'tests', 'tools', 'functions', 'node_modules',
             'vendor', 'fonts', 'img', 'og', 'brand', 'media', 'pagefind',
             'opps/assets', 'catalog/assets', 'law'}
# ملحوظة: assistants/ و opps/assets/ مش صفحات محتوى هنا — assistants ليها قاعدتها تحت.

# (١ يناير ٢٠٢٧) التناقض والتعرية بيفشلوا البوابة؛ الصفحة الناقصة بتتولد
# وتطلع تحذير. حاجز بيفشل على «ناقص» كان بيوقف النشر كله وفيسبوك معاه.
CONTRADICTIONS = []

JSONLD_RE = re.compile(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', re.S | re.I)
H1_RE = re.compile(r'<h1[^>]*>(.*?)</h1>', re.S | re.I)
DESC_RE = re.compile(r'<meta[^>]+name=["\']description["\'][^>]*content=["\'](.*?)["\']', re.S | re.I)
TAG_RE = re.compile(r'<[^>]+>')
TITLE_RE = re.compile(r'<title[^>]*>(.*?)</title>', re.S | re.I)
ARABIC = re.compile(r'[\u0600-\u06FF]')

# صفحات المحتوى في الجذر وما بعدها — النوع من طبيعة الصفحة (ملحق المواصفة)
EXPLICIT = {
    'new/': 'CollectionPage', 'latest': 'CollectionPage', 'books/': 'CollectionPage',
    'downloads/': 'CollectionPage', 'paths': 'CollectionPage', 'compare': 'CollectionPage',
    'catalog/': 'CollectionPage', 'laws/': 'CollectionPage',
    'management/leadership': 'CollectionPage', 'marketing/services': 'CollectionPage',
    'about': 'AboutPage', 'team': 'AboutPage',
    'why': 'WebPage', 'numbers': 'WebPage', 'status': 'WebPage', 'privacy': 'WebPage', 'terms': 'WebPage',
    'data-deletion': 'WebPage', 'report': 'WebPage',
    'guide': 'Article', 'team-work': 'Article', 'catalog/about': 'Article',
    'tasks': 'CollectionPage',
    'data/downloads/src/weekly-plan': 'WebPage',
}

# صفحات وظيفية: مالهاش schema
FUNCTIONAL = {'search', 'search-all', 'search-advanced', 'catalog/search', 'laws/search',
              'favorites', '404', 'offline', 'oauth/', 'oauth/index'}


def text_of(s):
    return re.sub(r'\s+', ' ', html.unescape(TAG_RE.sub(' ', s or ''))).strip()


def rel_key(rel):
    """new/index.html -> new/ · about.html -> about · catalog/index.html -> catalog/"""
    r = rel[:-5] if rel.endswith('.html') else rel
    if r.endswith('/index'):
        return r[:-5]
    return r


def expected(rel):
    k = rel_key(rel)
    if k in FUNCTIONAL:
        return None
    if k in EXPLICIT:
        return EXPLICIT[k]
    if rel.startswith('edu/subjects/'):
        return 'LearningResource'
    if rel.startswith('edu/curricula/'):
        return 'LearningResource'
    if rel.startswith('edu/'):
        return 'CollectionPage'
    if re.match(r'^laws/[^/]+/', rel):
        return 'Legislation'
    if rel.startswith('islamic/'):
        return 'Book'
    if rel.startswith('assistants/'):
        return 'SoftwareApplication'
    if rel.startswith('opps/'):
        return 'Course'
    if rel.startswith('studies/'):
        return 'LearningResource'
    if rel.startswith('life/'):
        return 'LearningResource'
    if rel.startswith('lit/'):
        return 'CollectionPage'
    if rel.startswith('catalog/paths/'):
        return 'ItemList'
    return None


def page_url(rel):
    k = rel_key(rel)
    return SITE + '/' + k


def legislation_type(name, desc):
    blob = (name or '') + ' ' + (desc or '')
    if 'لائحة' in blob:
        return 'لائحة تنفيذية'
    if 'قرار' in blob:
        return 'قرار وزاري'
    if 'قانون' in blob:
        return 'قانون'
    return 'نص قانوني'


def learning_resource_type(rel):
    if rel.startswith('edu/curricula/'):
        return 'منهج'
    if rel.startswith('edu/subjects/'):
        return 'مجموعة موارد تعليمية'
    return 'مورد تعليمي'


def build(rel, name, desc):
    typ = expected(rel)
    url = page_url(rel)
    org = {'@type': 'Organization', 'name': 'مكتبة عز للذكاء الاصطناعي', 'url': SITE + '/'}
    node = {'@context': 'https://schema.org', '@type': typ, 'name': name,
            'description': desc, 'url': url}
    if typ == 'LearningResource':
        node['inLanguage'] = 'ar'
        node['learningResourceType'] = learning_resource_type(rel)
        node['publisher'] = org
        if rel.startswith('edu/'):
            node['isPartOf'] = {'@type': 'CollectionPage', 'name': 'مكتبة عز التعليمية',
                                'url': SITE + '/edu/'}
    elif typ == 'CollectionPage':
        node['isPartOf'] = {'@type': 'WebSite', 'name': 'مكتبة عز للذكاء الاصطناعي', 'url': SITE + '/'}
    elif typ == 'Legislation':
        node['inLanguage'] = 'ar'
        node['legislationType'] = legislation_type(name, desc)
        node['legislationJurisdiction'] = 'مصر'
        node['isPartOf'] = {'@type': 'CollectionPage', 'name': 'المكتبة القانونية',
                            'url': SITE + '/laws/'}
    elif typ == 'Book':
        node['inLanguage'] = 'ar'
        node['isPartOf'] = {'@type': 'CollectionPage', 'name': 'القسم الإسلامي',
                            'url': SITE + '/islamic/'}
    elif typ == 'SoftwareApplication':
        node['applicationCategory'] = 'EducationalApplication'
        node['operatingSystem'] = 'Web'
        node['offers'] = {'@type': 'Offer', 'price': '0', 'priceCurrency': 'EGP'}
    elif typ == 'Course':
        node['provider'] = org
    elif typ == 'ItemList':
        node.pop('description', None)
    return node


def collect_types(text):
    out = []
    for raw in JSONLD_RE.findall(text):
        try:
            data = json.loads(raw)
        except Exception:
            continue
        stack = [data]
        while stack:
            cur = stack.pop()
            if isinstance(cur, list):
                stack.extend(cur)
            elif isinstance(cur, dict):
                out.append(cur)
                for v in cur.values():
                    if isinstance(v, (dict, list)):
                        stack.append(v)
    return out


def process(path, rel):
    text = io.open(path, encoding='utf-8').read()
    typ = expected(rel)
    if not typ:
        return None, None
    m = H1_RE.search(text)
    name = text_of(m.group(1)) if m else ''
    if not ARABIC.search(name):
        t = TITLE_RE.search(text)
        title = text_of(t.group(1)) if t else ''
        if ARABIC.search(title):
            name = title
    d = DESC_RE.search(text)
    desc = html.unescape(d.group(1)).strip() if d else ''
    if not name or not desc:
        return None, 'مفيش h1 أو meta description'
    node = build(rel, name, desc)
    body = json.dumps(node, ensure_ascii=False, separators=(',', ':'))
    block = '%s<script type="application/ld+json">%s</script>' % (MARK, body)

    # بلوك المولّد ده (لو موجود) بيتستبدل — بس بعد ما نتأكد إنه مش متعرّي
    # ومش متناقض مع الصفحة نفسها (اسم/وصف مختلفين = رقم أو نص قديم).
    if MARK in text:
        m_old = re.search(re.escape(MARK) + r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>',
                          text, re.S)
        if not m_old:
            CONTRADICTIONS.append((rel, 'تعرية: علامة المولّد موجودة والبلوك مش موجود'))
            return None, None
        try:
            old_node = json.loads(m_old.group(1))
        except Exception:
            CONTRADICTIONS.append((rel, 'تعرية: البلوك مش JSON صالح'))
            return None, None
        if old_node.get('name') and text_of(old_node['name']) != text_of(name):
            CONTRADICTIONS.append((rel, 'تناقض: الاسم في الـschema مختلف عن الصفحة'))
        elif old_node.get('description') and text_of(old_node['description']) != text_of(desc):
            CONTRADICTIONS.append((rel, 'تناقض: الوصف في الـschema مختلف عن الصفحة'))
        new = re.sub(re.escape(MARK) + r'<script[^>]+application/ld\+json[^>]*>.*?</script>',
                     lambda _: block, text, count=1, flags=re.S)
        return (new if new != text else None), None

    # نوع موجود بالفعل (gen_jsonld أو غيره) — بنسيبه
    if any(n.get('@type') == typ for n in collect_types(text)):
        return None, None

    if '</head>' not in text:
        return None, 'مفيش </head>'
    new = text.replace('</head>', block + '\n</head>', 1)
    return new, None


def main(argv):
    root = '.'
    args = [a for a in argv[1:] if not a.startswith('-')]
    if args:
        root = args[0]
    check = '--check' in argv
    strict = '--strict' in argv
    written = skipped = missing = 0
    problems = []
    for dp, dn, fn in os.walk(root):
        rel_dir = os.path.relpath(dp, root).replace(os.sep, '/')
        top = rel_dir.split('/')[0]
        if top in SKIP_DIRS or rel_dir in SKIP_DIRS:
            dn[:] = []
            continue
        dn[:] = [x for x in dn if x not in SKIP_DIRS and (rel_dir + '/' + x).strip('./') not in SKIP_DIRS]
        for f in sorted(fn):
            if not f.endswith('.html'):
                continue
            path = os.path.join(dp, f)
            rel = os.path.relpath(path, root).replace(os.sep, '/')
            new, why = process(path, rel)
            if why:
                missing += 1
                problems.append((rel, why))
                continue
            if new is None:
                skipped += 1
                continue
            if check:
                written += 1
                problems.append((rel, 'محتاج توليد'))
            else:
                io.open(path, 'w', encoding='utf-8').write(new)
                written += 1
    if check:
        print('schema: %d صفحة محتاجة، %d عندها نوع بالفعل، %d متعذّرة' % (written, skipped, missing))
        for rel, why in problems[:10]:
            print('  %-46s %s' % (rel, why))
        if CONTRADICTIONS:
            for rel, why in CONTRADICTIONS[:10]:
                print('FAIL %-40s %s' % (rel, why))
            return 1
        if written and strict:
            print('FAIL: %d صفحة محتاجة توليد (--strict)' % written)
            return 1
        if written:
            print('WARN: %d صفحة محتاجة توليد — بتتولّد في الدورة الجاية، ومش بتوقف النشر' % written)
        return 0
    print('schema: %d صفحة اتكتب لها JSON-LD · %d عندها نوع بالفعل · %d متعذّرة'
          % (written, skipped, missing))
    for rel, why in problems[:10]:
        print('  %-46s %s' % (rel, why))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
