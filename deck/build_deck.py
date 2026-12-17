from pathlib import Path
import csv,math,json,statistics as st
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
D=Path(__file__).resolve().parent
W,H=1080,607.5
for name,file in [('N','DejaVuSans.ttf'),('B','DejaVuSans-Bold.ttf')]:
 pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
C=Canvas(str(D/'Molekuler_Docking_PYL2_ABA_Sunum.pdf'),pagesize=(W,H))
C.setTitle('Moleküler docking: PYL2 ve ABA'); C.setAuthor('Burak Şanlı')
ink='#182843'; low='#475A69'; paper='#F7F6F1'; navy='#102635'; teal='#006B62'; green='#8EE6D1'; yellow='#F7BD65'; line='#D4DED7'; blue='#3562A0'
page=0
def col(v): return HexColor(v)
def txt(x,y,s,n=20,c=ink,b=False):
 C.setFont('B' if b else 'N',n);C.setFillColor(col(c));C.drawString(x,H-y-n*.83,str(s))
def wraps(s,w,n,b=False):
 out=[]; f='B' if b else 'N'
 for seg in s.split('\n'):
  last=''
  for wd in seg.split():
   new=f'{last} {wd}'.strip()
   if pdfmetrics.stringWidth(new,f,n)>w and last: out.append(last);last=wd
   else:last=new
  out.append(last)
 return out
def para(x,y,s,w,n=20,c=low,b=False,lead=None):
 lead=lead or n*1.39
 for i,l in enumerate(wraps(s,w,n,b)):txt(x,y+i*lead,l,n,c,b)
 return y+len(wraps(s,w,n,b))*lead
def box(x,y,w,h,c,r=0):
 C.setFillColor(col(c)); C.roundRect(x,H-y-h,w,h,r,fill=1,stroke=0)
def l(x,y,a,b,c=line,w=1):
 C.setStrokeColor(col(c));C.setLineWidth(w);C.line(x,H-y,a,H-b)
def dot(x,y,r,c):
 C.setFillColor(col(c));C.circle(x,H-y,r,fill=1,stroke=0)
def start(k,title=None,sub=None,dark=False,source=None):
 global page
 page+=1;box(0,0,W,H,navy if dark else paper); f=green if dark else teal
 txt(52,36,k.upper(),13,f,True)
 if title:
  para(52,68,title,976,36,'#FFFFFF' if dark else ink,True)
 if sub:para(53,126,sub,970,19,'#B6CFD1' if dark else low)
 l(52,568,1028,568,'#35515B' if dark else line,1)
 txt(52,579,source or 'BURAK ŞANLI   /   YAPISAL BİYOİNFORMATİK',10,'#9EBDBF' if dark else low,True)
 txt(995,577,f'{page:02d}',14,green if dark else teal,True)
def end():C.showPage()
def entries(x,y,w,it,dark=False):
 for h,p in it:
  txt(x,y,h,22,green if dark else teal,True);y=para(x,y+33,p,w,19,'#E2EEF0' if dark else low)+25
 return y
def divider(x,y,s,w=976):
 box(x,y,w,45,'#DFEEE5',7);para(x+14,y+12,s,w-28,15,teal,True)
def dotarrow(x,y,a,b):
 l(x,y,a,b,'#93A8A6',2); ang=math.atan2(b-y,a-x)
 for q in [-.55,.55]:l(a,b,a-9*math.cos(ang+q),b-9*math.sin(ang+q),'#93A8A6',2)
pdb=D.parent/'3KB0.pdb'
if not pdb.exists():pdb=D.parent/'inputs'/'3KB0.pdb'
atoms=[]
if pdb.exists():
 for s in pdb.read_text().splitlines():
  if s.startswith(('ATOM  ','HETATM')) and s[21]=='A':
   ca=s.startswith('ATOM  ') and s[12:16].strip()=='CA'
   lig=s.startswith('HETATM') and s[17:20]=='A8S' and s[76:78].strip() not in ('D','H')
   if ca or lig: atoms.append((ca,lig,*[float(s[i:i+8]) for i in (30,38,46)],s[76:78].strip()))
