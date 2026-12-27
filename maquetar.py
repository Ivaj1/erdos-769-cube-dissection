"""Generate the Spanish research PDF with ReportLab. Requires DejaVu Sans."""
from pathlib import Path
import re,html,os
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph,Table,TableStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
W,H=A4
M=46
A=W-2*M
navy='#102D45'
teal='#006A6E'
ink='#152F43'
blue='#155C89'
muted='#41647A'
def C(s):return colors.HexColor(s)
for n,f in [('Reg','DejaVuSans'),('Bold','DejaVuSans-Bold'),('Extra','DejaVuSerif-Bold')]:
    p=Path(os.environ.get('DEJAVU_DIR','/usr/share/fonts/truetype/dejavu'))/(f+'.ttf')
    pdfmetrics.registerFont(TTFont(n,str(p)))
def render(s):
    s=html.escape(s)
    s=re.sub(r'\^\{([^}]+)\}',r'<super>\1</super>',s)
    s=re.sub(r'_\{([^}]+)\}',r'<sub>\1</sub>',s)
    return s
def para(s,size=10,font='Reg',fg=ink,ld=1.42,align=0):
    return Paragraph(s,ParagraphStyle('p',fontName=font,textColor=C(fg),fontSize=size,leading=size*ld,alignment=align,splitLongWords=0))
def blocks(lines,z):
    result=[]
    i=0
    while i<len(lines):
        line=lines[i].strip()
        i+=1
        if not line:continue
        color=None; pad=0
        b,a=0,0.72*z
        if line.startswith('| '):
            rr=[line[2:].split(';')]
            while i<len(lines) and lines[i].startswith('| '):rr.append(lines[i][2:].split(';'));i+=1
            p=Table(rr,colWidths=[62,55,98,A-215],rowHeights=z*1.65)
            p.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'Reg'),('FONTNAME',(0,0),(-1,0),'Bold'),
              ('FONTSIZE',(0,0),(-1,-1),z*.84),('BACKGROUND',(0,0),(-1,0),C(navy)),
              ('ROWBACKGROUNDS',(0,1),(-1,-1),[C('#E9F3F4'),C('#F4F8FA')]),
              ('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TEXTCOLOR',(0,0),(-1,0),colors.white),
              ('TEXTCOLOR',(0,1),(-1,-1),C(ink))]))
        elif line.startswith('# '):
            p=para(render(line[2:]),min(21,z*2.15),'Extra',navy,1.17);a=z*1.22
        elif line.startswith('## '):
            p=para(render(line[3:]),z*1.23,'Bold',teal,1.2);b=.46*z;a=.51*z
        elif line.startswith('! '):
            p=para(render(line[2:]),z*.94,'Bold',muted,1.38);a=.9*z
        elif line.startswith('> '):
            p=para(render(line[2:]),z*1.12,'Bold',teal,1.4);color='#E1F4F0';pad=z*.96;a=z
        elif line.startswith('= '):
            p=para(render(line[2:]),z*1.02,'Reg',navy,1.42,1);color='#F0F5F9';pad=z*.55
        elif line.startswith('* '):
            p=para('• '+render(line[2:]),z)
        elif line.startswith('@ '):
            name,url=line[2:].split('|')
            p=para('<link href="'+html.escape(url)+'">'+render(name)+'</link>',z*.90,'Reg',blue,1.25)
            a=z*.43
        else:p=para(render(line),z)
        w,h=p.wrap(A-pad*2,9999)
        result.append((p,b,h,pad,a,color))
    return result
def cube(cv,x,y,side=9):
    cv.setStrokeColor(C(teal));cv.setLineWidth(1)
    X,Y=side*.87,side*.5
    for d in (1,-1):
        cv.line(x,y,x+d*X,y+Y);cv.line(x,y+side,x+d*X,y+side+Y)
        cv.line(x+d*X,y+Y,x+d*X,y+Y-side)
        cv.line(x,y-side,x+d*X,y+Y-side)
    cv.line(x,y,x,y-side)
def make():
    dest=Path('Erdos-769-Ivaj.pdf')
    dest.parent.mkdir(parents=True,exist_ok=True)
    cv=canvas.Canvas(str(dest),pagesize=A4,invariant=1)
    cv.setTitle('Erdős 769 | Disecciones de un hipercubo')
    cv.setAuthor('Ivaj')
    pages=Path('informe.txt').read_text(encoding='utf-8').strip().split('\n---\n')
    for num,src in enumerate(pages,1):
        y=H-75
        for step in range(90):
            z=11.4-step*.05
            P=blocks(src.splitlines(),z)
            ht=sum(b+h+2*pad+a for p,b,h,pad,a,col in P)
            if ht<y-51:break
        assert z>=8.7,(num,z)
        print(num,'pt',round(z,2),'bottom',round(y-ht,1))
        cv.setFont('Bold',9)
        cv.setFillColor(C(teal))
        cube(cv,M+8,H-37)
        cv.drawString(M+26,H-39,'ERDŐS   /   769')
        cv.setFont('Reg',8.5);cv.setFillColor(C(muted))
        cv.drawRightString(W-M,H-39,'GEOMETRÍA DISCRETA      •      27 DIC 2026')
        cv.setLineWidth(.65);cv.setStrokeColor(C('#AEC6D0'));cv.line(M,H-54,W-M,H-54)
        cv.line(M,42,W-M,42)
        cv.drawString(M,26,'Ivaj     /     Investigación matemática     ·     Preprint con asistencia de IA')
        cv.setFont('Bold',8.5);cv.drawRightString(W-M,26,f'{num:02d}   /   {len(pages):02d}')
        for p,b,h,pad,a,col in P:
            y-=b+h+2*pad
            if col:
                cv.setFillColor(C(col));cv.roundRect(M,y,A,h+pad*2,4,fill=1,stroke=0)
                if col=='#E1F4F0':
                    cv.setFillColor(C(teal));cv.rect(M,y,2,h+pad*2,fill=1,stroke=0)
            p.drawOn(cv,M+pad,y+pad)
            y-=a
        cv.showPage()
    cv.save()
if __name__=='__main__':make()
