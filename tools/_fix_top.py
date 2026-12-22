s = open('tools/cover_official.py', encoding='utf-8').read()
old = "NEW_TOP = SRC_Y0\nBAND_TOP = SRC_Y0 - 4\nBAND_BOTTOM = SRC_Y0 + ROWS * NEW_H + (ROWS - 1) * NEW_GAP_Y + 4"
new = "NEW_TOP = SRC_Y[0]\nBAND_TOP = NEW_TOP - 6\nBAND_BOTTOM = 912"
assert old in s
s = s.replace(old, new)
open('tools/cover_official.py', 'w', encoding='utf-8').write(s)
print('ok')