def molecule(x,y,w,h,dark=True,zoom=False,actual=None):
 if not atoms:return
 lig=[a for a in atoms if a[1]]; ca=[a for a in atoms if a[0]]
 center=[st.mean(a[i] for a in lig) for i in (2,3,4)]
 if zoom:ca=[a for a in ca if math.dist(a[2:5],center)<13.2]
 def proj(a):
  u,v,t=[a[i]-center[i-2] for i in (2,3,4)]
  return (.87*u-.50*t,.20*u+.92*v+.28*t,.43*u-.38*v+.81*t)
 allp=[proj(a) for a in ca+lig]; dx=max(q[0] for q in allp)-min(q[0] for q in allp);dy=max(q[1] for q in allp)-min(q[1] for q in allp)
 k=min(w/(dx+3),h/(dy+3)); mx=(max(q[0] for q in allp)+min(q[0] for q in allp))/2;my=(max(q[1] for q in allp)+min(q[1] for q in allp))/2
 def xy(a):
  i,j,z=proj(a);return x+w/2+(i-mx)*k,y+h/2+(j-my)*k
 for a,b in sorted(zip(ca,ca[1:]),key=lambda t:sum(proj(a)[2] for a in t)):
  if math.dist(a[2:5],b[2:5])<4.5:l(*xy(a),*xy(b),'#51998E' if dark else '#8CBCAF',4.4 if zoom else 3.6)
 for a in ca:
  if zoom:dot(*xy(a),2.1,'#A2BEB5')
 for i,a in enumerate(lig):
  for b in lig[i+1:]:
   if .9<math.dist(a[2:5],b[2:5])<1.64:l(*xy(a),*xy(b),'#F3AA58' if dark else '#B46A12',3.4)
 for a in lig:dot(*xy(a),5.2 if zoom else 4.1,'#F7BD65' if a[-1]!='O' else '#FF8177')
 if actual:
  for i,a in enumerate(actual):
   for b in actual[i+1:]:
    if .9<math.dist(a[2:5],b[2:5])<1.64:l(*xy(a),*xy(b),'#3562A0',3)
  for a in actual:dot(*xy(a),3.5,'#3F70AD')
def stepgrid(items,y=210,dark=False):
 n=len(items);w=976/n
 for i,(h,p) in enumerate(items):
  x=52+i*w;txt(x,y,f'0{i+1}',27,green if dark else teal,True)
  l(x,y+47,x+w-16,y+47,'#35515B' if dark else line)
  yy=para(x,y+63,h,w-20,23,'#FFFFFF' if dark else ink,True)
  para(x,yy+12,p,w-23,18,'#C9DFDF' if dark else low)
def read_data():
 for p in [D.parent/'pilot_summary.json',D.parent/'run_summary.csv',D.parent/'data-run'/'run_summary.csv',D/'pilot_summary.json']:
  if not p.exists():continue
  if p.suffix=='.csv':
   with p.open() as f: return list(csv.DictReader(f))
  d=json.loads(p.read_text())
  if isinstance(d,list):return d
  for k in ('runs','rows','results'):
   if isinstance(d.get(k),list):return d[k]
 return []
def val(d,ks):
 for k in ks:
  if k in d and d[k] is not None and d[k]!='':return float(d[k])
 raise ValueError(ks)
def results():
 ok=[]
 for d in read_data():
  try:ok.append((int(val(d,('seed','tohum'))),int(val(d,('exhaustiveness','budget'))),val(d,('top1_rmsd','top1_rmsd_A','top1_rmsd_angstrom','top_rmsd','rmsd_top1')),val(d,('best_rmsd','best_rmsd_A','best_rmsd_angstrom','rmsd_best','oracle_rmsd')),val(d,('seconds','elapsed_s','wall_seconds','runtime_s','duration_s'))))
  except (ValueError,TypeError):continue
 return ok
