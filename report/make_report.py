from pathlib import Path
from shutil import copyfile
import argparse
import csv
import json
from statistics import median
import re
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
parser = argparse.ArgumentParser(description='Build academic report from confirmed experiment outputs.')
parser.add_argument('--draft', action='store_true')
parser.add_argument('--data', type=Path, default=PARENT/'pilot_summary.json')
parser.add_argument('--figures', type=Path, default=PARENT/'figures')
parser.add_argument('--archive', type=Path, default=PARENT/'data-run',
                    help='Directory containing run_summary.csv and protocol.json')
parser.add_argument('--apo', type=Path, default=PARENT/'apo-run',
                    help='Optional directory containing apo_metrics.csv and apo_protocol.json')
parser.add_argument('--out', type=Path, default=None)
args = parser.parse_args()
output = args.out or HERE / ('taslak' if args.draft else 'output')
output.mkdir(exist_ok=True)
figdir = output / 'sekiller'
figdir.mkdir(exist_ok=True)
src = (HERE/'rapor-sablon.md').read_text(encoding='utf-8')

def num(x, n=2):
    return f'{x:.{n}f}'.replace('.', ',')

def prop(k, n):
    return f'{k}/{n} (%{num(100*k/n,1)})'

def figure(name, caption):
    p = args.figures/(name+'.png')
    if not p.exists():
        if args.draft: return f'!note: Taslak: {caption}'
        raise FileNotFoundError(p)
    copyfile(p, figdir/p.name)
    return f'![{caption}](sekiller/{p.name})'

if args.draft:
    changes = dict(ABSTRACT_RESULTS='Deney sonuçları bekleniyor; bu sayısal sonuç içermeyen taslaktır.',
                   METHOD_DETAIL='Kesin çalışma parametreleri deney kayıtlarıyla birlikte eklenecek.',
                   DESIGN_DETAIL='Koşu ayarları yalnız doğrulanmış kayıtlar üzerinden raporlanacaktır.',
                   RESULTS_TABLE='Henüz veri yok.',
                   RESULTS_TEXT='Taslak: bu bölüm doğrulanmış pilot sonuçlarını içerecek.',
                   PAIRED_FIGURE='!note: Taslak: eşlenmiş sonuç grafiği.',
                   POSE_FIGURE='!note: Taslak: poz üst üste bindirme grafiği.',
                   POSE_DEMO='', APO_TABLE_ROLE='Keşifsel karşılaştırma adayı',
                   APO_SECTION='',
                   APO_DISCUSSION='Ligandsız yapının nasıl davrandığı henüz ölçülmemiştir.')
