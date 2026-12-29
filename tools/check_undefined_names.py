# -*- coding: utf-8 -*-
"""حارس الأسماء: أي سكربت بيستخدم اسم مش معرّف فيه = خطأ هيضرب وقت التشغيل.

السبب (٢٩ ديسمبر ٢٠٢٦): `_log` في `telegram_publish.py` استخدم `ROOT` وهو مش
معرّف في الموديول، فرفع `NameError` **بعد** ما البوست اتبعت وقبل حفظ الحالة →
البوست نزل ٨ مرات. نفس السطر كان في `queue_promote.py`. الحارس ده بيمنع النمط
كله: بيفحص كل ملفات .py ويطلع أي اسم متحمَّل (Load) مش مربوط (bound) في الملف
ومش من الـbuiltins.

  python3 tools/check_undefined_names.py        # كل الريبو
  python3 tools/check_undefined_names.py tools  # مجلد واحد

بيرجع 1 لو فيه اسم غير معرّف، و0 لو سليم.
"""
import ast
import builtins
import os
import sys

BUILTINS = set(dir(builtins)) | {'__file__', '__name__', '__doc__', '__package__', '__spec__'}
SKIP_DIRS = {'.git', 'node_modules', 'pagefind'}


def bound_names(tree):
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for t in node.targets:
                for n in ast.walk(t):
                    if isinstance(n, ast.Name):
                        names.add(n.id)
        elif isinstance(node, (ast.AnnAssign, ast.AugAssign)):
            for n in ast.walk(node.target):
                if isinstance(n, ast.Name):
                    names.add(n.id)
        elif isinstance(node, ast.Import):
            for a in node.names:
                names.add((a.asname or a.name).split('.')[0])
        elif isinstance(node, ast.ImportFrom):
            for a in node.names:
                names.add(a.asname or a.name)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.arg):
            names.add(node.arg)
        elif isinstance(node, ast.Global):
            names.update(node.names)
        elif isinstance(node, (ast.For, ast.comprehension)):
            for n in ast.walk(node.target):
                if isinstance(n, ast.Name):
                    names.add(n.id)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            names.add(node.name)
        elif isinstance(node, ast.With):
            for item in node.items:
                if item.optional_vars is not None:
                    for n in ast.walk(item.optional_vars):
                        if isinstance(n, ast.Name):
                            names.add(n.id)
        elif isinstance(node, ast.NamedExpr):
            for n in ast.walk(node.target):
                if isinstance(n, ast.Name):
                    names.add(n.id)
    return names


def main(argv):
    roots = [a for a in argv[1:] if not a.startswith('--')] or ['.']
    bad = []
    scanned = 0
    for root in roots:
        for base, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith('.')]
            for f in sorted(files):
                if not f.endswith('.py'):
                    continue
                p = os.path.join(base, f)
                scanned += 1
                try:
                    tree = ast.parse(open(p, encoding='utf-8').read())
                except SyntaxError as e:
                    bad.append((p, 'خطأ صياغة في سطر %s' % e.lineno))
                    continue
                bound = bound_names(tree)
                undefined = {}
                for n in ast.walk(tree):
                    if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                        if n.id not in bound and n.id not in BUILTINS:
                            undefined.setdefault(n.id, n.lineno)
                if undefined:
                    bad.append((p, ', '.join('%s (سطر %d)' % (k, v)
                                             for k, v in list(undefined.items())[:6])))
    print('اتفحص %d ملف بايثون · مشاكل %d' % (scanned, len(bad)))
    for p, why in bad:
        print('  ✗ %s — %s' % (p, why))
    if bad:
        print('FAIL — اسم مستخدم وغير معرّف هيفشل وقت التشغيل')
        return 1
    print('OK — كل الأسماء المستخدمة معرّفة')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
