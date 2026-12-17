from pathlib import Path
from math import sin, cos, exp, pi
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, Color, white
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics

ROOT = Path(__file__).resolve().parent
base = Path('/usr/share/fonts/truetype')
for name, f in {'Body': 'dejavu/DejaVuSans.ttf', 'Bold': 'dejavu/DejaVuSans-Bold.ttf',
                'Title': 'dejavu/DejaVuSerif.ttf', 'Mono': 'dejavu/DejaVuSansMono.ttf'}.items():
    pdfmetrics.registerFont(TTFont(name,str(base/f)))
pdfmetrics.registerFontFamily('Body',normal='Body',bold='Bold',italic='Body',boldItalic='Bold')
W,H=A4; M=48; CW=W-2*M
ink='#152a32'; accent='#117968'; teal='#15786f'; orange='#b95437'; gold='#f5bb68'; light='#eaf4f1'; pale='#f7f5ed'; muted='#476267'; line='#c9dbd6'; dark='#123238'; teal2='#83dfc3'
c=canvas.Canvas(str(ROOT/'Molekuler_Docking_Ogrenme_Rehberi.pdf'),pagesize=A4)
c.setTitle('Moleküler Docking | Uygulamalı öğrenme rehberi')
c.setSubject('PYL2–ABA: deney tasarımı, algoritma, doğrulama ve uygulama')
y=0

def color(s): return HexColor(s)
def text(x,y,t,fs=10,f='Body',col=ink):
    c.setFillColor(color(col)); c.setFont(f,fs); c.drawString(x,y,t)
def lf(x,y,x2,y2,col=line,w=.8):
    c.setStrokeColor(color(col)); c.setLineWidth(w); c.line(x,y,x2,y2)
def rr(x,y,w,h,bg=light,stroke=None,r=10):
    c.setFillColor(color(bg)); c.setStrokeColor(color(stroke or bg)); c.roundRect(x,y,w,h,r,fill=1,stroke=int(stroke is not None))
def circ(x,y,r,col):
    c.setFillColor(color(col)); c.circle(x,y,r,stroke=0,fill=1)
def para(s,x,top,w=0,size=11.1,leading=16.7,col=ink,font='Body'):
    w=w or CW
    ps=ParagraphStyle('custom',fontName=font,fontSize=size,leading=leading,textColor=color(col))
    p=Paragraph(s,ps); _,h=p.wrap(w,H); p.drawOn(c,x,top-h); return top-h
def section(s):
    global y
    text(M,y,s,13,'Bold',teal); y-=21
def p(s,gap=9):
    global y
    y=para(s,M,y)-gap
def sub(s):
    global y
    text(M,y,s,10,'Bold'); y-=16
def card(label,s,bg=light,col=accent):
    global y
    ps=ParagraphStyle('measure',fontName='Body',fontSize=10.2,leading=15.3,textColor=color(ink))
    q=Paragraph(s,ps); _,h=q.wrap(CW-28,H)
    box=h+43
    rr(M,y-box,CW,box,bg)
    text(M+14,y-20,label,9,'Bold',col)
    q.drawOn(c,M+14,y-box+12)
    y-=box+17
def codeblock(lines):
    global y
    h=20+14*len(lines)
    rr(M,y-h,CW,h,dark)
    for i,l in enumerate(lines):
        assert pdfmetrics.stringWidth(l,'Mono',8.5)<CW-26
        text(M+13,y-18-14*i,l,8.5,'Mono','#ecf8f6')
    y-=h+14
def head(n,tag,title,lead):
    global y
    c.setFillColor(color('#fcfcf7')); c.rect(0,0,W,H,fill=1,stroke=0)
    c.setFillColor(color(teal)); c.rect(0,H-6,W,6,fill=1,stroke=0)
    text(M,H-40,f'İNCELEME REHBERİ   /   {n:02d}  {tag}',9,'Bold',teal)
    y=para(title,M,H-57,CW,24,28,ink,'Title')-12
    y=para(lead,M,y,CW,10.3,15,muted)-18
def footer(n):
    if n!=1:
        assert y >= 58,(n,y)
        lf(M,48,W-M,48)
        text(M,30,'MOLEKÜLER DOCKING  /  PYL2 & ABA',8,'Bold',muted)
        c.setFont('Bold',9); c.setFillColor(color(teal)); c.drawRightString(W-M,30,f'{n:02d} / 08')
    c.showPage()