else:
    d = json.loads(args.data.read_text(encoding='utf-8'))
    a,b = d['groups']['A'], d['groups']['B']
    assert a['n'] == b['n'] == len(d['seeds']) and a['n'] > 0
    for g in (a,b):
        assert 0 <= g['top1_success'] <= g['best_success'] <= g['n']
        assert 0 <= g['best_median_rmsd_A'] <= g['top1_median_rmsd_A']
        assert g['median_seconds'] > 0
    pair = d['paired']
    da = pair['median_B_minus_A_top1_A']
    db = pair['median_B_minus_A_best_A']
    dr = pair['median_B_over_A_seconds']
    def speed(v): return 'daha uzun' if v > 1.005 else ('daha kısa' if v < 0.995 else 'benzer')
    ptime = f'{num(dr)}×'
    decision = ('Her iki bütçede hiçbir aday önceden belirlenen 2,00 Å ölçütünü karşılamadı.'
                if not a['best_success'] and not b['best_success'] else
                'Eşik altındaki en iyi aday oranları, aramanın ve sıralamanın katkısını ayrı yorumlamayı gerektirir.')

    rows = [
        ('Arama bütçesi','exhaustiveness','exhaustiveness'),
        ('Geçerli koşu',a['n'],b['n']),
        ('Birinci poz RMSD medyanı',num(a['top1_median_rmsd_A'],3)+' Å',num(b['top1_median_rmsd_A'],3)+' Å'),
        ('En yakın aday RMSD medyanı',num(a['best_median_rmsd_A'],3)+' Å',num(b['best_median_rmsd_A'],3)+' Å'),
        ('Birinci poz ≤ 2,00 Å',prop(a['top1_success'],a['n']),prop(b['top1_success'],b['n'])),
        ('En az bir aday ≤ 2,00 Å',prop(a['best_success'],a['n']),prop(b['best_success'],b['n'])),
        ('Süre medyanı',num(a['median_seconds'])+' s',num(b['median_seconds'])+' s'),
    ]
    table = f"| Ölçüt | A: düşük ({a['exhaustiveness']}) | B: yüksek ({b['exhaustiveness']}) |\n| --- | --- | --- |\n"
    table += '\n'.join(f'| {k} | {v} | {w} |' for k,v,w in rows[1:])
    archive = next((p for p in [args.data.parent, args.archive] if (p/'run_summary.csv').exists() and (p/'protocol.json').exists()),None)
    observed = []
    contact_text = ''
    pose_demo = ''
    apo_path = args.apo
    apo_abstract = ''
    apo_section = ''
    apo_role = 'Keşifsel karşılaştırma adayı; bu raporda sonuç bildirilmemiştir'
    apo_discussion = 'Ligandsız yapının nasıl davrandığı bu raporda ölçülmemiştir.'
    if archive:
        with (archive/'run_summary.csv').open(newline='') as f:
            observed=list(csv.DictReader(f))
        assert len(observed) == a['n']+b['n']
        gmed=lambda arm,key: median(float(t[key]) for t in observed if t['arm']==arm)
        candidate_n = sum(int(t['positions_returned']) for t in observed)
        n_contact_support = len(json.loads((archive/'protocol.json').read_text())['crystal_contacts'])
        contact_text=(f" Ayrıca {candidate_n} aday poz döndürüldü. Kristalde 4,0 Å ağır atom mesafesiyle {n_contact_support} temaslı kalıntı tanımlandı. "
                      f"İlk pozun temas-kümesi Jaccard medyanı A’da {num(gmed('A','top1_contact_jaccard'),3)}, B’de {num(gmed('B','top1_contact_jaccard'),3)}; Vina skorlarının medyanı sırasıyla {num(gmed('A','top1_score'),3)} ve {num(gmed('B','top1_score'),3)} kcal/mol. "
                      f"Bu geometrik yakınlık, tek başına hidrojen bağı veya afinite kanıtı değildir.")
        if all(int(t['best_rank']) == 1 for t in observed):
            contact_text += " Her koşuda kristale en yakın aday, Vina’nın ilk sırasındaydı."

    if archive and (archive/'A'/'11'/'metrics.csv').is_file():
        with (archive/'A'/'11'/'metrics.csv').open(newline='') as f:
            row = next(csv.DictReader(f))
        ref_contacts = set(json.loads((archive/'protocol.json').read_text())['crystal_contacts'])
        contacts = set(row['contact_residues'].split(';'))
        absent=sorted(ref_contacts-contacts); extra=sorted(contacts-ref_contacts)
        trim=lambda s: ' '.join(s.split())
        pose_demo=(f"<b>Şekildeki örnek (tohum 11, A, ilk poz):</b> Kristalde {len(ref_contacts)}, tahminde {len(contacts)} kalıntı temas olarak sayıldı; {len(ref_contacts&contacts)} ortak. "
                   f"Jaccard = {len(ref_contacts&contacts)}/{len(ref_contacts|contacts)} = {num(float(row['contact_jaccard']),3)}.")
        if absent and extra:
            pose_demo+=f" Örneğin {trim(absent[0])} eşik dışında, {trim(extra[0])} yeni yakınlık. "
        if (archive/'seed11_contacts.json').is_file():
            ext=json.loads((archive/'seed11_contacts.json').read_text())
            m=ext['arms']['A']['atom_deviation_A']
            atom,dist=max(m.items(),key=lambda z:z[1])
            pose_demo+=f"En büyük ağır atom sapması {atom} için {num(dist,3)} Å. "
        pose_demo+="İzdüşüm iki boyutlu, RMSD hesabı ise sabit protein çerçevesinde üç boyutludur."
    if all((apo_path/f).is_file() for f in ['apo_metrics.csv','apo_protocol.json']):
        protocol = json.loads((apo_path/'apo_protocol.json').read_text(encoding='utf-8'))
        with (apo_path/'apo_metrics.csv').open(newline='') as f:
            raw = list(csv.DictReader(f))
        apos=[]
        for seed in protocol['seeds']:
            r = sorted((q for q in raw if int(q['seed']) == seed), key=lambda q: int(q['rank']))
            assert r and int(r[0]['rank']) == 1 and len({q['rank'] for q in r}) == len(r)
            closest = min(r, key=lambda q: float(q['rmsd_to_holo_reference_A']))
            apos.append((seed, float(r[0]['rmsd_to_holo_reference_A']),float(closest['rmsd_to_holo_reference_A']),int(closest['rank']),float(r[0]['score_kcal_mol'])))
        nn=len(apos)
        holo={int(row['seed']):float(row['top1_rmsd_A']) for row in observed if row['arm']=='A'}
        st1 = prop(sum(x[1]<=2.0 for x in apos),nn)
        stb = prop(sum(x[2]<=2.0 for x in apos),nn)
        import os
        os.environ.setdefault('MPLCONFIGDIR','/tmp/docking-mpl')
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        fig,ax=plt.subplots(figsize=(9,3.15),dpi=200,layout='constrained')
        fig.patch.set_facecolor('#EDF5F0')
        ax.set_facecolor('#EDF5F0')
        x=range(nn); ids=[z[0] for z in apos]
        ax.scatter(x,[z[1] for z in apos],s=96,color='#AA452B',label='Apo · ilk sıra')
        ax.scatter(x,[z[2] for z in apos],s=76,marker='D',color='#007768',label='Apo · en yakın aday')
        if all(z in holo for z in ids):
            ax.scatter(x,[holo[z] for z in ids],s=106,marker='x',color='#1F315F',label='Holo A · ilk sıra')
        ax.axhline(2,linewidth=1,color='#48615C',ls='--',label='2 Å referans çizgisi')
        ax.set_xticks(list(x),[str(z) for z in ids]); ax.set_xlabel('Arama tohumu')
        ax.set_ylabel('Holo kristal poza RMSD (Å)');ax.set_ylim(0,max(7,max(z[1] for z in apos)+1))
        ax.set_xlim(-0.37,nn-0.63);ax.grid(axis='y',alpha=.20)
        ax.spines[['top','right']].set_visible(False)
        ax.legend(loc='upper center',bbox_to_anchor=(.5,1.14),ncol=4,fontsize=8,frameon=False)
        fig.savefig(figdir/'apo.png',dpi=180)
        plt.close(fig)
        ar = '\n'.join(f'| {seed} | {num(top,3)} Å | {num(best,3)} Å | {rank} | {num(score,3)} |' for seed,top,best,rank,score in apos)
        apo_abstract = f' Ligandsız 3KAZ kontrolünde ilk pozun holo referansa RMSD medyanı {num(median(z[1] for z in apos),3)} Å bulundu (n={nn}).'
        apo_role = 'Keşifsel çapraz yerleştirme; referans yine 3KB0 (Bölüm 6.2)'
        apo_discussion = 'Ligandsız yapıda yapılan çapraz yerleştirme yalnız holo referansa yakınlığı ölçer; 3KAZ için deneysel ABA bağlanma pozu yerine geçmez.'
        apo_caption = 'Apo ve aynı tohumlu holo A pozları, aynı holo referansa göre değerlendirilmiştir.' if all(z in holo for z in ids) else 'Apo pozları, holo kristal referansa göre değerlendirilmiştir.'
        apo_section = f'''<!-- PAGE -->
!kicker: 03.B / KEŞİFSEL SONUÇ
# Ligandsız reseptörle kontrol
## 6.2. 3KAZ çapraz yerleştirme
3KAZ zincir C, 3KB0 zincir A ile {protocol['matched_CA']} eşleşmiş Cα koordinatı kullanılarak Kabsch dönüşümüyle aynı koordinat sistemine getirildi. Hizalama Cα RMSD’si {num(protocol['CA_alignment_RMSD_A'],3)} Å’dur; bu, ligand RMSD'si değildir. BU2 ve su kayıtları kullanılmadı. Arama kutusu holo deneyindekiyle aynı merkezde ve boyutta; arama bütçesi {protocol['exhaustiveness']}. 3KAZ’da deneysel ABA pozu bulunmadığından, tüm ligand uzaklıkları aynı 3KB0 holo kristal ABA pozuna göredir.

| Tohum | İlk poz | En yakın aday | En yakın sıra | İlk skor<br/>(kcal/mol) |
| --- | --- | --- | --- | --- |
{ar}

![Şekil 2. {apo_caption}](sekiller/apo.png)

İlk poz RMSD medyanı {num(median(z[1] for z in apos),3)} Å; en yakın aday RMSD medyanı {num(median(z[2] for z in apos),3)} Å. 2 Å ölçütü ilk pozda {st1}, herhangi bir adayda {stb}; bu sayılar yalnız holo poza yakınlığı ifade eder.

!note: Apo ve holo girdileri farklı yapısal durumlardır. Aradaki fark, reseptör durumunun etkisini araştırmak için başlangıç noktasıdır; tek başına bir mekanizma veya afinitenin kanıtı değildir.
'''
    changes = dict(
        ABSTRACT_RESULTS=(f"Toplam {a['n']} eşleşmede birinci poz RMSD medyanı A’da {num(a['top1_median_rmsd_A'],3)} Å, B’de {num(b['top1_median_rmsd_A'],3)} Å bulundu. Birinci pozda 2,00 Å başarı oranları sırasıyla {prop(a['top1_success'],a['n'])} ve {prop(b['top1_success'],b['n'])} idi. Tohum bazında eşlenmiş B/A çalışma süresi oranının medyanı {ptime} ölçüldü. {decision}{apo_abstract}"),
        METHOD_DETAIL=d.get('report_method_detail','A8S: A/189, 19 ağır atom; kutu merkezi (25,659; −20,584; −12,907) Å, boyut 20 × 20 × 20 Å. Ligand konformeri: RDKit ETKDGv3 (tohum 2026), MMFF; PDBQT hazırlığı: Meeko 0.7.1. Vina 1.2.7, tek CPU; ızgara adımı 0,375 Å. En çok 9 poz, en iyiye göre 5 kcal/mol enerji aralığı. Duvar saati süresi yalnız docking çağrısını kapsar; ızgara hazırlığı ve dosya çıkışı hariçtir.'),
        DESIGN_DETAIL=(f"A: exhaustiveness = {a['exhaustiveness']}; B: exhaustiveness = {b['exhaustiveness']}. Her iki koşul için aynı {a['n']} tohum kullanıldı: "+', '.join(map(str,d['seeds']))+". Koşu sırası tohumlar arasında AB/BA olarak dönüşümlü tutuldu; girdiler ve skor modeli sabit kaldı. Karşılaştırma medyanları, eşleşme içindeki farklardan hesaplandı; iki grup medyanının doğrudan farkını temsil etmez."),
        RESULTS_TABLE=table,
        RESULTS_TEXT=(f"Eşlenmiş B−A farklarının medyanı birinci poz için {num(da,3)} Å, en yakın aday için {num(db,3)} Å. Eşlenmiş süre oranının medyanı {ptime}; yüksek bütçeli çalışmanın süresi bu karşılaştırmada {speed(dr)}. RMSD farkı betimleyicidir; örnek küçük olduğu için bir üstünlük testi olarak okunmamalıdır." + contact_text),
        PAIRED_FIGURE=figure('paired', 'Şekil 1. Aynı tohumla yürütülen A ve B çalışmaları eşli olarak gösterilmiştir.'),
        POSE_FIGURE=figure('poses', f'Şekil {3 if apo_section else 2}. Kristal referans ve hesaplanan pozların yapı üzerinde görsel karşılaştırması.'),
        POSE_DEMO=pose_demo, APO_TABLE_ROLE=apo_role, APO_SECTION=apo_section, APO_DISCUSSION=apo_discussion)
