#!/usr/bin/env bash
# Rejects drift between the canonical database and everything generated from it.
# The canonical file is the only source; the two view files and every displayed
# number must be reproducible from it. Reverse import (build_canonical.py) is for
# recovery or migration only and is not part of this check.
set -euo pipefail
cd "$(dirname "$0")/.."
echo "== 1/18 view files reproduce byte-for-byte from the canonical database"
python3 tools/gen_views.py . --check
echo "== 2/18 lossless roundtrip and every displayed number"
python3 tools/verify_roundtrip.py .
echo "== 3/18 sitemap matches the pages that exist"
python3 tools/gen_sitemap.py . --check
python3 tools/check_canonical_links.py .
python3 tools/gen_about_state.py --check
python3 tools/gen_sec_stats.py --check
echo "== 4/18 feed.xml matches the current data"
python3 tools/gen_feed_xml.py . --check
echo "== 5/18 every displayed number comes from data/stats.json"
python3 tools/sync_numbers.py . --check
echo "== 6/18 section notice dates come from the data"
python3 tools/sync_notes.py --check
echo "== 7/18 facebook feed matches the data and every card image exists"
python3 tools/gen_feed.py --check
echo "== 8/18 post_queue caption numbers come from the data"
python3 tools/sync_queue_numbers.py --check
python3 tools/check_caption_numbers.py
echo "== 9/18 poster numbers come from the data and the images were not hand-edited"
python3 tools/check_posters.py
echo "== 10/18 every paid card names its free alternative"
python3 tools/check_free_alt.py
echo "== 11/18 no resource is repeated across the library or the catalog"
python3 tools/check_dupes.py .
echo "== 12/18 changelog.json matches the additions in the data"
python3 tools/gen_changelog.py . --check
echo "== 13/18 every section has a share card and Open Graph tags"
python3 tools/gen_og.py . --check
echo "== 14/18 a partial-free card that states its limits states them with a source"
python3 tools/check_free_facts.py .
echo "== 15/18 the feeds and the runtime data files are never served from a cache"
python3 - <<'CHK'
import io, sys
h = io.open('_headers', encoding='utf-8').read()
blocks = {}
cur = None
for line in h.splitlines():
    if line and not line[0].isspace() and not line.startswith('#'):
        cur = line.strip()
        blocks.setdefault(cur, '')
    elif cur and line.strip():
        blocks[cur] += line
bad = [p for p in ('/facebook-feed.xml', '/feed.xml')
       if p not in blocks or 'no-store' not in blocks[p] or 'CDN-Cache-Control' not in blocks[p]]
if bad:
    print('FAIL these feeds can be cached: %s' % ', '.join(bad)); sys.exit(1)
# the pages read these at runtime, so a cached copy hides records that are
# already live in the HTML: the search index went stale exactly that way.
stale = [p for p in ('/data/*', '/catalog/data/*')
         if p not in blocks or 'no-cache' not in blocks[p] or 'CDN-Cache-Control' not in blocks[p]]
if stale:
    print('FAIL these data files can be cached: %s' % ', '.join(stale)); sys.exit(1)
print('PASS both feeds are no-store and the runtime data files are no-cache on the CDN')
CHK
echo "== 16/18 every list page ships its cards in the HTML, not only in JS"
python3 tools/prerender_lists.py --check
echo "== 17/18 every education path count equals the cards on its page"
python3 tools/gen_edu_paths.py --check
echo "== 18/21 every list page carries JSON-LD built from its own cards"
python3 tools/gen_jsonld.py --check
echo "== 19/21 فهرس بحث بوابة الفرص مطابق لبيانات الفرص"
python3 tools/gen_opps_index.py --check
echo "== 20/21 صفحة الأرقام الشفافة مطابقة لـdata/stats.json"
python3 tools/gen_numbers.py --check
echo "== 21/21 كل دليل مؤرشف متحقق ظاهر على بطاقته"
python3 tools/link_archive_evidence.py . --check
echo "== حالة الروابط: كل سجل «مراجعة» أو «متوقف» ليه شارة على صفحة قسمه"
python3 - <<'CHK'
import glob, io, json, sys
st = json.load(io.open('data/stats.json', encoding='utf-8'))['catalog']
rev = dn = rc = 0
for f in glob.glob('catalog/s/*.html'):
    t = io.open(f, encoding='utf-8').read()
    rev += t.count('badge-review')
    dn += t.count('badge-down')
    rc += t.count('badge-recheck')
bad = []
# الشارة «قيد المراجعة» بتتحسب على السجلات اللي ليها رابط خارجي + اللي نصّه جوّه المكتبة
# بلا رابط (دول شارتهم عن حالة نشر النص، مش عن رابط). الأرقام في stats مقسومة للاتنين.
# الشارة بتتحسب على كل السجلات (سجل رابطه داخلي ونصّه لسه مش منشور بياخد «قيد المراجعة»
# برضه)، فالمقارنة بـreview_badges مش بـlink_review اللي محسوب على الروابط الخارجية بس.
rev_expected = st.get('review_badges')
if rev != rev_expected:
    bad.append('badge-review=%d وstats.review_badges=%s' % (rev, rev_expected))