def fmt(x,d=2):return f'{x:.{d}f}'.replace('.',',')
start('SERTAN ÇEVİK İLE BİYOINFORMATİK ÇALIŞMASI',dark=True)
box(575,78,450,420,'#183543',15)
molecule(594,87,410,380)
txt(606,471,'3KB0 koordinatları: PYL2 izi ve kristaldeki ABA',12,green,True)
para(52,127,'Moleküler\ndocking',475,62,'#FFFFFF',True,71)
para(54,304,'Bir bitki hormonunun bağlanma\npozunu yeniden bulmak',480,27,'#C3DEDC',False,36)
txt(54,480,'Burak Şanlı',23,green,True)
txt(54,519,'Arabidopsis thaliana  /  PYL2 ve ABA',15,'#C3DEDC')
end()
start('01  /  ARAŞTIRMA SORUSU','Nohut proteomundan yapısal soruya','Kuraklık ortak bağlamdır. Proteom çalışmasıyla yapısal pilot, farklı ölçümlere dayanır.',source='ÇEVİK VE ARK., 2019: PMID 30837371    /    RCSB PDB: 3KB0')
entries(52,209,430,[('Nohut çalışması','Çevik ve arkadaşları C. reticulatum ile C. arietinum türlerinin kuraklığa verdiği fizyolojik yanıtı ve yaprak proteomunu karşılaştırdı.'),('Bizim pilotumuz','Arabidopsis PYL2 reseptöründe ABA’nın kristalde gözlenen bağlanma pozunu hesaplamalı olarak yeniden yerleştiriyoruz.')])
l(545,210,545,503)
entries(581,209,425,[('Biyolog ne sorar?','ABA reseptörü hormonu hangi bölgede ve nasıl karşılar?'),('Mühendis ne sorar?','Arama algoritması deneysel konuma yakın bir aday üretebiliyor mu? Skor o adayı öne alıyor mu?')])
divider(52,510,'Nohutta protein ifadesi, ABA bağlanması veya kuraklık direnci hakkında yeni deneysel iddia yok.')
end()
start('01  /  BİYOLOJİK MEKANİZMA','ABA, kuraklık yanıtına nasıl bağlanır?','Docking, sinyal yolunun tek bir adımını inceler: hormonun reseptöre yerleşmesi.',source='MELCHER VE ARK., NATURE 462, 602–608 (2009)    /    DOI: 10.1038/NATURE08613')
stepgrid([('Su stresi','Bitkide ABA sinyali, su kaybına karşı verilen yanıtın bir parçasıdır.'),('PYL2’ye bağlanma','ABA cebe yerleştiğinde gate ve latch döngülerinin konumu değişebilir.'),('PP2C baskılanması','ABA bağlamış reseptör, bazı PP2C fosfatazlarını baskılayabilir.'),('Sinyal yanıtı','SnRK2 etkinliği ve aşağı akış yanıtları bağlamı tamamlar.')],216)
divider(52,490,'Bu pilot PYL2–ABA pozunu ölçer. PP2C, SnRK2 veya bütün bitki fenotipi deneyin çıktısı değildir.')
end()
start('02  /  DENEYSEL VERİ','Kristal yapıyı referans alıyoruz','ABA’nın deneysel konumunu saklıyoruz. Docking motoru cebi bilir, referans pozu doğrudan kullanmaz.',source='RCSB PDB: 3KB0 (1,95 Å), 3KAZ (1,85 Å)    /    RCSB ARŞİV KOORDİNATLARI')
box(52,176,532,368,'#E4EEE6',13)
molecule(80,181,470,327,False,True)
txt(71,515,'3KB0: gerçek koordinatlardan 2B cep görünümü',13,teal,True)
entries(621,184,405,[('3KB0   /   Bağlı reseptör','Arabidopsis PYL2 ve ABA, X-ışını kristal yapısı. Ligand bileşeni: A8S.'),('3KAZ   /   ABA’sız reseptör','Cep konformasyonu değiştiğinde aynı yaklaşımın nasıl davrandığı ayrıca denenebilir.'),('Kapsam','Cebin konumu biliniyor. Bu, kör bağlanma yeri keşfi değil.')])
end()
start('02  /  VERİ HAZIRLAMA','Aynı yapıdan üç ayrı dosya','Yanlış kimyasal temsil, motor hata vermese bile skor ve pozları değiştirebilir.')
stepgrid([('Reseptör','3KB0 zincir A. Bu pilotta protein sabit. Su ve diğer protein dışı kayıtlar reseptöre dahil değil.'),('Hareketli ligand','ABA karboksilat olarak, kristalden bağımsız 3B başlangıçla hazırlanır. Yük: −1.'),('Kristal referans','19 ağır atomun kristal koordinatı ayrı saklanır. Kimyasal eşdeğerlik dikkate alınır.')])
divider(52,494,'Aynı koordinat sistemi korunur. Ligand sonucu kendi başına hizalayıp konum hatasını silmeyiz.')
end()
start('03  /  OPTİMİZASYON','Vina, bir ağacı değil poz uzayını arar','Bir poz, ligandın üç boyutlu konumunu, yönünü ve esnek bağ açılarını tanımlar.',True,'TROTT & OLSON, 2010    /    DOI: 10.1002/JCC.21334')
stepgrid([('Rastgele adım','Yeni konum, yön veya bağ burulması dene. Başka bir yerel minimumu keşfetmeye çalış.'),('BFGS','Puanın nasıl değiştiğine bak. Bu eğim bilgisini kullanarak yakındaki daha iyi pozu ara.'),('Metropolis','Daha düşük puanlı pozu kabul et. Bazen daha yüksek puanlı bir pozdan da devam et.'),('Tekrar ve sıra','Farklı hareketler ve başlangıçlar dene. Bulunan benzer adayları grupla ve sırala.')],210,True)
para(53,491,'Kutu arama bölgesidir. Etkileşim ızgarası skor hesabını hızlandırır; ligand ızgara düğümlerine kilitlenmez.',960,18,green,True)
end()
start('03  /  YÖNTEMİN SEÇİMİ','İlk deney için neden Vina?','Önce aynı kristal yapı üzerinde aramayı ve sıralamayı ayrı ayrı sınayabiliyoruz.',source='VINA: DOI 10.1002/JCC.21334    /    AUTODOCK4: 10.1002/JCC.21256    /    GNINA: 10.1186/S13321-021-00522-2')
entries(52,198,450,[('Vina','Küresel arama ile yerel iyileştirmeyi birleştirir. Tohum ve arama bütçesi deneyi tekrar etmeye imkân verir.'),('AutoDock4','Farklı genetik arama ve skor sistemi. Geçişte iki şey birden değişir; farkı tek başına aramaya bağlayamayız.')])
l(558,200,558,479)
entries(592,198,420,[('GNINA','Yakın bir aday zaten varsa sabit pozları farklı bir modelle tekrar sıralamak, skor etkisini ayrı incelemeyi sağlar.'),('Izgara taraması','İki değişkenli bir ders örneği için anlaşılır. Çok sayıda esnek bağ ve sürekli parametrede aday sayısı hızla büyür.')])
divider(52,503,'Bir seferde bir değişken. Daha iyi sonuç, başka sistemlerde üstünlük kanıtı değildir.')
end()
start('04  /  YAZILIM TASARIMI','Ham pozdan grafiğe geri iz bırak','Bir grafikteki her değer, çalıştığı girdiye ve ayara kadar izlenebilir olmalı.')
stepgrid([('Ayar','Yapı kimliği, kutu, tohum, motor sürümü ve A/B bütçesi.'),('Çalıştırıcı','Her denemenin ham pozunu, logunu, süresini ve hata durumunu sakla.'),('Bağımsız ölçüm','Ağır atomları eşleştir. Kristal poza göre RMSD’yi ölç. Temasları ayrı özetle.'),('R analizi','Birinci poz ve en yakın pozu ayrı oku. Aynı tohumları eşleştir; grafik ve tabloyu üret.')],211)
divider(52,494,'R grafik ve istatistik üretir; docking işini Vina yürütür. Grafiği değiştirmek için deneyi tekrar çalıştırma.')
end()
start('05  /  ÖLÇÜM','Skor, RMSD ve temas aynı şey değil','Birinde modelin sırası, diğerinde deneysel referansa göre geometrik fark vardır.')
entries(52,176,535,[('Vina skoru','Motorun adayları sıralamak için verdiği tahmin. Deneysel bağlanma afinitesi yerine kullanılamaz.'),('Kristale göre RMSD','Aynı protein çerçevesinde eşlenmiş ağır atomların konum farkını tek değerde özetler.'),('Temaslar','Benzer RMSD’ye rağmen kalıntı temasları değişebilir. Mesafe, hidrojen bağının tek başına kanıtı değildir.')])
box(620,190,407,292,'#E3EFE7',13)
txt(646,213,'ÖRNEK   /   2 ATOM',14,teal,True)
txt(646,251,'0 Å ve 2 Å sapma',26,ink,True)
para(646,317,'√((0² + 2²) / 2)',343,27,teal,True)
txt(646,375,'≈ 1,41 Å',31,ink,True)
para(646,435,'Temsili hesap. Deney sonucu değildir.',339,14,low)
divider(52,505,'Vina çıktısında ilk pozun kendi göreli RMSD’si sıfırdır. Bu, kristalle tam eşleştiği anlamına gelmez.')
end()
start('05  /  ÖLÇÜM KONTROLÜ','Doğru metrik için proteini sabitle','Ligandın bütün atomları yana 5 Å kaydıysa, şekli korunsa da bağlanma pozu değişmiştir.')
def schema(x,y,offset,lab):
 box(x,y,451,236,'#E5EFE8',12)
 for a,b in [(37,90),(54,112),(61,150),(95,172),(137,187),(193,183),(226,174),(261,146),(280,119),(299,92)]:
  dot(x+a,y+b,8,'#8ABAAF')
 for a,b in [(138,123),(159,102),(181,116)]:
  dot(x+a,y+b,7,teal);dot(x+a+offset,y+b,4,'#D18532')
 txt(x+23,y+17,lab,16,ink,True)
