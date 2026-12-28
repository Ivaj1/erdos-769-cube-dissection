"""Build the 47-cube note. Python 3, ReportLab, DejaVu Sans and Serif."""
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr
import os
import re
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle

root=Path(__file__).resolve().parent
out=root/'output/pdf'
out.mkdir(exist_ok=True, parents=True)
fonts=Path(os.environ.get('DEJAVU_DIR','/usr/share/fonts/truetype/dejavu'))
for name,fn in [('body','DejaVuSans'),('bold','DejaVuSans-Bold'),
                ('serif','DejaVuSerif-Bold'),('ital','DejaVuSans-Oblique')]:
    pdfmetrics.registerFont(TTFont(name,str(fonts/(fn+'.ttf'))))
pdfmetrics.registerFontFamily('body',normal='body',bold='bold',italic='ital',boldItalic='bold')
navy=HexColor('#162c41')
blue=HexColor('#105661')
gray=HexColor('#456174')
text=HexColor('#1a2b39')
pale=HexColor('#e8f5f3')
line=HexColor('#b1d1cf')
white=HexColor('#ffffff')
W,H=A4
X=42
M=W-X*2
pages=(root/'Manuscript.txt').read_text(encoding='utf8').strip().split('\n---\n')
c=canvas.Canvas(str(out/'E769-47.pdf'),pagesize=A4,invariant=1)
c.setTitle('Can a cube be cut into 47 cubes?')
c.setAuthor('Ivaj')
c.setSubject('Five-size exclusion, scale bounds and a recursive construction search')

def mark(t,n):
    t=escape(t)
    t=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',t)
    t=re.sub(r'\^\{([^}]+)\}',lambda m:'<super size="%.2f">%s</super>'%(n*.71,m.group(1)),t)
    return re.sub(r'_\{([^}]+)\}',lambda m:'<sub size="%.2f">%s</sub>'%(n*.71,m.group(1)),t)

