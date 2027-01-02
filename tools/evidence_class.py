# -*- coding: utf-8 -*-
"""تصنيف إثبات المراجعة لسجل واحد — مصدر واحد للحقيقة.

قرار main (٣١ ديسمبر ٢٠٢٦): عدّاد «متحقق» بيعدّ `real` بس. التصنيف بيتطبع
ومش بيوقف البناء. والرقم اللي متطابقش مع المصدر بيسقّط السجل من `real` حتى
لو عنده مقتطف — مقتطف حلو ورقم غلط أسوأ من مفيش دليل.

  real        = مقتطف غير فاضي + رابط أعمق من جذر النطاق/رابط السجل
                + (لو السجل فيه رقم) `number_matched` = True
  shallow     = مقتطف موجود، بس الرابط جذر/نفس السجل أو فيه رقم مش متطابق
  no-evidence = مفيش مقتطف

`human` (اسم مراجع حقيقي) بيتحسب `real` برضه: المراجعة البشرية إثبات.
"""
import re
from urllib.parse import urlparse

DIGITS = re.compile(r'[0-9\u0660-\u0669]')
AGENT_NAME = re.compile(r'(agent|audit|auto|bot|batch|script|system|machine|وكيل|آلي)', re.I)


def _norm(u):
    try:
        p = urlparse((u or '').strip())
        return (p.netloc.lower().replace('www.', ''), p.path.rstrip('/').lower())
    except Exception:
        return (None, '')


def is_root(u):
    h, p = _norm(u)
    return bool(h) and p in ('', '/')


def has_number(rec):
    """السجل فيه رقم بيتشاف للزائر (اسم/وصف/تكلفة)؟"""
    txt = ' '.join(str(rec.get(k) or '') for k in ('name', 'desc', 'cost_ar', 'cost_reason'))
    return bool(DIGITS.search(txt))


def human_reviewer(rec):
    by = (rec.get('reviewed_by') or '').strip()
    return bool(by) and not AGENT_NAME.search(by)


def classify(rec):
    """'real' | 'shallow' | 'no-evidence' + سبب مختصر."""
    if human_reviewer(rec):
        return 'real', 'مراجعة آلية بدليل: %s' % (rec.get('evidence_url') or '').strip()
    ee = (rec.get('evidence_excerpt') or '').strip()
    eu = (rec.get('evidence_url') or '').strip()
    ru = (rec.get('url') or rec.get('link') or '').strip()
    if not ee:
        return 'no-evidence', 'مفيش evidence_excerpt'
    if not eu:
        return 'shallow', 'مفيش evidence_url'
    if is_root(eu) or _norm(eu) == _norm(ru):
        return 'shallow', 'الرابط جذر النطاق أو نفس رابط السجل'
    if has_number(rec) and (rec.get('review_checks') or {}).get('number_matched') is not True:
        return 'shallow', 'فيه رقم وnumber_matched مش متحقق'
    if rec.get('evidence_weak'):
        # (٢ يناير ٢٠٢٧، main) المقتطف جملة قالب مش وصف محتوى: يفضل معروض
        # على الصفحة بوسم «دليل ضعيف»، ومش بيتحسب في عدّاد «دليل كامل».
        return 'shallow', 'evidence_weak: %s' % (rec.get('evidence_weak') if isinstance(rec.get('evidence_weak'), str) else 'مقتطف قالب')
    return 'real', 'مقتطف + رابط أعمق'


def counts(recs):
    out = {'real': 0, 'shallow': 0, 'no-evidence': 0}
    for r in recs:
        out[classify(r)[0]] += 1
    return out