schema(52,194,70,'PROTEİN ÇERÇEVESİNDE ÖLÇ')
schema(576,194,0,'LİGANDI AYRI HİZALARSAN')
para(52,450,'Kayma görünür. Bu, docking pozunu doğru biçimde sınar.',442,19,low)
para(576,450,'Kayma gizlenir. Artık yalnızca ligandın şekline bakmış olursun.',450,19,low)
txt(52,527,'Temsili şema: yeşil referans, turuncu tahmin.',13,teal,True)
end()
start('06  /  DENEY TASARIMI','Arama bütçesini eşlenmiş A/B ile sına','İlk pilot: 8 eşlenmiş tohum, 1 CPU, sabit zincir A ve karşı dengelenmiş A/B çalışma sırası.')
stepgrid([('Sabit tut','PYL2, ABA, kutu, skor, ön işleme ve kaynak sınırları değişmesin.'),('Tek ayarı değiştir','Exhaustiveness 4 ve 16. Her iki bütçeyi de aynı tohum listesiyle çalıştır.'),('Üç sonuç ölç','Birinci pozun RMSD’si, en yakın adayın RMSD’si ve süreyi her eş için yaz.'),('Kanıtın sınırı','Tohumlar biyolojik örnek değildir. Bu sonuç yalnızca çalışılan sistem ve ayarlara aittir.')],211)
para(53,452,'Kutu: 20 × 20 × 20 Å. Süre ölçümü yalnızca arama çağrısını kapsar; ızgara hazırlığı dahil değil.',965,15,teal,True)
divider(52,494,'Birinci sıra kötü ama yakın aday varsa, arama ve sıralamayı ayrı teşhis et.')
end()
R=results()
budgets=sorted(set(x[1] for x in R))
isdata=len(budgets)>=2
pt=[]
start('07  /  SONUÇLAR','Arama bütçesi ve birinci poz','Her çizgi aynı tohumla yapılan iki çalışmayı eşleştirir.' if isdata else 'Sonuçlar doğrulandığında aynı tohumun A ve B değerleri yan yana gösterilir.',source='VERİ: DATA-RUN/RUN_SUMMARY.CSV   /   AĞIR ATOM RMSD, KRİSTAL 3KB0 REFERANSI')
if isdata:
 A,B=[{x[0]:x for x in R if x[1]==p} for p in budgets[:2]]
 seeds=sorted(set(A)&set(B));pt=[(A[s][2],B[s][2]) for s in seeds]
 if pt:
  ymax=max(2.5,math.ceil(max(max(p) for p in pt)))
  def yp(z):return 450-239*z/ymax
  for i in range(5):
   z=ymax*i/4;l(132,yp(z),650,yp(z));txt(66,yp(z)-8,fmt(z,2),13,low)
  txt(68,172,'Kristale göre top-1 RMSD (Å)',15,ink,True)
  l(132,yp(2),650,yp(2),'#91B4AC',2);txt(650,yp(2)-8,'2 Å',13,teal,True)
  for i,(a,b) in enumerate(pt):
   c=[teal,blue,'#B66536','#7852AE','#116C7A','#B24174'][i%6];l(246,yp(a),544,yp(b),c,1.6);dot(246,yp(a),3.7,c);dot(544,yp(b),3.7,c)
  txt(160,464,f'A: exhaustiveness {budgets[0]}',15,ink,True);txt(461,464,f'B: exhaustiveness {budgets[1]}',15,ink,True)
  para(67,505,f'N = {len(pt)} eşlenmiş tohum. Benzer RMSD değerlerine sahip çizgiler üst üste gelebilir.',600,13,low)
  entries(748,194,275,[('Medyan eşli fark',fmt(st.median([b-a for a,b in pt]),3)+' Å (B − A)'),('Eşik içinde',f'A: {sum(a<=2 for a,b in pt)}/{len(pt)}; B: {sum(b<=2 for a,b in pt)}/{len(pt)}.'),('A ve B medyanı',f'{fmt(st.median(a for a,b in pt),3)} Å ve {fmt(st.median(b for a,b in pt),3)} Å.')])