def build(block,page,s,show=False):
    y=H-51
    def para(v,n=s,font='body',color=text,align=0,pre=0,post=5,lead=1.37,bar=False,url=None):
        nonlocal y
        y-=pre
        style=ParagraphStyle('p',fontName=font,fontSize=n,leading=n*lead,textColor=color,
                             alignment=align,splitLongWords=True)
        v=mark(v,n)
        if url:
            v='<link href='+quoteattr(url)+'>'+v+'</link>'
        p=Paragraph(v,style)
        pad=9 if bar else 0
        w,h=p.wrap(M-2*pad,9999)
        if show:
            if bar:
                c.setFillColor(pale)
                c.rect(X,y-h-12,M,h+12,fill=1,stroke=0)
                c.setFillColor(blue)
                c.rect(X,y-h-12,2.5,h+12,fill=1,stroke=0)
            p.drawOn(c,X+pad,y-h-(6 if bar else 0))
        y-=h+(12 if bar else 0)+post
    lines=block.splitlines()
    i=0
    while i<len(lines):
        a=lines[i]
        i+=1
        if a=='% pinwheel':
            if show:
                # The pinwheel is drawn in a plane perpendicular to the shared depth.
                x0=X+4
                y0=y-105
                c.setLineWidth(1)
                for x1,y1,w,h,lab,col in [
                   (0,66,133,33,'Top',pale),(133,33,65,66,'Right',line),
                   (65,0,133,33,'Bottom',pale),(0,0,65,66,'Left',line),
                   (65,33,68,33,'Centre',blue)]:
                    c.setFillColor(col)
                    c.setStrokeColor(white)
                    c.rect(x0+x1,y0+y1,w,h,fill=1,stroke=1)
                    c.setFillColor(white if lab=='Centre' else navy)
                    c.setFont('bold',9)
                    c.drawCentredString(x0+x1+w/2,y0+y1+h/2-3,lab)
                c.setFont('bold',10)
                c.setFillColor(blue)
                c.drawString(x0+220,y0+80,'Cross-section of one join')
                c.setFont('body',9.8)
                c.setFillColor(text)
                for j,cap in enumerate(['Each rectangle is the base of a cuboid.', 'All five share a depth. The centre fixes', 'the overhangs of the arms. None of the', 'internal edges crosses the full rectangle.']):
                    c.drawString(x0+220,y0+62-13*j,cap)
            y-=114
        elif a.startswith('|'):
            data=[a]
            while i<len(lines) and lines[i].startswith('|'):
                data.append(lines[i])
                i+=1
            widths=([.18,.245,.28,.295] if page==9 else [.25,.25,.25,.25])
            rows=[list(map(str.strip,t.split('|')[1:])) for t in data]
            sizes=s*.905
            cells=[]
            for j,row in enumerate(rows):
                cs=ParagraphStyle('cell',fontName='bold' if j==0 else 'body',
                    fontSize=sizes*(.95 if j==0 else 1),leading=sizes*1.22,
                    textColor=white if j==0 else text)
                cells.append([Paragraph(mark(val,sizes),cs) for val in row])
            tab=Table(cells,colWidths=[f*M for f in widths],style=TableStyle([
                ('BACKGROUND',(0,0),(-1,0),blue),
                ('ROWBACKGROUNDS',(0,1),(-1,-1),[pale,white]),
                ('LINEBELOW',(0,-1),(-1,-1),.5,line),
                ('LEFTPADDING',(0,0),(-1,-1),6),('RIGHTPADDING',(0,0),(-1,-1),3),
                ('TOPPADDING',(0,0),(-1,-1),s*.214),('BOTTOMPADDING',(0,0),(-1,-1),s*.214),
                ('VALIGN',(0,0),(-1,-1),'MIDDLE')]))
            w,h=tab.wrap(M,9000)
            y-=h+2
            if show:tab.drawOn(c,X,y)
            y-=7
        elif a.startswith('# '):
            n=min(23.5,(M-1)/pdfmetrics.stringWidth(a[2:],'serif',1))
            para(a[2:],n,'serif',navy,post=5,lead=1.15)
        elif a.startswith('## '):
            para(a[3:],s*1.22,'bold',blue,pre=5,post=4,lead=1.2)
        elif a.startswith('! '):
            para(a[2:],s*.967,'ital',gray,post=11,lead=1.25)
        elif a.startswith('> '):
            para(a[2:],s*1.045,'body',navy,bar=True,pre=2,post=5)
        elif a.startswith('= '):
            para(a[2:],s*1.015,'bold' if page==1 else 'body',blue,align=1,pre=1,post=6,lead=1.4)
        elif a.startswith('@ '):
            label,url=a[2:].split('|')
            para(label,s*.89,'bold',blue,url=url,post=3)
        else:
            para(a)
    return y

for num,block in enumerate(pages,1):
    c.setFont('bold',8.4)
    c.setFillColor(blue)
    c.drawString(X,H-30,'ERDŐS  /  769      DISCRETE GEOMETRY')
    c.setFont('body',8.4)
    c.drawRightString(W-X,H-30,'IVAJ     /     28 DEC 2026')
    c.setStrokeColor(line)
    c.setLineWidth(.8)
    c.line(X,H-39,W-X,H-39)
    c.line(X,37,W-X,37)
    c.setFont('body',8.1)
    c.setFillColor(gray)
    c.drawString(X,22,'47 CUBES     /     RESTRICTED EXCLUSION')
    c.setFont('bold',8.5)
    c.drawRightString(W-X,22,f'{num:02d}    /    {len(pages):02d}')
    s=11.8
    while s>8.3 and build(block,num,s)<42:
        s=round(s-.05,2)
    y=build(block,num,s,True)
    print(num,s,round(y,1))
    if y<40:
        raise ValueError('overflow on page '+str(num))
    c.showPage()
c.save()
