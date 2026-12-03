#!/usr/bin/env python3
"""Генерирует тему Plasma «Winge-Glass» (панели, всплывающие окна, выделение иконок)
и набор тёмных иконок «Winge»."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INC = os.path.join(ROOT, "config/includes.chroot")
TH = os.path.join(INC, "usr/share/plasma/desktoptheme/Winge-Glass")
IC = os.path.join(INC, "usr/share/icons/Winge")

def nine(prefix, R, fill, fo, stroke_top, stroke_bot, margins=None, extra=""):
    """9-patch SVG-элементы для Plasma FrameSvg. R — радиус/ширина краёв."""
    p = (prefix + "-") if prefix else ""
    W = 3 * R
    def g(id_, x, y, w, h, art):
        return (f'<g id="{p}{id_}"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none"/>{art}</g>')
    out = []
    # центр и края
    out.append(g("center", R, R, R, R, f'<rect x="{R}" y="{R}" width="{R}" height="{R}" fill="{fill}" fill-opacity="{fo}"/>'))
    out.append(g("top", R, 0, R, R, f'<rect x="{R}" y="0" width="{R}" height="{R}" fill="{fill}" fill-opacity="{fo}"/>'
                 f'<rect x="{R}" y="0" width="{R}" height="1" fill="#fff" fill-opacity="{stroke_top}"/>'))
    out.append(g("bottom", R, 2*R, R, R, f'<rect x="{R}" y="{2*R}" width="{R}" height="{R}" fill="{fill}" fill-opacity="{fo}"/>'
                 f'<rect x="{R}" y="{3*R-1}" width="{R}" height="1" fill="#fff" fill-opacity="{stroke_bot}"/>'))
    out.append(g("left", 0, R, R, R, f'<rect x="0" y="{R}" width="{R}" height="{R}" fill="{fill}" fill-opacity="{fo}"/>'
                 f'<rect x="0" y="{R}" width="1" height="{R}" fill="#fff" fill-opacity="{(stroke_top+stroke_bot)/2}"/>'))
    out.append(g("right", 2*R, R, R, R, f'<rect x="{2*R}" y="{R}" width="{R}" height="{R}" fill="{fill}" fill-opacity="{fo}"/>'
                 f'<rect x="{3*R-1}" y="{R}" width="1" height="{R}" fill="#fff" fill-opacity="{(stroke_top+stroke_bot)/2}"/>'))
    # углы: четверть круга + дуга-блик
    def corner(id_, x0, y0, cx, cy, sweep_from, sweep_to, sc):
        d_fill = f'M {sweep_from[0]},{sweep_from[1]} A {R},{R} 0 0 {sweep_to[2]} {sweep_to[0]},{sweep_to[1]} L {cx},{cy} Z'
        d_arc = f'M {sweep_from[0]},{sweep_from[1]} A {R},{R} 0 0 {sweep_to[2]} {sweep_to[0]},{sweep_to[1]}'
        art = (f'<path d="{d_fill}" fill="{fill}" fill-opacity="{fo}"/>'
               f'<path d="{d_arc}" fill="none" stroke="#fff" stroke-opacity="{sc}" stroke-width="1"/>')
        return g(id_, x0, y0, R, R, art)
    out.append(corner("topleft", 0, 0, R, R, (R, 0), (0, R, 0), stroke_top))
    out.append(corner("topright", 2*R, 0, 2*R, R, (2*R, 0), (3*R, R, 1), stroke_top))
    out.append(corner("bottomleft", 0, 2*R, R, 2*R, (R, 3*R), (0, 2*R, 1), stroke_bot))
    out.append(corner("bottomright", 2*R, 2*R, 2*R, 2*R, (2*R, 3*R), (3*R, 2*R, 0), stroke_bot))
    return "\n".join(out)

def svg(body, R, hints=""):
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="{3*R}" height="{3*R}" '
            f'viewBox="0 0 {3*R} {3*R}">\n{body}\n{hints}\n</svg>\n')

def hints(l, t, r, b):
    return (f'<rect id="hint-left-margin" x="0" y="0" width="{l}" height="1" fill="none"/>'
            f'<rect id="hint-top-margin" x="0" y="0" width="1" height="{t}" fill="none"/>'
            f'<rect id="hint-right-margin" x="0" y="0" width="{r}" height="1" fill="none"/>'
            f'<rect id="hint-bottom-margin" x="0" y="0" width="1" height="{b}" fill="none"/>'
            '<rect id="hint-stretch-borders" x="0" y="0" width="1" height="1" fill="none"/>')

def w(path, text):
    full = os.path.join(TH, path); os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w").write(text)

# ---- панели: тёмное стекло, большой радиус ----
R = 18
panel = svg(nine("", R, "#0b0b0e", 0.50, 0.34, 0.10), R, hints(8, 4, 8, 4))
w("widgets/panel-background.svg", panel)
# ---- всплывающие окна (Пуск, трей, звук, календарь) ----
R2 = 16
dlg = svg(nine("", R2, "#0b0b0e", 0.62, 0.30, 0.10), R2, hints(12, 12, 12, 12))
w("dialogs/background.svg", dlg)
w("widgets/menubackground.svg", svg(nine("", R2, "#0b0b0e", 0.66, 0.28, 0.10), R2, hints(6, 6, 6, 6)))
w("widgets/tooltip.svg", svg(nine("", 10, "#0b0b0e", 0.70, 0.26, 0.10), 10, hints(8, 6, 8, 6)))
# ---- выделение иконок/элементов списка: стеклянная «плитка» ----
Rv = 10
vi = ""
for name, fo, st in (("hover", 0.14, 0.30), ("selected", 0.26, 0.55), ("selected+hover", 0.34, 0.65), ("focus", 0.0, 0.50)):
    vi += nine(name, Rv, "#ffffff", fo, st, st * 0.5) + "\n"
w("widgets/viewitem.svg", svg(vi, Rv, hints(6, 6, 6, 6)).replace("</svg>", "") .replace(
    f'height="{3*Rv}" viewBox="0 0 {3*Rv} {3*Rv}"', f'height="{3*Rv}" viewBox="0 0 {3*Rv} {3*Rv}"') + "</svg>\n")
# метаданные
w("metadata.json", '''{
    "KPlugin": {
        "Authors": [{ "Name": "Winge OS" }],
        "Description": "Тёмное жидкое стекло",
        "Id": "Winge-Glass",
        "License": "GPL-2.0+",
        "Name": "Winge Glass",
        "Version": "1.0"
    },
    "KPackageStructure": "Plasma/Theme"
}
''')

# ---------------------------------------------------------------------------
# ИКОНКИ
# ---------------------------------------------------------------------------
DEFS = '''<defs>
<linearGradient id="gl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a3a44"/><stop offset="1" stop-color="#0d0d12"/></linearGradient>
<linearGradient id="gl2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#55555f"/><stop offset="1" stop-color="#1a1a21"/></linearGradient>
<linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".38"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/></linearGradient>
</defs>'''
def icon(body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">{DEFS}{body}</svg>\n'
def sheet(label="", extra=""):
    return (f'<path d="M14 6h25l13 13v37a3 3 0 0 1-3 3H14a3 3 0 0 1-3-3V9a3 3 0 0 1 3-3z" fill="url(#gl)" stroke="#fff" stroke-opacity=".35"/>'
            f'<path d="M39 6v10a3 3 0 0 0 3 3h10z" fill="#fff" fill-opacity=".22"/>'
            f'<path d="M14 6h25l13 13v6H11V9a3 3 0 0 1 3-3z" fill="url(#sheen)"/>{extra}{label}')
folder = ('<path d="M6 16a4 4 0 0 1 4-4h14l6 6h24a4 4 0 0 1 4 4v28a4 4 0 0 1-4 4H10a4 4 0 0 1-4-4z" fill="url(#gl2)" stroke="#fff" stroke-opacity=".4"/>'
          '<path d="M6 24h52v-2a4 4 0 0 0-4-4H30l-6-6H10a4 4 0 0 0-4 4z" fill="#fff" fill-opacity=".14"/>'
          '<path d="M6 16a4 4 0 0 1 4-4h14l6 6h24a4 4 0 0 1 4 4v10H6z" fill="url(#sheen)"/>')
icons = {
  "places/folder": folder, "places/inode-directory": folder, "mimetypes/inode-directory": folder,
  "places/folder-open": folder, "places/folder-documents": folder, "places/folder-download": folder,
  "places/folder-music": folder, "places/folder-pictures": folder, "places/folder-videos": folder,
  "mimetypes/text-x-generic": sheet('<g stroke="#fff" stroke-opacity=".6" stroke-width="2.5" stroke-linecap="round"><path d="M19 32h26M19 40h26M19 48h16"/></g>'),
  "mimetypes/text-plain": sheet('<g stroke="#fff" stroke-opacity=".6" stroke-width="2.5" stroke-linecap="round"><path d="M19 32h26M19 40h26M19 48h16"/></g>'),
  "mimetypes/application-x-shellscript": sheet('<path d="M20 34l8 6-8 6M32 47h12" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'),
  "mimetypes/text-x-script": sheet('<path d="M20 34l8 6-8 6M32 47h12" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'),
  "mimetypes/application-x-ms-dos-executable": (
      '<rect x="6" y="8" width="52" height="48" rx="8" fill="url(#gl)" stroke="#fff" stroke-opacity=".4"/>'
      '<rect x="6" y="8" width="52" height="14" rx="8" fill="url(#sheen)"/>'
      '<path d="M18 30l10 8-10 8M32 46h14" fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>'),
  "mimetypes/application-x-msdownload": None, "mimetypes/application-x-ms-dos-executable-2": None,
  "mimetypes/application-x-zip": sheet('<rect x="28" y="22" width="8" height="30" fill="#fff" fill-opacity=".35"/>'),
  "mimetypes/application-zip": sheet('<rect x="28" y="22" width="8" height="30" fill="#fff" fill-opacity=".35"/>'),
  "mimetypes/image-x-generic": sheet('<circle cx="27" cy="34" r="4" fill="#fff" fill-opacity=".7"/><path d="M15 54l12-12 8 8 6-6 10 10z" fill="#fff" fill-opacity=".5"/>'),
  "mimetypes/audio-x-generic": sheet('<path d="M28 52V32l14-4v20" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="3"/><circle cx="25" cy="52" r="4" fill="#fff" fill-opacity=".8"/><circle cx="39" cy="48" r="4" fill="#fff" fill-opacity=".8"/>'),
  "mimetypes/video-x-generic": sheet('<path d="M26 32l16 10-16 10z" fill="#fff" fill-opacity=".8"/>'),
  "mimetypes/application-pdf": sheet('<text x="32" y="48" font-size="13" font-family="sans-serif" font-weight="700" text-anchor="middle" fill="#fff" fill-opacity=".85">PDF</text>'),
  "mimetypes/application-x-executable": None,
  "mimetypes/application-octet-stream": sheet('<text x="32" y="48" font-size="12" font-family="monospace" text-anchor="middle" fill="#fff" fill-opacity=".7">01</text>'),
  "mimetypes/unknown": sheet('<text x="32" y="50" font-size="22" font-family="sans-serif" font-weight="700" text-anchor="middle" fill="#fff" fill-opacity=".7">?</text>'),
  "apps/application-default-icon": (
      '<rect x="6" y="6" width="52" height="52" rx="14" fill="url(#gl)" stroke="#fff" stroke-opacity=".4"/>'
      '<rect x="6" y="6" width="52" height="24" rx="14" fill="url(#sheen)"/>'
      '<circle cx="32" cy="32" r="9" fill="none" stroke="#fff" stroke-opacity=".85" stroke-width="3"/>'),
}
icons["mimetypes/application-x-msdownload"] = icons["mimetypes/application-x-ms-dos-executable"]
icons["mimetypes/application-x-executable"] = icons["mimetypes/application-x-ms-dos-executable"]
icons["mimetypes/application-x-ms-dos-executable-2"] = icons["mimetypes/application-x-ms-dos-executable"]
del icons["mimetypes/application-x-ms-dos-executable-2"]
for k, v in icons.items():
    p = os.path.join(IC, "scalable", k + ".svg"); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(icon(v))
open(os.path.join(IC, "index.theme"), "w").write('''[Icon Theme]
Name=Winge
Comment=Тёмные контрастные иконки Winge OS
Inherits=breeze-dark,breeze,hicolor
Example=folder
DesktopDefault=48
DesktopSizes=16,22,32,48,64,128
ToolbarDefault=22
ToolbarSizes=16,22,32
MainToolbarDefault=22
MainToolbarSizes=16,22,32
SmallDefault=16
SmallSizes=16
PanelDefault=48
PanelSizes=16,22,32,48,64
DialogDefault=32
DialogSizes=16,22,32,48,64
Directories=scalable/places,scalable/mimetypes,scalable/apps

[scalable/places]
Size=64
MinSize=8
MaxSize=512
Context=Places
Type=Scalable

[scalable/mimetypes]
Size=64
MinSize=8
MaxSize=512
Context=MimeTypes
Type=Scalable

[scalable/apps]
Size=64
MinSize=8
MaxSize=512
Context=Applications
Type=Scalable
''')
# логотип (птица) для Calamares / меню
from PIL import Image
src = os.path.join(INC, "usr/share/sddm/themes/winge/bird.png")
os.makedirs(os.path.join(INC, "usr/share/winge"), exist_ok=True)
Image.open(src).resize((320, 270), Image.LANCZOS).save(os.path.join(INC, "usr/share/winge/logo.png"))
Image.open(src).crop((60, 40, 580, 420)).resize((128, 94), Image.LANCZOS).save(os.path.join(IC, "winge-logo.png"))
print("theme ok")