for k, val in changes.items(): src=src.replace('{{'+k+'}}', val)
assert '{{' not in src
md = re.sub(r'^!kicker: (.+)$', r'**\1**', src, flags=re.M)
md = re.sub(r'^!(?:subtitle|author|meta): (.+)$', r'\1  ', md, flags=re.M)
md = re.sub(r'^!(?:note|flag): (.+)$', r'> \1', md, flags=re.M)
md = md.replace('<!-- PAGE -->', '---')
(output/'PYL2-ABA-Akademik-Rapor.md').write_text(md,encoding='utf-8')

fontroot=Path('/usr/share/fonts/truetype/noto/')
for alias,fn in {
    'Text':'NotoSans-Regular.ttf','TextBold':'NotoSans-Bold.ttf','TextItalic':'NotoSans-Italic.ttf',
    'Display':'NotoSerif-Bold.ttf'}.items():
    pdfmetrics.registerFont(TTFont(alias, fontroot/fn))
pdfmetrics.registerFont(TTFont('MathFallback','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFontFamily('Text',normal='Text',bold='TextBold',italic='TextItalic',boldItalic='TextBold')
INK='#16312D'; MUTE='#48615C'; GRN='#007768'; LIGHT='#EDF5F0'; LINE='#CBDCD4'; MID='#263C39'; WHITE='#FFFFFF'
style=lambda name,**kwargs: ParagraphStyle(name,**kwargs)
styles={
    'text':style('Body', fontName='Text',fontSize=10.25,leading=14.8,textColor=MID,spaceAfter=9),
    'head':style('Head',fontName='Display',fontSize=27,leading=33,textColor=INK,spaceAfter=16,keepWithNext=True),
    'h2':style('Sub',fontName='TextBold',fontSize=14,leading=19,textColor=INK,spaceBefore=4,spaceAfter=7,keepWithNext=True),
    'kicker':style('Kicker',fontName='TextBold',fontSize=9,leading=14,textColor=GRN,spaceAfter=8,keepWithNext=True),
    'subtitle':style('Subtitle',fontName='Text',fontSize=14,leading=20,textColor=MUTE,spaceAfter=16,keepWithNext=True),
    'author':style('Author',fontName='TextBold',fontSize=10,leading=14,textColor=MID,spaceAfter=3,keepWithNext=True),
    'meta':style('Meta',fontName='Text',fontSize=9,leading=13,textColor=MUTE,spaceAfter=18,keepWithNext=True),
    'cell':style('Cell',fontName='Text',fontSize=9.3,leading=13,textColor=MID),
    'cell-head':style('CellH',fontName='TextBold',fontSize=9.3,leading=13,textColor=WHITE),
    'caption':style('Caption',fontName='TextItalic',fontSize=8.9,leading=13,textColor=MUTE,spaceBefore=6,spaceAfter=12),
    'ref':style('Ref',fontName='Text',fontSize=8.65,leading=12.5,textColor=MID,spaceAfter=7),
}
width,height=A4
FRAME=width-104-12
def markup(text):
    allowed=('b','i')
    clean=escape(text).replace('&lt;br/&gt;','<br/>')
    clean=re.sub(r'[→−≤]',lambda m:f'<font name="MathFallback">{m[0]}</font>',clean)
    for s in allowed:
        clean=clean.replace('&lt;'+s+'&gt;','<'+s+'>').replace('&lt;/'+s+'&gt;','</'+s+'>')
    clean=re.sub(r'`([^`]+)`',r'<font color="#007768">\1</font>',clean)
    clean=re.sub(r'https://[^\s<>]+',lambda m:f'<link href="{m[0]}" color="{GRN}">{m[0]}</link>',clean)
    return clean
def para(s,k='text'):
    return Paragraph(markup(s),styles[k])
def box(s,flag=False):
    t=Table([[para(s,'cell')]],colWidths=[FRAME],hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor(LIGHT)),
       ('LINEBEFORE',(0,0),(0,0),2.4,colors.HexColor(GRN)),
       ('LEFTPADDING',(0,0),(-1,-1),12),('RIGHTPADDING',(0,0),(-1,-1),12),
       ('TOPPADDING',(0,0),(-1,-1),9),('BOTTOMPADDING',(0,0),(-1,-1),9)]))
    return t