else:
 entries(54,209,560,[('Ölçümler bekleniyor','Bu sunum taslağında deney henüz sonuçlanmadı. Gerçek pozlar ve ölçüm çıktıları gelmeden grafik veya başarı oranı verilmeyecek.'),('Okuma kuralı','Eşli farkı B eksi A olarak hesapla. Negatif RMSD farkı geometrik yakınlaşma, pozitif süre farkı ek hesaplama demek.')])
end()
no_success=isdata and all(q[3]>2 for q in R)
start('07  /  SONUÇLAR','İki kolda da 2 Å eşiği geçilmedi' if no_success else 'Aday üretme başarısı ile sıralama','Birinci poz da döndürülen diğer adaylar da önceden belirlenen eşiğe ulaşmadı.' if no_success else 'Yakın bir poz bulunabilir, fakat birinci sırada yer almayabilir.',source='VERİ: DATA-RUN/RUN_SUMMARY.CSV   /   YALNIZCA EŞLENEN KOŞULAR')
if isdata and pt:
 for i,(budget,group) in enumerate(zip(budgets,(A,B))):
  g=[group[s] for s in seeds];x=52+i*500; yy=198
  txt(x,yy,f'exhaustiveness = {budget}',22,teal,True)
  for j,(name,colno) in enumerate([('Top-1 RMSD ≤ 2 Å',2),('En yakın aday RMSD ≤ 2 Å',3)]):
   n=sum(q[colno]<=2 for q in g); y=yy+69+j*83
   txt(x,y,name,16,ink,True);box(x,y+34,321,12,'#D9E4DA',5)
   if n:box(x,y+34,321*n/len(g),12,teal if j==0 else blue,5)
   txt(x+332,y+29,f'{n}/{len(g)}  (%{fmt(100*n/len(g),1)})',15,ink,True)
  para(x,yy+249,f'Medyan süre: {fmt(st.median(q[4] for q in g),3)} sn',465,17,low,True)
 divider(52,500,f'B/A eşli süre oranı medyanı: {fmt(st.median(B[z][4]/A[z][4] for z in seeds),2)}×. Payda her kolda aynı {len(seeds)} tohum.')
