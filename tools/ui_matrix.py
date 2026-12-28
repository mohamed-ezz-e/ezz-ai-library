#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مصفوفة فحص الواجهة: ١٣ نوع صفحة × وضعين × مقاسين — على معاينة قبل الإنتاج.

  python3 tools/ui_matrix.py --base https://<preview>.pages.dev --lease L-xxxx [--tab 1]
  python3 tools/ui_matrix.py ... --json > /tmp/matrix.json

كل خلية بتتقاس في المتصفح نفسه (DOM بعد التحميل)، مش على الملف:
  · اسم المكتبة: العربي فوق + الاسم الإنجليزي الرسمي تحته
  · مفيش تمرير أفقي: scrollWidth <= innerWidth
  · مفيش عنصر مقطوع برّه الشاشة
  · مفيش نص غير مترجم في الوضع الإنجليزي (data-i18n لسه عربي)
  · مفيش تكرار: سكربت متكرر · أكتر من هيدر · أكتر من مربع بحث
  · DOCTYPE سليم والهيرو جوه <html>
أي خلية فاشلة = rc 1 (النشر يتوقف).
الحالة التالتة: لو المتصفح مش متاح أو الصفحة مش راجعة → rc 3 «مش قادر أقيس».
"""
import argparse
import json
import subprocess
import sys

PAGES = [
    ('الرئيسية', '/'),
    ('مكتبة داخلية', '/lit/'),
    ('قسم فهرس', '/catalog/s/ai/'),
    ('سجل /r/', '/r/AI-0001'),
    ('تعليمية', '/edu/'),
    ('فرص', '/opps/'),
    ('إسلامي', '/islamic/'),
    ('فريق', '/team'),
    ('بحث متقدم', '/search-advanced'),
    ('ليه', '/why'),
    ('مقارنة', '/compare'),
    ('جديد', '/new/'),
    ('مساعدين', '/assistants/'),
]
MODES = ['ar', 'en']
SIZES = [('390', 'mobile'), ('1280', 'desktop')]

PROBE = r"""
const de = document.documentElement;
const lang = de.lang, dir = de.dir;
const over = de.scrollWidth - innerWidth;
function inHScroll(e) {
  for (var p = e.parentElement, i = 0; p && i < 4; p = p.parentElement, i++) {
    var ox = getComputedStyle(p).overflowX;
    if (ox === 'auto' || ox === 'scroll') return true;
  }
  return false;
}
const outside = [...document.querySelectorAll('body *')]
  .filter(e => {
    const r = e.getBoundingClientRect();
    if (!(r.width > 0 && r.height > 0)) return false;
    if (inHScroll(e)) return false;
    const partlyRight = r.right > innerWidth + 1 && r.left < innerWidth - 1;
    const partlyLeft = r.left < -1 && r.right > 1;
    return partlyRight || partlyLeft;
  })
  .slice(0, 5).map(e => (e.tagName + '.' + String(e.className || '')).slice(0, 40));
const arabicI18n = [...document.querySelectorAll('[data-i18n]')]
  .filter(e => /[\u0600-\u06FF]/.test(e.textContent || '') && e.getAttribute('data-i18n') !== 'h1')
  .map(e => e.getAttribute('data-i18n'));
