"""Concatenate every deck's student slides (dist/png from slides.print.md) into one PPTX
that uses the 艾鍗 4:3 template (references/艾鍗PPT版型2019-IT.pptx).
Then export to PDF with scripts/pptx2pdf.ps1.
Usage: python -X utf8 scripts/build-student-pptx.py <out.pptx> [--jpeg-width 1400]"""
import re, sys, copy, glob, io, os
from pptx import Presentation
from pptx.util import Emu, Inches, Pt
from pptx.enum.text import PP_ALIGN
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = sys.argv[1]
JW = int(sys.argv[sys.argv.index('--jpeg-width') + 1]) if '--jpeg-width' in sys.argv else 1400

prs = Presentation(os.path.join(ROOT, 'references', '艾鍗PPT版型2019-IT.pptx'))
# drop the template's sample slides
lst = prs.slides._sldIdLst
for sld in list(lst):
    prs.part.drop_rel(sld.rId); lst.remove(sld)
L_TITLE, L_BODY = prs.slide_layouts[0], prs.slide_layouts[1]

# cover
s = prs.slides.add_slide(L_TITLE)
s.shapes.title.text = '生成式AI原理'
s.placeholders[1].text = '學員講義 · 單元 01–24'
for ph in (s.shapes.title, s.placeholders[1]):
    for p in ph.text_frame.paragraphs:
        for r in p.runs: r.font.color.rgb = __import__('pptx').dml.color.RGBColor(255, 255, 255)

# content area under the banner (0.88in) and above the footer (logo at bottom right)
AREA_X, AREA_Y, AREA_W, AREA_H = Inches(0.45), Inches(1.05), Inches(9.1), Inches(5.35)
sldnum_src = [sp for sp in L_BODY.placeholders if sp.placeholder_format.idx == 4][0]._element

total = 0
for d in sorted(glob.glob(os.path.join(ROOT, '[0-9][0-9]*/'))):
    d = os.path.normpath(d); name = os.path.basename(d)
    md = open(os.path.join(d, 'slides.md'), encoding='utf-8').read()
    title = re.search(r'^title:\s*(.+)$', md, re.M).group(1).strip().strip('"\'')
    num = name[:2]
    pngs = sorted(glob.glob(os.path.join(d, 'dist', 'png', '*.png')), key=lambda p: int(re.search(r'(\d+)\.png$', p).group(1)))
    assert pngs, name
    for png in pngs:
        im = Image.open(png).convert('RGB')
        im = im.resize((JW, round(JW * im.height / im.width)), Image.LANCZOS)
        buf = io.BytesIO(); im.save(buf, 'JPEG', quality=82, optimize=True); buf.seek(0)
        s = prs.slides.add_slide(L_BODY)
        for ph in list(s.placeholders):
            if ph.placeholder_format.idx == 1: ph._element.getparent().remove(ph._element)
        t = s.shapes.title
        t.left, t.top, t.width, t.height = Inches(0.4), Inches(0.05), Inches(8.0), Inches(0.8)
        t.text = f'L{num}　{title}'
        p = t.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
        for r in p.runs: r.font.size = Pt(24); r.font.bold = True
        # fit 16:9 into area, centred
        w = AREA_W; h = int(w * im.height / im.width)
        if h > AREA_H: h = AREA_H; w = int(h * im.width / im.height)
        pic = s.shapes.add_picture(buf, AREA_X + (AREA_W - w) // 2, AREA_Y + (AREA_H - h) // 2, w, h)
        pic.line.color.rgb = __import__('pptx').dml.color.RGBColor(0xBF, 0xBF, 0xBF); pic.line.width = Pt(0.75)
        s.shapes._spTree.append(copy.deepcopy(sldnum_src))   # template slide number
        total += 1
    print(name, len(pngs), flush=True)
prs.save(out)
print('slides', total + 1, '->', out)