else:
 entries(54,208,830,[('Henüz gözlenmiş sonuç yok','Top-1 ve herhangi bir aday için başarı oranları ayrı ayrı hesaplanacak. Payda poz sayısı değil, tamamlanan eşlenmiş aramaların sayısı olacak.'),('Örnek okuma','Aday başarısı yüksek, birinci sıra düşükse daha uzun arama yerine sabit adayları yeniden sıralama seçeneği incelenebilir.')])
end()
apo_file=D.parent/'apo-run'/'apo_metrics.csv'
apo=[]
if apo_file.exists():
 with apo_file.open() as ff:
  apo=[float(x['rmsd_to_holo_reference_A']) for x in csv.DictReader(ff) if x['rank']=='1']
start('08  /  SINIRLAR','Hangi iddiayı taşıyabiliriz?','Rakam iyi çıktığında bile deney tasarımının dışında kalan sonucu genelleme.',True)
entries(53,191,455,[('Söyleyebiliriz','Bu yapı ve hazırlık koşullarında kristal poza ne kadar yaklaştık. Arama bütçesinin gözlenen RMSD ve süreyle ilişkisini betimleyebiliriz.'),('3KAZ keşifsel kontrolü',f'ABA içermeyen C zinciri, 3KB0 A zincirine Cα ile hizalandı. {len(apo)} tohumda 3KB0 referansına göre medyan top-1 RMSD: {fmt(st.median(apo),3)} Å.' if apo else 'ABA içermeyen C zinciri, 3KB0 A zincirine Cα ile hizalanarak ayrı bir kontrol olarak ele alınır.')],True)
l(548,196,548,499,'#35515B')
entries(584,191,443,[('Söyleyemeyiz','ABA afinitesini deneyle doğruladık, PYL2 etkinliğini ölçtük ya da nohutun kuraklığa dayanacağını gösterdik.'),('Apo ölçümünün sınırı','3KAZ’da ABA yoktur. BU2 ve su çıkarıldı; RMSD 3KB0’daki ABA’ya göre ölçüldü. Ayrı bir apo referansı veya bağlanma deneyi yoktur.')],True)
end()
def raw_pose(rec):
 op=[D.parent/'data-run'/rec['arm']/rec['seed']/'poses.pdbqt',D.parent/'runs'/rec['arm']/rec['seed']/'poses.pdbqt']
 for p in op:
  if not p.exists():continue
  vals=[]
  for q in p.read_text().split('ENDMDL',1)[0].splitlines():
   if not q.startswith(('ATOM  ','HETATM')) or q.split()[-1] in ('H','HD','HS'): continue
   vals.append((False,True,*[float(q[i:i+8]) for i in (30,38,46)],q.split()[-1][0]))
  if len(vals)==19:return vals
 return None
