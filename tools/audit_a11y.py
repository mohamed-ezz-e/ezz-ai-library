#!/usr/bin/env python3
"""تدقيق إتاحة الوصول: كل صفحة فيها main#main، ورابط تخطّي، وملف a11y.js.

بوابة ألوان: أي قاعدة بتلوّن النص بالدهبي وتحدّد معاها خلفية فاتحة في نفس القاعدة
بترفض النشر — الدهبي #C8A45C على أبيض = ١٫٨٧:١، أقل من AA بكتير. البوابة بتمنع
القالب الغلط إنه يوصل للايف أصلًا.

كمان بوابة ألوان: أي قاعدة بتلوّن النص بالدهبي وتحدّد معاها خلفية فاتحة في نفس
القاعدة بترفض النشر — الدهبي #C8A45C على أبيض = ١٫٨٧:١، وده أقل من AA بكتير.
البوابة دي بتشتغل قبل النشر، فبتمنع القالب الغلط إنه يوصل لللايف أصلًا.

صفحات التحويل (law/*.html القديمة) وملف تحقق جوجل مستثنيين لأنهم مش صفحات محتوى.
التشغيل من جذر المستودع: python3 tools/audit_a11y.py
"""
import os
import re
import sys

SKIP = {'googlea0a53bc22ed3a2c7.html'}

# الدهبي بدرجاته الفاتحة: أي واحد فيهم على خلفية فاتحة بيدي أقل من ٢:١
# (--text-gold مش هنا: ده دهبي غامق ومعدّي، اتقاس ٤٫٩٠:١)
GOLD = re.compile(r'color\s*:\s*(?:#(?:C8A45C|c9a227|FFD400|B8903F|D4AF37)|var\(--(?:gold|gold-2|c-gold-400|c-gold-500)\))', re.I)
LIGHT_BG = re.compile(r'background(?:-color)?\s*:\s*(?:#(?:fff(?:fff)?|f[0-9a-f]{2,5})|rgb\(\s*2[0-5]\d|var\(--(?:bg-surface|bg-surface-2|paper|c-gold-050|golddim))', re.I)

# الدهبي بدرجاته: أي واحد فيهم على خلفية فاتحة بيدي أقل من ٢:١
GOLD = re.compile(r'color\s*:\s*(?:#(?:C8A45C|c9a227|FFD400|B8903F|D4AF37)|var\(--(?:gold|gold-2|c-gold-400|c-gold-500)\))', re.I)
# خلفية فاتحة: أبيض أو أي درجة فاتحة صريحة أو توكن سطح فاتح
LIGHT_BG = re.compile(r'background(?:-color)?\s*:\s*(?:#(?:fff(?:fff)?|f[0-9a-f]{2,5}|F[0-9A-F]{2,5})|rgb\(\s*2[0-5]\d|var\(--(?:bg-surface|bg-surface-2|paper|c-gold-050|golddim))', re.I)
# مجلد مصادر متنزّلة من برّه (مش صفحات من صفحاتنا) — استثناء صريح
SKIP_PREFIX = ('data/downloads/src/',)


def is_redirect(t):
    return 'http-equiv="refresh"' in t


def gold_on_light():
    """قواعد فيها لون نص دهبي + خلفية فاتحة في نفس البلوك.

    الفحص على مستوى القاعدة مش العنصر: لو اللون والخلفية الفاتحة متحددين في نفس
    القاعدة، فالعنصر ده هيطلع ١٫٨٧:١ على الأقل. أي حالة تانية (لون في قاعدة
    والخلفية موروثة) بيمسكها فحص axe على الصفحات الحيّة.
    """
    bad = []
    files = []
    html_blob = []
    for base, dirs, fs in os.walk('.'):
        if '.git' in base.split(os.sep):
            continue
        for f in fs:
            if f.endswith('.css') or f.endswith('.html'):
                rel = os.path.relpath(os.path.join(base, f), '.').replace(os.sep, '/')
                if rel.startswith(SKIP_PREFIX):
                    continue
                files.append(rel)
                if rel.endswith('.html'):
                    try:
                        html_blob.append(open(rel, encoding='utf-8').read())
                    except OSError:
                        pass
    haystack = '\n'.join(html_blob)

    def selector_is_used(sel):
        """القاعدة بتتحسب بس لو فيه عنصر فعلي في صفحة بيستخدمها.

        قاعدة في CSS محدش بيستخدمها مش عيب في الموقع، وبوابة بترفض عليها
        بتمنع النشر من غير سبب.
        """
        names = re.findall(r'[.#]([A-Za-z0-9_-]+)', sel)
        if not names:
            return True
        return any(('class="' in '') or (n in haystack) for n in names)

    for rel in files:
        try:
            t = open(rel, encoding='utf-8').read()
        except OSError:
            continue
        for m in re.finditer(r'([^{}]{1,120})\{([^{}]*)\}', t):
            sel, block = m.group(1).strip(), m.group(2)
            if GOLD.search(block) and LIGHT_BG.search(block) and selector_is_used(sel):
                bad.append((rel, sel))
    return bad