def link(label,url,top):
    return para(f'<link href="{url}" color="{teal}"><u>{label}</u></link>',M,top,CW,8.7,13)-3
def locator_graph(x,y,w,h):
    # Schematic energy terrain, not empirical.
    rr(x,y,w,h,'#f0f5ec',line)
    xx=x+25; yy=y+25; ww=w-50
    pts=[]
    for i in range(121):
        z=i/120
        v=35+0.55*(1-z)*70-40*exp(-((z-.26)/.10)**2)-50*exp(-((z-.76)/.14)**2)
        pts.append((xx+z*ww,yy+v))
    c.setStrokeColor(color(teal)); c.setLineWidth(2.8)
    e=c.beginPath(); e.moveTo(*pts[0])
    for pt in pts[1:]: e.lineTo(*pt)
    c.drawPath(e)
    for i, name, offset in [(31,'Yerel çukur', -10),(93,'Daha düşük skor',-24)]:
        px,py=pts[i]; circ(px,py,4,orange); text(px+offset,py+12,name,8,'Bold',orange)
    xx1,yy1=pts[38];xx2,yy2=pts[80]
    c.setStrokeColor(color(orange));c.setLineWidth(1);c.setDash(3,3)
    e=c.beginPath();e.moveTo(xx1,yy1+7);e.curveTo(xx1+28,yy1+60,xx2-25,yy2+62,xx2,yy2+10)
    c.drawPath(e);c.setDash()
    text(x+20,y+h-25,'ŞEMATİK SKOR YÜZEYİ',8,'Bold',teal)
    text(x+w-150,y+11,'Poz uzayının temsili kesiti',7.6,'Body',muted)
def paired_graph(x,y,w,h):
    rr(x,y,w,h,'#f3f8f6',line)
    x1=x+105;x2=x+w-125;y0=y+28; dy=22
    for v in [0,1,2,3,4]:
        yy=y0+v*dy;lf(x1-23,yy,x2+27,yy,'#d3e6df',.6);text(x1-42,yy-2,str(v),7,'Body',muted)
    c.setDash(4,3);lf(x1-23,y0+2*dy,x2+27,y0+2*dy,orange,1);c.setDash()
    for seed,a,b,col in [(11,3.2,1.4,teal),(22,1.8,2.2,orange),(33,2.7,2.0,'#5867a0')]:
        lf(x1,y0+a*dy,x2,y0+b*dy,col,2.3)
        circ(x1,y0+a*dy,3.2,col); circ(x2,y0+b*dy,3.2,col)
        text(x1+6,y0+a*dy+2,str(seed),7,'Bold',col)
    text(x1-12,y+11,'A',9,'Bold'); text(x2-3,y+11,'B',9,'Bold')
    text(x+19,y+h-15,'İlk poz RMSD (Å) · sentetik örnek',8,'Bold',teal)
    text(x2+28,y0+2*dy-3,'2 Å',7,'Bold',orange)

# 01 Cover
c.setFillColor(color(dark));c.rect(0,0,W,H,fill=1,stroke=0)
c.setFillColor(color(teal2));c.rect(M,H-126,67,4,fill=1,stroke=0)
text(M,H-96,'YAPISAL BİYOİNFORMATİK   /   UYGULAMA REHBERİ',9,'Bold',teal2)
para('Moleküler<br/>Docking',M,H-150,420,48,51,'#f6fbf6','Title')
para('Bir bağlanma pozunu tahminden<br/>denetlenebilir bilimsel sonuçlara taşıma',M,H-264,445,15,21,'#d6ede5')
# Deliberately stylized pocket illustration
nodes=[(234,330,11),(262,368,14),(302,393,16),(345,407,12),(399,395,15),(438,371,17),(456,334,13),(444,290,14),(412,260,10),(366,247,15),(314,255,13),(275,277,10)]
for i,(xx,yy,r) in enumerate(nodes):
    if i>0: lf(nodes[i-1][0],nodes[i-1][1],xx,yy,'#4b9d91',3)
    circ(xx,yy,r,'#2b6c68');circ(xx-2,yy+3,r*.27,teal2)
