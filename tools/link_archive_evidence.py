#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""جسر بين دليل الأرشيف وزر «نسخة مؤرشفة» على البطاقة.

`tools/archive_evidence.py` بيكتب `views.catalog.evidence_url` / `evidence_date`
لما يلاقي نسخة متحقق منها (HTTP 200). البطاقة في المكتبة بتقرا من
`views.library.arch` / `arch_at`. الملف ده بينقل الدليل المتحقق للبطاقة.

قواعد:
  • ما بيكتبش حاجة لو مفيش evidence_url (يعني مفيش نسخة متحقق منها).
  • ما بيلمسش `evidence_url` نفسه ولا بياخد قرار أرشفة — نقل بس.
  • بيشتغل بس على السجلات اللي ليها `views.library` (البطاقة).
  • idempotent: تشغيله مرتين ما بيغيّرش حاجة.

  python3 tools/link_archive_evidence.py [--check]
"""
import io
import json
import os
import sys

CANON = 'data/canonical.json'


def load(path):
    with io.open(path, encoding='utf-8') as f:
        return json.load(f)


def dump(data):
    return json.dumps(data, ensure_ascii=False, indent=1)


def main(argv):
    root = '.'
    for a in argv[1:]:
        if not a.startswith('--') and os.path.isdir(a):
            root = a
    check = '--check' in argv
    os.chdir(root)

    canon = load(CANON)
    added = 0
    stale = 0
    for e in canon.get('entries') or []:
        lib = (e.get('views') or {}).get('library')
        if not lib:
            continue
        cat = (e.get('views') or {}).get('catalog') or {}
        ev = (cat.get('evidence_url') or '').strip()
        if not ev.startswith('http'):
            continue
        # (٣١ ديسمبر) evidence_url بقى يعني «الصفحة اللي اتقرأ منها الدليل»، مش
        # بالضرورة نسخة أرشيف. زر «نسخة مؤرشفة» على البطاقة مالوش معنى إلا لو
        # الرابط أرشيف فعلًا — غير كده البوابة كانت بتطالب بزر بيودّي على صفحة حيّة.
        if 'web.archive.org' not in ev:
            continue
        date = (cat.get('evidence_date') or '').strip()[:10]
        if lib.get('arch') != ev or (date and lib.get('arch_at') != date):
            added += 1
            if not check:
                lib['arch'] = ev
                if date:
                    lib['arch_at'] = date
        elif lib.get('arch') and not date:
            stale += 1

    if check:
        if added:
            print('FAIL  %d سجل عنده دليل مؤرشف متحقق ومش ظاهر على البطاقة' % added)
            return 1
        print('OK: كل دليل مؤرشف متحقق ظاهر على بطاقته')
        return 0

    if added:
        with io.open(CANON, 'w', encoding='utf-8') as f:
            f.write(dump(canon))
    print('linked %d archive buttons%s' % (added, (' · %d بلا تاريخ' % stale) if stale else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