if dn != st.get('link_down'):
    bad.append('badge-down=%d وstats.link_down=%s' % (dn, st.get('link_down')))
if rc != st.get('recheck_badges'):
    bad.append('badge-recheck=%d وstats.recheck_badges=%s' % (rc, st.get('recheck_badges')))
if bad:
    print('FAIL شارات الحالة مش مطابقة للأرقام: %s' % ' · '.join(bad)); sys.exit(1)
print('PASS الشارات مطابقة: %d قيد المراجعة · %d إعادة فحص · %d متوقف' % (rev, rc, dn))
CHK
echo "OK: no drift"

# 19) المشاركة: «شارك عبر» بواتساب وتليجرام وإيميل على كل بطاقة
python3 tools/check_share_buttons.py .

# 20) «عدد الموارد» في صفحات المكتبات لازم يساوي عدد الكروت (مش رقم مكتوب بإيد)
python3 tools/sync_count_lines.py --check

# 21) الملفات المشتقة: قائمة صفحات السجلات · sitemap · stats · resources · canonical
#     (٢٨ ديسمبر ٢٠٢٦: الداتا اتغيّرت و٣ ملفات مشتقة فضلت قديمة فوقّفت النشر)
python3 tools/check_derived.py

# الصفحات الوظيفية لازم تبقى noindex (وبالتالي بره الـsitemap)
python3 tools/gen_noindex.py . --check

# البيانات المنظمة: كل صفحة محتوى عندها JSON-LD بنوعها من خريطة المسار
python3 tools/gen_schema.py . --check

# 22) كل سجل له tier من المجموعة المعروفة، وtier_ar مطابق للـtier، ومجموع الأقسام
#     يساوي المنشور. (٢٩ ديسمبر ٢٠٢٦: سجل واحد في EDU جاله tier=carried — قيمة
#     من قاموس حقل الرابط مش حقل التصنيف — ففضل بره «متحقق» وبره «لسه ما اتحققش»،
#     وصفحة القسم بقت تعرض ١٧٨ منشور و١٧٣ متحقق و٤ لسه، ومجموعهم ١٧٧.)
python3 - <<'CHK'
import io, json, sys
cat = json.load(io.open('catalog/data/catalog.json', encoding='utf-8'))
# (١ يناير ٢٠٢٧، main) التير `verified` معناه الرابط بيفتح، مش إن حد راجع السجل.
# الاسم القديم «متحقق في المكتبة» كان بيوعد بأكتر من اللي في البيانات.
# (٢ يناير ٢٠٢٧، main) القيمة اتسمّت link-ok: «verified» كانت بتتقري مرة
# تصنيف دليل ومرة حالة رابط. القديمة اتشالت من المجموعة عن قصد — لو رجعت
# بأي طريقة، البوابة تفشل بدل ما تعديها.
LABEL = {'link-ok': 'رابط شغال',
         'checked': 'مصدر لم يُتحقق بعد',
         'legal-library': 'نص كامل في المكتبة القانونية'}
bad = []
for r in cat['records']:
    t = r.get('tier')
    if t not in LABEL:
        bad.append('%s: tier=%r مش من المجموعة المعروفة' % (r.get('id'), t))
    elif r.get('tier_ar') and r['tier_ar'] != LABEL[t]:
        bad.append('%s: tier=%s بس tier_ar=%s' % (r.get('id'), t, r['tier_ar']))
for s in cat['sections']:
    # (٣١ ديسمبر، main) التساوي بقى على تصنيف الدليل مش على التير:
    # منشور = موثّق بالدليل + دليل شكلي + بانتظار التوثيق.
    if s['verified'] + (s.get('shallow') or 0) + (s.get('no_evidence') or 0) != s['count']:
        bad.append('%s: منشور %d ≠ موثّق %d + شكلي %d + بانتظار %d'
                   % (s['slug'], s['count'], s['verified'], s.get('shallow') or 0,
                      s.get('no_evidence') or 0))
if bad:
    print('FAIL %d حالة مش متسقة: %s' % (len(bad), ' · '.join(bad[:4]))); sys.exit(1)
print('PASS كل الـtiers معروفة ومتطابقة مع tier_ar، وكل قسم: منشور = موثّق بالدليل + دليل شكلي + بانتظار التوثيق (%d سجل، %d قسم)'
      % (len(cat['records']), len(cat['sections'])))
CHK
# رقم القسم: «القسم X من Y» لازم يطابق عدد صفحات catalog/s (٢٩ ديسمبر ٢٠٢٦).
python3 tools/check_section_numbers.py .
# أي لينك نسبي لازم يتحلّ على المسار المنشور (٣٠ ديسمبر ٢٠٢٦).
python3 tools/check_relative_links.py .