for i,(xx,yy) in enumerate([(308,333),(334,350),(365,339),(391,355),(411,340)]):
    if i>0: lf(prev[0],prev[1],xx,yy,'#e9985d',3)
    circ(xx,yy,6,gold);prev=(xx,yy)
for x,y1,x2,y2 in [(107,375,258,368),(155,310,309,333)]:
    lf(x,y1,x2,y2,'#6eb6a7',.8)
text(M,371,'PYL2 cebi',9,'Bold','#c3ede5')
text(M,306,'ABA pozu',9,'Bold',gold)
text(M,230,'Şematik cep çizimi. Kristal koordinatları veya deney sonucu değildir.',8,'Body','#c3ede5')
lf(M,205,W-M,205,'#3e7777')
para('<b>Bu rehberde:</b> girdi hazırlığı • Vina algoritması • RMSD • eşleştirilmiş A/B • R ile analiz • çözümlü alıştırmalar',M,186,CW,10.5,16,'#f2fbf8')
text(M,83,'BURAK ŞANLI   /   GENETİK VE BİLGİSAYAR MÜHENDİSLİĞİ',8,'Bold',teal2)
text(M,57,'Öğrenme rehberi · Akademik deney raporundan ayrı',8,'Body','#bfe1db')
footer(1)

head(2,'BİYOLOJİK SORU','Bir molekül nerede ve nasıl durur?','Ana örnek: Arabidopsis thaliana reseptörü PYL2 ve kuraklık sinyalinde rol alan absisik asit (ABA).')
section('Dört kavramı birbirinden ayır')
for label,s in [
('Reseptör','Bağlanma bölgesini taşıyan protein: PYL2.'),
('Ligand','Pozu tahmin edilen molekül: ABA.'),
('Bağlanma cebi','Ligandın kabaca yerleşebildiği üç boyutlu bölge.'),
('Poz','Ligandın konumu, yönü ve esnek bağlarının aldığı biçim.')]:
    p(f'<b>{label}.</b> {s}',5)
y-=9
section('Bir nokta değil, üç katman')
p('<b>Genetik:</b> Hangi genin hangi proteini kodladığını ve hangi dizinin incelendiğini sorarız. Gen dizisi, bağlanma cebinin atom koordinatları değildir.')
p('<b>Yapısal biyoloji:</b> X-ışını kristal yapısı, atomların konumları için bir deneysel model sağlar. <b>3KB0</b>, ABA bağlı PYL2 yapısıdır; 1,95 Å yapının çözünürlüğü, tahminin hatası değildir. <b>3KAZ</b>, ligandsız PYL2’dir.')
p('<b>Hesaplama:</b> Vina aday pozlar üretir. Tahmin edilen pozları, aynı protein çerçevesinde kristal referansla karşılaştırırız. R ise bu ölçümleri tabloya ve grafiğe dönüştürür.')
card('İNCELEME SINIRI','Sertan Çevik ve arkadaşlarının nohut yaprak proteomu çalışması kuraklık bağlamını verir. Bu projedeki PYL2 kristali Arabidopsis’e aittir. Docking, nohutta protein bolluğunu, tarla dayanıklılığını veya ABA’nın etkisini ölçmez.',' #f8efe3'.strip(),orange)
section('Bildiğimiz cebi kullanınca neyi sınarız?')
p('3KB0’da ABA’yı reseptörden ayırıp onun deneysel pozunu doğrulama için saklıyoruz. Cep konumu kristalden biliniyor. Dolayısıyla soru <b>“Cebi keşfedebilir miyim?”</b> değil, <b>“Bilinen cebin içinde kristale yakın bir poz geri bulabilir miyim?”</b>')
card('CEP KİMYASINI OKU','Bir pozun yalnızca cebin içinde olması yeterli değildir. Ligandın yönü değiştiğinde, hangi atomların hangi amino asitlere yaklaştığı da değişebilir. Bir cep görseli çizip iki aday yön ve aralarındaki olası temas farkını işaretle.','#e8eff6')
footer(2)