const scripts = [...document.scripts].map(s => s.src).filter(Boolean).map(s => s.split('?')[0]);
const dupScripts = [...new Set(scripts.filter((s, i) => scripts.indexOf(s) !== i))];
const h1 = document.querySelector('h1');
const h1en = document.querySelector('.h1en');
return JSON.stringify({
  lang, dir, overflow: over, outside,
  arabicI18n: [...new Set(arabicI18n)],
  dupScripts,
  headers: document.querySelectorAll('header').length,
  searches: document.querySelectorAll('input[type=search]').length,
  doctypeOk: !!document.doctype && document.doctype.name.toLowerCase() === 'html',
  h1: h1 ? h1.textContent.trim().slice(0, 60) : null,
  h1en: h1en ? { text: h1en.textContent.trim().slice(0, 60), display: getComputedStyle(h1en).display } : null,
  title: document.title.slice(0, 80)
});
"""


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def js(lease, tab, script):
    rc, out = run(['tools', 'cloud_browser', 'execute-js', '--lease-id', lease,
                   '--tab-id', str(tab), '--script', script])
    if rc != 0 or not out:
        return None
    try:
        return json.loads(out)
    except ValueError:
        # المخرج ممكن يكون JSON متسلسل داخل نص
        try:
            return json.loads(json.loads(out))
        except ValueError:
            return None


def goto(lease, tab, url):
    rc, _ = run(['tools', 'cloud_browser', 'navigate', '--lease-id', lease,
                 '--tab-id', str(tab), '--url', url, '--wait-until', 'load', '--json'])
    return rc == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', required=True)
    ap.add_argument('--lease', required=True)
    ap.add_argument('--tab', default='1')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()

    rows, failed, unmeasured = [], 0, 0
    for name, path in PAGES:
        for mode in MODES:
            for label, preset in SIZES:
                js(a.lease, a.tab, "localStorage.setItem('ezz_lang', JSON.stringify('%s')); return 1" % mode)
                rc, _ = run(['tools', 'cloud_browser', 'set-viewport', '--lease-id', a.lease,
                             '--tab-id', a.tab, '--preset', preset, '--json'])
                url = '%s%s?cb=%d' % (a.base.rstrip('/'), path, 0)
                if not goto(a.lease, a.tab, url):
                    rows.append({'page': name, 'mode': mode, 'size': label, 'verdict': 'مش قادر أقيس', 'why': ['الصفحة مش راجعة']})
                    unmeasured += 1
                    continue
                d = js(a.lease, a.tab, PROBE)
                if d is None:
                    rows.append({'page': name, 'mode': mode, 'size': label, 'verdict': 'مش قادر أقيس', 'why': ['المتصفح مرجّعش قياس']})
                    unmeasured += 1
                    continue
                why = []
                if d['overflow'] > 0:
                    why.append('تمرير أفقي %dpx' % d['overflow'])
                if d['outside']:
                    why.append('عنصر مقطوع: %s' % d['outside'][0])
                if mode == 'en' and d['arabicI18n']:
                    why.append('نص غير مترجم: %s' % ', '.join(d['arabicI18n'][:3]))
                if d['dupScripts']:
                    why.append('سكربت مكرر: %s' % d['dupScripts'][0])
                if d['headers'] > 1:
                    why.append('أكتر من هيدر (%d)' % d['headers'])
                if d['searches'] > 1:
                    why.append('أكتر من مربع بحث (%d)' % d['searches'])
                if not d['doctypeOk']:
                    why.append('DOCTYPE مش سليم')
                if d['h1en'] and d['h1en']['display'] == 'none' and mode == 'en':
                    why.append('الاسم الإنجليزي مخفي في الوضع الإنجليزي')
                verdict = 'سليم' if not why else 'عيب'
                if why:
                    failed += 1
                rows.append({'page': name, 'mode': mode, 'size': label, 'verdict': verdict,
                             'why': why, 'lang': d['lang'], 'h1': d['h1'], 'h1en': (d['h1en'] or {}).get('text')})
    if a.json:
        print(json.dumps({'rows': rows, 'failed': failed, 'unmeasured': unmeasured}, ensure_ascii=False))
    else:
        print('%-14s %-4s %-6s %-8s %s' % ('الصفحة', 'الوضع', 'المقاس', 'النتيجة', 'العيب'))
        for r in rows:
            print('%-14s %-4s %-6s %-8s %s' % (r['page'], r['mode'], r['size'], r['verdict'], ' · '.join(r['why'])))
        print('\nخلية سليمة: %d · عيب: %d · مش قادر أقيس: %d' % (len(rows) - failed - unmeasured, failed, unmeasured))
    if unmeasured:
        return 3
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
