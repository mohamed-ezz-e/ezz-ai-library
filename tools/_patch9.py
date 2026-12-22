s = open('tools/cover_official.py', encoding='utf-8').read()
s = s.replace("GRID_X0, GRID_X1 = 12, 1158", "GRID_X0, GRID_X1 = 8, 1162")
s = s.replace("NEW_GAP_X, NEW_GAP_Y = 12, 8", "NEW_GAP_X, NEW_GAP_Y = 8, 8")
s = s.replace("LABEL_SIZE = 20", "LABEL_SIZE = 21")
s = s.replace("ICON_PAD_X = 3", "ICON_PAD_X = 4")
s = s.replace("LABEL_PAD_R = 7", "LABEL_PAD_R = 6")
s = s.replace("iw = max(1, int(round(NEW_W * 0.16)))", "iw = max(1, int(round(NEW_W * 0.142)))")
s = s.replace("left_pad = ICON_PAD_X + max(i[0].width for i in icons.values()) + 5",
              "left_pad = ICON_PAD_X + max(i[0].width for i in icons.values()) + 6")
s = s.replace("icon, alpha = coin_icon(int(round(NEW_W * 0.16)), fill[NEW_H // 2])",
              "icon, alpha = coin_icon(int(round(NEW_W * 0.142)), fill[NEW_H // 2])")
open('tools/cover_official.py', 'w', encoding='utf-8').write(s)
print('patched widths')