head(3,'YAPI VE GİRDİLER','Bir kristal dosyası, üç rol','Aynı kaynaktan çıkan dosyaların birinde hedefin cevabı vardır. Motor girişi ile doğrulama referansı karıştırılmaz.')
for label,s,bg in [
('01  RESEPTÖR · PYL2','ABA’yı protein girdisinden ayır. Zinciri, cepteki eksikleri, alternatif konumları ve yapısal su kararlarını kaydet. “Sil” veya “tut” her su için otomatik bilimsel kural değildir.',light),
('02  LİGAND · ABA','Stereoizomer, bağ düzeni, protonlanma ve hareketli bağların kimyasal temsili korunmalı. Kristal pozu başlangıç cevabı olarak motora koyma; bağımsız başlangıç geometrisini belgele.','#e8eff6'),
('03  REFERANS · KRİSTAL POZ','Kristaldeki ABA’nın koordinatları doğrulayıcının cevabıdır. Kutu bilinen cep çevresinde tarif edildiği için, konum bilgisi deney tasarımında kullanılmıştır. Bu durumda bağımsız test seti iddiası yoktur.','#f8efe3')]:
    card(label,s,bg)
section('Laboratuvar sorusu → yazılım kontrolü')
p('<b>Genetikçi:</b> “Aynı kimyasal ABA’yı mı modelliyorum?” <b>Mühendis:</b> “Kimlik, kiralite ve bağ bilgisi dosya dönüşümünden sonra aynı mı?” Aynı adlı iki dosya, aynı kimyasal model olduğu anlamına gelmez.')
p('<b>Pratik kayıt:</b> PDB erişim kodu, zincir/ligand örneği, kullanılan araç ve sürümler, kaynak dosya özetleri, seçilen kutu ve hazırlık kararları. Hazırlık yanlışsa Vina yine çalışabilir.')
codeblock(['# Hazırlanmış girdiler varsa işlevsel pilot:', 'vina --config pilot.txt'])
p('Pilot kabulü: beklenen çıktı oluştu mu, pozlar okunuyor mu, beklenen ligand atomları duruyor mu? Hata kodu ve ham log saklanır. İşlevsel başarı, doğru poz bulunduğu anlamına gelmez.')
footer(3)

head(4,'ALGORİTMA','Ağaç değil, sürekli bir arama','Vina, öteleme, yönelim ve aktif bağ burulmalarından oluşan bir poz uzayında düşük skorlu adaylar arar.')
locator_graph(M,y-131,CW,131); y-=150
section('Arama motoru nasıl ilerler?')
p('<b>1. Rastgele değişiklik.</b> Bir konumu, yönü veya esnek bağ açısını değiştir. Tek bir ilk çukura bağlı kalmamak için adayların çevresi farklı noktalardan yoklanır.')
p('<b>2. BFGS ile yerel iyileştirme.</b> Skorun eğimini ve eğimdeki değişimi kullanarak yakındaki iyi bir noktaya ilerle. Tam bir küresel tarama yapmaz.')
p('<b>3. Metropolis kabulü.</b> Daha iyi yerel çözüme geç; bazen daha kötü bir çözümden devam etmeye de izin ver. Bu, başka bir çukuru keşfetme şansı verir; küresel minimum garantisi vermez.')
card('ARAMA KUTUSU ≠ HESAPLAMA IZGARASI','Kutu arama bölgesini tarif eder. Izgara sabit reseptör katkılarını önceden hesaplayıp skor sorgularını hızlandırır. Aradaki konumlar enterpolasyonla değerlendirilebilir; ligand yalnızca ızgara noktalarında durmaz.')
section('Alternatif, teşhise göre seçilir')
p('<b>AutoDock4:</b> Popülasyon tabanlı farklı bir arama örneğidir; skor da değiştiği için sonuç farkını sadece aramaya bağlayamazsın. <b>GNINA:</b> Aynı aday havuzunda yeniden sıralama, “Yakın poz zaten var ama geride mi?” sorusunu sınar.')
footer(4)

head(5,'DOĞRULAMA','Skor, yakınlık ve temas farklıdır','Bir tahminin doğruya yakın olup olmadığını, motorun hangi adayı tercih ettiğiyle karıştırma.')
for label,s,bg in [
('VİNA SKORU','“Model hangi adayı tercih etti?” Çıktıdaki affinity bir deneysel bağlanma afinitesi ölçümü değildir.',light),
('KRİSTALE GÖRE RMSD','“Eşlenen ağır atomlar nereye kadar saptı?” Protein koordinat çerçevesinde, kimyasal eşdeğer atom eşlemeleri gözetilerek hesaplanır.','#e8eff6'),
('CEP TEMASLARI','“Hangi yakınlıklar korunuyor?” Tanımlı mesafe ve gerekiyorsa açı kuralıyla incelenir; yakın atom çifti tek başına hidrojen bağı demek değildir.','#f8efe3')]:
    card(label,s,bg)
