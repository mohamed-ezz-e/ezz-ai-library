s = open('tools/cover_official.py', encoding='utf-8').read()
s = s.replace("ICON_PAD_X = 6", "ICON_PAD_X = 3")
s = s.replace("LABEL_PAD_R = 9", "LABEL_PAD_R = 7")
s = s.replace("""            ih = int(round(NEW_H * 0.63))
            iw = max(1, int(round(icon.width * ih / float(icon.height))))
            icon = icon.resize((iw, ih), Image.LANCZOS)""",
              """            iw = max(1, int(round(NEW_W * 0.16)))
            ih = max(1, int(round(icon.height * iw / float(icon.width))))
            if ih > int(round(NEW_H * 0.65)):
                ih = int(round(NEW_H * 0.65))
                iw = max(1, int(round(icon.width * ih / float(icon.height))))
            icon = icon.resize((iw, ih), Image.LANCZOS)""")
s = s.replace("left_pad = ICON_PAD_X + max(i[0].width for i in icons.values()) + 9",
              "left_pad = ICON_PAD_X + max(i[0].width for i in icons.values()) + 5")
open('tools/cover_official.py', 'w', encoding='utf-8').write(s)
print('patched icon sizing')