def table(lines):
    rows=[[x.strip() for x in l.strip('|').split('|')] for l in lines]
    rows.pop(1)
    widths=[.31,.35,.34] if rows[0][0] in ('Kayıt','Aşama') else ([.13,.23,.24,.22,.18] if len(rows[0])==5 else [.50,.25,.25])
    t=Table([[para(x,'cell-head' if i==0 else 'cell') for x in row] for i,row in enumerate(rows)],
            colWidths=[FRAME*x for x in widths],hAlign='LEFT',repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor(INK)),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor(LIGHT),colors.white]),('LINEBELOW',(0,-1),(-1,-1),.6,colors.HexColor(LINE)),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
    return t
def pic(filename, caption):
    p=output/filename
    w,h=ImageReader(p).getSize()
    scale=min(FRAME/w,250/h)
    im=Image(p,width=w*scale,height=h*scale)
    im.hAlign='CENTER'
    return [im,para(caption,'caption')]
story=[]
for pi,page in enumerate(src.split('<!-- PAGE -->')):
    current=[]; buffered=[]
    for line in page.strip().splitlines()+['']:
        line=line.strip()
        if line.startswith('|'): buffered.append(line); continue
        if buffered: current.extend([table(buffered),Spacer(1,11)]); buffered=[]
        if not line: continue
        for prefix,key in [('!kicker: ','kicker'),('!subtitle: ','subtitle'),('!author: ','author'),('!meta: ','meta'),('# ','head'),('## ','h2')]:
            if line.startswith(prefix):
                current.append(para(line[len(prefix):],key)); break
        else:
            if line.startswith(('!note: ','!flag: ')):
                current.extend([box(line.split(': ',1)[1]),Spacer(1,9)])
            elif line.startswith('!['):
                m=re.fullmatch(r'!\[(.*)\]\((.*)\)',line)
                current.extend(pic(m[2],m[1]))
            elif re.match(r'^\[\d+\]',line):
                current.append(para(line,'ref'))
            elif line.startswith('- '):
                current.append(para('• '+line[2:]))
            else: current.append(para(line))
    if pi:
        story.append(PageBreak())
    story.extend(current)

def decorate(c,doc):
    c.setTitle('PYL2-ABA moleküler docking: akademik çalışma raporu')
    c.setAuthor('Burak Şanlı')
    c.setStrokeColor(colors.HexColor(LINE)); c.setLineWidth(0.67)
    c.line(52,height-45,width-52,height-45)
    c.line(52,43,width-52,43)
    c.setFont('TextBold',8.2); c.setFillColor(colors.HexColor(GRN))
    c.drawString(52,height-35,'MOLEKÜLER DOCKING')
    c.setFillColor(colors.HexColor(MUTE)); c.setFont('Text',8.2)
    c.drawRightString(width-52,height-35,'PYL2 / ABA')
    c.drawString(52,28,'BURAK ŞANLI   /   AKADEMİK ÇALIŞMA RAPORU')
    c.setFillColor(colors.HexColor(GRN)); c.setFont('TextBold',9)
    c.drawRightString(width-52,28,f'{doc.page:02d}')
out=output/'PYL2-ABA-Akademik-Rapor.pdf'
SimpleDocTemplate(str(out),pagesize=A4,leftMargin=52,rightMargin=52,topMargin=63,bottomMargin=57).build(story,onFirstPage=decorate,onLaterPages=decorate)
print(out)