section('İki atomla RMSD hesabı')
codeblock(['Sapmalar: 0 Å ve 2 Å', 'RMSD = karekök((0² + 2²) / 2) = 1,41 Å'])
p('Ligandın bütün atomları protein sabitken 5 Å yana kaymışsa poz RMSD’si 5 Å olur. Ligandı tek başına üst üste getirip bu ötelemeyi yok etmek, docking hatasını gizler. Yapılar farklı dosyalardaysa önce gerekirse proteinleri hizala ve <b>aynı dönüşümü</b> liganda uygula.')
p('Konsoldaki <b>dist from best mode</b> sütunları kristale göre değildir; Vina’nın birinci adayına göre farkı gösterir. Birinci satırın sıfır olması beklenir.')
card('KÜÇÜK ALIŞTIRMA','Birinci poz 2,6 Å, ikinci 1,1 Å. İkinci pozun skoru daha zayıf. Geometri hedefleniyorsa hangi aday daha iyi? Vina hangisini öne aldı? <b>Yanıt:</b> İkinci poz kristale daha yakın; birinci poz modelin en üst tercihi.','#e8eff6')
footer(5)

head(6,'EŞLEŞTİRİLMİŞ DENEY','Arama bütçesi gerçekten işe yaradı mı?','Bir seferde tek ayarı değiştir: aşağıdaki sayılar öğretim amaçlıdır, gerçek PYL2 ölçümü değildir.')
paired_graph(M,y-149,CW,149);y-=165
section('Aynı tohumla iki koşu')
p('<b>A:</b> daha düşük arama bütçesi. <b>B:</b> daha yüksek exhaustiveness. Yapı, ligand kimyası, kutu, skor, sürüm, aday sınırı ve CPU ayarı aynı kalır. Tohumlar biyolojik tekrar değildir; sadece aynı hesaplama sorusuna farklı başlangıç dizileriyle bakarız.')
p('Örneğin tohum 11’de <b>3,2 Å → 1,4 Å</b>. Eşlenmiş fark B−A = <b>−1,8 Å</b>. Süre 5’ten 15 saniyeye çıkarsa 3 kat süre harcanmıştır. Tohum 22’de ok ters yöne gittiği için “her koşu iyileşti” yazamayız.')
card('İKİ AYRI BAŞARI SORUSU','Birinci poz eşik içinde mi? Raporlanan adaylardan herhangi biri eşik içinde mi? İlk soru hem aramayı hem sıralamayı, ikinci soru yakın bir aday üretilip üretilmediğini değerlendirir.')
p('Raporla: her eşin ham değerleri, RMSD ve süre farkları, hangi tarafa kaç eşin geçtiği, planlanan ve tamamlanan koşu sayıları, birinci poz ile en yakın adayın ayrı sonuçları. Çöken koşunun eşini grafikten düşürmen gerekirse nedeni açıkla; başarısı ölçülmemiş koşuyu başarı kabul etme.')
sub('Grafiği kendi başına oku')
p('Üç çizginin ikisi aşağı, biri yukarı gider. B−A farkları −1,8, +0,4 ve −0,7 Å, medyan −0,7 Å. Çizgiler farklı yönlere gittiği için “ortalama iyileşti” cümlesini, bireysel değişkenlik ve örnek sayısı olmadan kullanma.')
footer(6)

head(7,'KOD VE ANALİZ','Grafikten ham poza geri git','Yazılımı ayırmak, daha hızlı grafik üretmekten önce bilimsel sonucun denetlenmesini sağlar.')
section('Dört bileşen, dört sorumluluk')
for title,s in [
('AYAR','Girdi kimliği, Vina sürümü, kutu, tohumlar ve A/B bütçesi.'),
('ÇALIŞTIRICI','Her tohum ve kol için ayrı ham poz, log, süre ve durum.'),
('DOĞRULAYICI','Atom eşleme ve yapısal çerçeve kontrolü; kristal RMSD ve temas tablosu.'),
('R ANALİZİ','Her eşin farkı, doğru payda, başarısız koşular ve grafik.')]:
    p(f'<b>{title}</b>  {s}',4)
