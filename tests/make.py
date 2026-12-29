import sys,random,json
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.pdfmetrics import stringWidth
from fpdf import FPDF
out=sys.argv[1]; random.seed(5)
f=lambda n:f'{n:,.2f}'
rows=[];bal=12_500_000.00
names=['TRSF E-BANKING DB ANA (KOS)','BIAYA ADM','KR OTOMATIS PT. MAJU & JAYA','TARIKAN ATM 28/12','SWITCHING CR','BUNGA','QRIS WARUNG "ENAK"']
for i in range(120):
    d=f'{i//5+1:02d}/12'; amt=round(random.uniform(1000,9_000_000),2); cr=random.random()<.5; bal=round(bal+(amt if cr else -amt),2)
    rows.append([d,random.choice(names),'' if cr else f(amt),f(amt) if cr else '',f(bal)])
json.dump(rows,open(out+'/rows.json','w'))
edges=(40,90,300,390,480,560)
def rl(path,kern=False):
    c=canvas.Canvas(path,pagesize=A4); W,H=A4
    for p in range(0,120,40):
        c.saveState(); c.setFont('Helvetica-Bold',60); c.setFillGray(.9); c.translate(300,400); c.rotate(45); c.drawCentredString(0,0,'COPY'); c.restoreState()
        c.setFont('Helvetica-Bold',9)
        for x,t in zip((40,90,300,390,480),('TANGGAL','KETERANGAN','DEBET','KREDIT','SALDO')): c.drawString(x,H-60,t); c.drawString(x+.3,H-60,t)
        c.setFont('Helvetica',9)
        for k,r in enumerate(rows[p:p+40]):
            y=H-80-k*16
            c.drawString(40,y,r[0]); 
            if kern:
                x=90
                for ch in r[1]: c.drawString(x,y,ch); x+=stringWidth(ch,'Helvetica',9)
            else: c.drawString(90,y,r[1])
            c.drawRightString(380,y,r[2]); c.drawRightString(470,y,r[3]); c.drawRightString(555,y,r[4])
        c.showPage()
    c.save()
rl(out+'/reportlab.pdf'); rl(out+'/letters.pdf',True)
p=FPDF(format='A4',unit='pt'); p.set_auto_page_break(False); p.add_font('D','','/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf' if __import__('os').path.exists('/usr/share/fonts/liberation-sans-fonts/LiberationSans-Regular.ttf') else sys.argv[2])
for q in range(0,120,40):
    p.add_page(); p.set_font('D','',9)
    for k,r in enumerate([['TANGGAL','KETERANGAN','DEBET','KREDIT','SALDO']]+rows[q:q+40]):
        p.set_xy(40,60+k*16)
        for w,t,a in zip((50,210,80,90,85),r,'LLRRR'): p.cell(w,14,t,align=a,border=1)
p.output(out+'/fpdf.pdf')
h='<table border=1 style="font:9pt sans-serif;width:100%"><tr><th>TANGGAL<th>KETERANGAN<th>DEBET<th>KREDIT<th>SALDO</tr>'+''.join('<tr>'+''.join(f'<td align="{"right" if i>1 else "left"}">'+c.replace('&','&amp;')+'</td>' for i,c in enumerate(r))+'</tr>' for r in rows)+'</table>'
open(out+'/office.html','w').write('<meta charset=utf8>'+h)