def gold_on_light():
    """قواعد فيها لون نص دهبي + خلفية فاتحة في نفس البلوك.

    الفحص على مستوى القاعدة: لو اللون والخلفية الفاتحة في نفس القاعدة، العنصر
    ده ١٫٨٧:١ على الأقل. الحالات اللي اللون فيها في قاعدة والخلفية موروثة
    بيمسكها axe على الصفحات الحيّة.
    """
    files, html_blob = [], []
    for base, dirs, fs in os.walk('.'):
        if '.git' in base.split(os.sep):
            continue
        for f in fs:
            if not (f.endswith('.css') or f.endswith('.html')):
                continue
            rel = os.path.relpath(os.path.join(base, f), '.').replace(os.sep, '/')
            if rel.startswith(SKIP_PREFIX):
                continue
            files.append(rel)
            if f.endswith('.html'):
                try:
                    html_blob.append(open(rel, encoding='utf-8').read())
                except OSError:
                    pass
    haystack = '\n'.join(html_blob)

    def used(sel):
        """القاعدة بتتحسب بس لو فيه عنصر فعلي بيستخدمها — قاعدة ميتة مش عيب."""
        names = re.findall(r'[.#]([A-Za-z0-9_-]+)', sel)
        return True if not names else any(n in haystack for n in names)

    bad = []
    for rel in files:
        try:
            t = open(rel, encoding='utf-8').read()
        except OSError:
            continue
        for m in re.finditer(r'([^{}]{1,120})\{([^{}]*)\}', t):
            sel, block = m.group(1).strip(), m.group(2)
            if GOLD.search(block) and LIGHT_BG.search(block) and used(sel):
                bad.append((rel, sel))
    return bad


def main():
    no_main, no_skip, no_js, bad_target, nested = [], [], [], [], []
    pages = 0
    for base, dirs, files in os.walk('.'):
        if '.git' in base.split(os.sep):
            continue
        for f in files:
            if not f.endswith('.html') or f in SKIP:
                continue
            rel = os.path.relpath(os.path.join(base, f), '.').replace(os.sep, '/')
            if rel.startswith(SKIP_PREFIX):
                continue
            p = os.path.join(base, f)
            t = open(p, encoding='utf-8').read()
            if is_redirect(t):
                continue
            pages += 1
            if not re.search(r'<main[^>]*id="main"', t):
                no_main.append(p)
            m = re.search(r'<a class="skip" href="#([^"]+)"', t)
            if not m:
                no_skip.append(p)
            elif m.group(1) != 'main':
                bad_target.append(p)
            if 'a11y.js' not in t:
                no_js.append(p)
            if len(re.findall(r'<main\b', t)) > 1:
                nested.append(p)
    print('pages: %d | no main#main: %d | no skip link: %d | skip target wrong: %d | no a11y.js: %d | extra main: %d'
          % (pages, len(no_main), len(no_skip), len(bad_target), len(no_js), len(nested)))
    for label, lst in (('no main', no_main), ('no skip', no_skip), ('wrong target', bad_target),
                       ('no a11y.js', no_js), ('extra main', nested)):
        for p in lst[:8]:
            print('  %s: %s' % (label, p))
    gold_light = gold_on_light()
    if gold_light:
        print('gold text on a light background: %d' % len(gold_light))
        for where, sel in gold_light[:8]:
            print('  %s :: %s' % (where, sel[:70]))

    return 1 if (no_main or no_skip or bad_target or no_js or nested or gold_light) else 0


if __name__ == '__main__':
    sys.exit(main())