y-=10
section('Base R ile örnek: sıralama mı, arama mı?')
codeblock([
'poz <- data.frame(tohum=rep(c(11,22,33),each=2),',
'                  sira=rep(1:2,3),',
'                  rmsd=c(3.4,0.9,1.1,2.4,2.8,1.5))',
'ilk <- subset(poz, sira == 1)',
'en_yakin <- aggregate(rmsd ~ tohum, poz, min)',
'c(ilk=mean(ilk$rmsd <= 2), yakin=mean(en_yakin$rmsd <= 2))*100'
])
p('Bir satır bir poz. <b>subset</b> her tohumun ilk pozunu bırakır. <b>aggregate</b> her tohumun minimum RMSD’sini bulur. <b>mean(… ≤ 2)</b>, doğru değerleri 1 ve yanlışları 0 sayarak oran verir. Payda altı poz değil, üç koşudur; ilk poz <b>1/3 (%33,3)</b>, herhangi bir poz <b>3/3 (%100)</b>. Bu tablo öğretim amaçlıdır.')
card('KANIT İZİ','Grafik → ölçüm satırı → koşu kimliği → ham poz ve log → deney ayarı ve kaynak yapı. Renk değiştirmek için docking’i yeniden hesaplama; tabloyu yeniden üretmeyi ve girdiyi izlemeyi mümkün kıl.')
footer(7)

head(8,'PEKİŞTİRME','Beş soru, beş tanı','Önce yanıtını kendin ver; sonra doğru açıklamayı karşılaştır.')
questions=[
('1. İlk satırda RMSD 0 yazıyor. Kristali birebir bulduk mu?','Hayır. Konsol RMSD’si birinci adayı yine kendisiyle karşılaştırıyor. Kristal RMSD bağımsız hesaplanır.'),
('2. Kristale yakın poz ikinci sırada. Bütçeyi hemen artırmalı mıyız?','Yakın poz zaten üretildi. Önce skorlama/sıralama tercihine bak; adayları değiştirmeden alternatif skorla yeniden sıralamak ayrımı korur.'),
('3. Yeni bütçede de yakın poz yok. Kesin algoritma mı yanlış?','Hayır. Kimyasal hazırlık, kutu, reseptör konformasyonu, skor ve bütçe ayrı aday nedenler. Önce pilot kayıtlarını ve referans eşlemeyi denetle.'),
('4. Tohum eşlerinden biri çöktü. Payda ne olmalı?','Planlanan ve geçerli eş sayısını ayrı yaz. Eşlenmiş RMSD farkı sadece iki tarafı ölçülebilen eşte çıkar; hatalı koşu görünür kalır.'),
('5. Bu sonuç nohutun kuraklığa dayanıklı olduğunu kanıtlar mı?','Hayır. Deney Arabidopsis’te belirli bir protein–ligand pozunu sınar. Nohut dayanıklılığı doku, genotip, çevre ve biyolojik deney gerektiren ayrı sorudur.')
]
for q,a in questions:
    p(f'<b>{q}</b><br/>{a}',10)
section('Daha ileri okumak için')
for label,url in [
('Ders 1: Docking mantığı ve R alıştırması','https://github.com/sanlibrk/Molek-ler-Docking/blob/main/dersler/01-docking-mantigi-ve-R.md'),
('Ders 2: Algoritma, mimari ve alternatifler','https://github.com/sanlibrk/Molek-ler-Docking/blob/main/dersler/02-algoritma-mimari-alternatifler.md'),
('Ders 3: Kristal referans, pilot ve eşleştirilmiş A/B','https://github.com/sanlibrk/Molek-ler-Docking/blob/main/dersler/03-pilot-dogrulama-ve-ab.md'),
('Literatür: Çevik ve ark. (2019) · Melcher ve ark. (2009)','https://github.com/sanlibrk/Molek-ler-Docking/blob/main/docs/literatur-incelemesi.md'),
('Yöntem: Trott ve Olson, AutoDock Vina (2010)','https://doi.org/10.1002/jcc.21334'),
('Yapı verisi: RCSB PDB 3KB0','https://www.rcsb.org/structure/3KB0')]:
    y=link(label,url,y)
footer(8)
c.save()