raw=[d for d in read_data() if all(k in d for k in ('arm','seed','top1_rmsd_A','top1_contact_jaccard')) and raw_pose(d)]
if len(raw)>1:
 ordered=sorted(raw,key=lambda d:float(d['top1_rmsd_A']))
 chosen=[ordered[0],ordered[-1]]
 start('09  /  POZ GÖRSELİ','Aynı cepte en yakın ve en uzak top-1','Gösterilen örnekler tüm koşular arasındaki iki uçtur. Her iki panelde aynı açı kullanıldı.',source='3KB0 KRİSTAL KOORDİNATLARI VE VINA HAM POZLARI    /    TAHMİN POZLARI AYRI HİZALANMADI')
 for i,rec in enumerate(chosen):
  x=52+502*i
  box(x,184,474,330,'#E5EFE8',12)
  txt(x+14,197,('EN DÜŞÜK' if i==0 else 'EN YÜKSEK')+' RMSD',15,teal,True)
  molecule(x+16,217,438,236,False,True,raw_pose(rec))
  textval=f"Kol {rec['arm']}, tohum {rec['seed']}   /   {fmt(float(rec['top1_rmsd_A']))} Å"
  txt(x+14,458,textval,18,ink,True)
  txt(x+14,486,'Temas Jaccard: '+fmt(float(rec['top1_contact_jaccard'])),12,low)
 dot(57,542,5,'#F7BD65');txt(68,534,'Kristal ABA',13,low,True)
 dot(190,542,5,'#3F70AD');txt(201,534,'Tahmin',13,low,True)
 txt(305,534,'İz: PYL2 Cα. Temas Jaccard = 4 Å içindeki kalıntıların kesişimi / birleşimi.',13,low)
 end()
else:
 start('09  /  AKTARIM','Bir sonraki protein için çalışma planı','Hocanın vereceği yeni bir sistemde aynı mühendislik sırasını uygula.')
 stepgrid([('Soruyu daralt','Bir bağlanma yeri mi arıyoruz, bilinen pozu mu yeniden üretiyoruz?'),('Referansı denetle','Deneysel yapı, ligand kimliği, zincir ve veri kalitesi uyuşuyor mu?'),('Pilotu doğrula','İlk çalışmada dosya biçimini, ham çıktıyı, atom eşleme ve skor yönünü doğrula.'),('Sonucu savun','Hangi ölçü, hangi payda, hangi sınırlama? İddiayı ham çıktıya kadar izleyebil.')],210)
 divider(52,499,'Temel ilke: Modelin beğendiği pozla deneyde gözlenen pozu birbirinden ayır.')
 end()
start('10  /  KAYNAKLAR','Kaynaklar ve çalışma dosyaları','Literatür, deneysel yapı ve algoritma belgeleri birbirine karıştırılmadan kullanıldı.')
refs=[
 ('Çevik ve ark. (2019)','Comparative physiological and leaf proteome analysis in chickpea. PMID 30837371.','https://pubmed.ncbi.nlm.nih.gov/30837371/'),
 ('Melcher ve ark. (2009)','A gate-latch-lock mechanism for hormone signalling by abscisic acid receptors.','https://doi.org/10.1038/nature08613'),
 ('RCSB Protein Data Bank','3KB0: ABA bağlı PYL2. 3KAZ: ABA’sız PYL2, kaynak yapı.','https://www.rcsb.org/structure/3KB0'),
 ('Trott & Olson (2010)','AutoDock Vina: skor, optimizasyon ve çok iş parçacıklı çalışma.','https://doi.org/10.1002/jcc.21334'),
 ('GitHub çalışma alanı','Kod, girişler, literatür notları ve deney sonuçları için belge dizini.','https://github.com/sanlibrk/Molek-ler-Docking')]
for i,(a,b,url) in enumerate(refs):
 y=184+i*68;txt(53,y,a,19,teal,True);para(350,y+1,b,678,16,low)
 C.linkURL(url,(52,H-y-27,1030,H-y),relative=0,thickness=0)
 l(52,y+37,1028,y+37)
end()
C.save()
print(page, 'sayfa', len(R), 'deney satırı')
