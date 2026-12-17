**YAPISAL BİYOİNFORMATİK / YÖNTEM ÇALIŞMASI**
# PYL2 reseptöründe ABA bağlanma pozunun yeniden yerleştirilmesi
Bitkilerde kuraklık sinyali bağlamında eşlenmiş bir arama bütçesi pilotu  
Burak Şanlı · Harran Üniversitesi · Bilgisayar Mühendisliği  
Akademik çalışma raporu / Aralık 2026  

## Öz
Kuraklık yanıtının moleküler düzeyde yorumlanması, proteomik gözlemler ile belirli proteinlerin yapısal mekanizmalarının ayrı ayrı sınanmasını gerektirir. Bu çalışmanın amacı, <i>Arabidopsis thaliana</i> PYL2 reseptöründe absisik asit (ABA) için kristal yapıda gözlenen bağlanma pozunun, sabit reseptör varsayımı altında ne ölçüde yeniden üretilebildiğini incelemektir. ABA-bağlı 3KB0 yapısı kullanılarak, aynı tohum listesiyle iki farklı AutoDock Vina arama bütçesi karşılaştırıldı. Geometrik uygunluk, kristal poza göre ağır atom RMSD’siyle, hesaplama maliyeti ise çalışma süresiyle ayrı değerlendirildi.

Toplam 8 eşleşmede birinci poz RMSD medyanı A’da 2,199 Å, B’de 2,205 Å bulundu. Birinci pozda 2,00 Å başarı oranları sırasıyla 0/8 (%0,0) ve 0/8 (%0,0) idi. Tohum bazında eşlenmiş B/A çalışma süresi oranının medyanı 4,13× ölçüldü. Her iki bütçede hiçbir aday önceden belirlenen 2,00 Å ölçütünü karşılamadı. Ligandsız 3KAZ kontrolünde ilk pozun holo referansa RMSD medyanı 6,336 Å bulundu (n=3).

Bu çalışma hakemli bir makale değil, yeniden çalıştırılabilir bir öğrenci pilotudur. Nohut türleri üzerinde yeni bir deney veya bağlanma afinitesi ölçümü yapılmamıştır. Sonuçlar test edilen tek kristal yapı ve kullanılan protokolle sınırlıdır.

> Anahtar kelimeler | moleküler docking · absisik asit · PYL2 · redocking · RMSD · tekrarlanabilirlik

## Araştırma soruları
1. Bilinen PYL2 cebinde Vina’nın ilk sıraya koyduğu ABA pozu kristaldeki konuma ne kadar yakındır?
2. Arama bütçesi arttığında yakın aday bulma, bu adayı ilk sıraya koyma ve çalışma süresi birlikte nasıl değişir?
3. Gözlenen sonuçların hangisi geometriyi, hangisi modelin sıralama davranışını gösterir?

> Nohut proteomu biyolojik motivasyondur. Kristal poz testi Arabidopsis PYL2–ABA kompleksine aittir; veri setleri birleştirilmemiştir.

> Deney akışı | 3KB0 ve ABA → iki arama bütçesi → kristal poza RMSD ve süre kontrolü.

---
**01 / BİYOLOJİK BAĞLAM**
# Nohuttan yapısal bir soruya
## 1. Giriş
Çevik ve arkadaşları [1], kuraklığa toleranslı yabani nohut <i>Cicer reticulatum</i> ile görece duyarlı kültür nohudu <i>C. arietinum</i> arasında fizyolojik yanıt ve yaprak proteomunu karşılaştırmıştır. İki türde kök uzunluğu ve yaprak su içeriğinin azaldığı, serbest prolinin arttığı bildirilmiştir. Bu gözlemler, kuraklık yanıtının yalnızca tek bir proteine indirgenemeyeceğini gösteren biyolojik bağlamı sağlar. Çevik’in mikorizal nohut çalışması [10] da kuraklık yanıtını kök ve yaprakta fizyolojik/biyokimyasal düzeyde incelemiştir. Bu çalışmaların hiçbiri belirli bir ABA reseptöründe ligand pozunu ölçmez.

ABA, su stresi yanıtıyla ilişkili bir bitki hormonudur. Melcher ve arkadaşlarının yapısal çalışması [2] ABA algılamasını PYR/PYL ailesi ve PP2C ortak reseptörü bağlamında incelemiştir. PYL2’nin ABA-bağlı yapısı [3], tahminin karşılaştırılabileceği deneysel atom koordinatları sağlar. Bu nedenle çalışma, nohut yayınını yeniden üretmek yerine bir model bitkide sınırlı bir yapısal doğrulama sorusu seçer. Gen ifadesi, protein bolluğu, ligand geometrisi ve bütün-bitki fenotipi farklı ölçüm katmanlarıdır.

## 2. Veri seti, örnek birimi ve sınır
| Kayıt | Ne gösterir? | Projedeki rolü |
| --- | --- | --- |
| Çevik vd., 2019 [1] | Nohutta fizyolojik ve yaprak proteom yanıtı | Biyolojik bağlam; docking girdisi değil |
| PDB 3KB0 [3] | ABA-bağlı Arabidopsis PYL2; X-ışını kristalografisi, 1,95 Å | Zincir A reseptörü ve deneysel A8S poz referansı |
| PDB 3KAZ [4] | Ligandsız Arabidopsis PYL2 yapısı | Keşifsel çapraz yerleştirme; referans yine 3KB0 (Bölüm 6.2) |
| PDB kimyasal bileşeni A8S [5] | ABA’nın kimliği, bağları ve stereokimyası | Kimyasal kimliği koruyarak ligand hazırlama |

Tek istatistiksel karşılaştırma birimi aynı tohumla eşleştirilmiş iki arama çalışmasıdır. Tohumlar ayrı birey, bitki veya kristal değildir. Çok sayıda poz üretilmesi biyolojik örnek sayısını artırmaz. Böylece bir yöntemin tek bir yapıdaki hesaplama davranışı, birden fazla türde genellenebilir sonuç gibi sunulmaz.

> Genetikçi için yapı, sinyal algılamanın bir anlık görüntüsüdür. Mühendis için aynı yapı, koordinat ve atom tiplerinden oluşan bir girdi ile eşlenebilir bir deney referansıdır.

---
**02 / MALZEME VE YÖNTEM**
# Poz üretimi ve doğrulama
## 3. Yapı hazırlama
3KB0 kaydında zincir A ve ilişkili ABA tanımlandı. Kristal ligandın koordinatları poz doğrulaması için ayrı tutuldu. Reseptör ve hareketli ligand ayrı girdiler olarak hazırlandı; kristaldeki ligandın konumu, arama bölgesinin tanımlanmasında kullanıldığı için bu çalışma bilinen cepte redocking’dir, kör bağlanma yeri keşfi değildir. Ligand girdisi, kristaldeki pozu başlangıç çözümü olarak kopyalamak yerine kimyasal kimliğe dayalı bağımsız konformer ile hazırlandı. ABA’nın karboksilat durumu bir modelleme tercihidir; protein hareketi ve alternatif protonlanma senaryoları bu pilotun kapsamına alınmadı.

A8S: A/189, 19 ağır atom; kutu merkezi (25,659; −20,584; −12,907) Å, boyut 20 × 20 × 20 Å. Ligand konformeri: RDKit ETKDGv3 (tohum 2026), MMFF; PDBQT hazırlığı: Meeko 0.7.1. Vina 1.2.7, tek CPU; ızgara adımı 0,375 Å. En çok 9 poz, en iyiye göre 5 kcal/mol enerji aralığı. Duvar saati süresi yalnız docking çağrısını kapsar; ızgara hazırlığı ve dosya çıkışı hariçtir.

## 4. Algoritma ve karşılaştırma protokolü
AutoDock Vina [6,7], ligandın konumu, yönü ve esnek bağ açıları ile tanımlanan sürekli uzayda poz adayları arar. Özgün motor, rastgele değişiklikleri yerel BFGS optimizasyonuyla birleştiren tekrarlı yerel arama ve Metropolis kabulü kullanır. Izgara, sabit reseptörün etkileşimlerini hızlı sorgulamak içindir; BFS/DFS gibi düğüm dolaşımı değildir ve ligandı ızgara noktalarına kilitlemez. Bu ayrım, arama bütçesi değiştirilirken skor modelinin sabit kalmasını sağlar.

A: exhaustiveness = 4; B: exhaustiveness = 16. Her iki koşul için aynı 8 tohum kullanıldı: 11, 22, 33, 44, 55, 66, 77, 88. Koşu sırası tohumlar arasında AB/BA olarak dönüşümlü tutuldu; girdiler ve skor modeli sabit kaldı. Karşılaştırma medyanları, eşleşme içindeki farklardan hesaplandı; iki grup medyanının doğrudan farkını temsil etmez.

## 5. Ölçütler
- <b>Birinci poz RMSD:</b> Vina’nın ilk sıradaki adayının kristal ABA’ya göre ağır atom RMSD’si.
- <b>En yakın aday RMSD:</b> Döndürülen tüm adaylar içinde en küçük kristal-referans RMSD’si; yöntem sonucu seçerken kristali biliyormuş gibi yorumlanmaz.
- <b>Başarı oranı:</b> RMSD ≤ 2,00 Å sağlayan tekrar sayısı / geçerli tekrar sayısı. Hem sayı hem yüzde raporlanır. Eşik bir çalışma ölçütüdür, biyolojik doğruluk garantisi değildir.
- <b>Çalışma süresi:</b> Aynı ortamda ölçülen süre. Süre oranı aynı tohumun B/A değeridir; başka bilgisayarlara genellenmez.

RMSD, ligand atomları tek başına üst üste uydurulmadan protein koordinat çerçevesinde hesaplanır. Kimyasal graf açısından eşdeğer ağır atom permütasyonları dikkate alınır [8]. Vina’nın terminalde birinci adayına göre verdiği RMSD ile kristal-referans ölçümü aynı değildir. Temas analizi 4,0 Å içinde ağır atom çifti bulunan kalıntıları sayar; Jaccard, referans ve tahmin temas kümelerinin kesişim büyüklüğünün birleşime oranıdır.

---
**03 / BULGULAR**
# Arama bütçesi ve poz uyumu
## 6. Eşlenmiş pilot
| Ölçüt | A: düşük (4) | B: yüksek (16) |
| --- | --- | --- |
| Geçerli koşu | 8 | 8 |
| Birinci poz RMSD medyanı | 2,199 Å | 2,205 Å |
| En yakın aday RMSD medyanı | 2,199 Å | 2,205 Å |
| Birinci poz ≤ 2,00 Å | 0/8 (%0,0) | 0/8 (%0,0) |
| En az bir aday ≤ 2,00 Å | 0/8 (%0,0) | 0/8 (%0,0) |
| Süre medyanı | 6,56 s | 26,31 s |

Eşlenmiş B−A farklarının medyanı birinci poz için 0,006 Å, en yakın aday için 0,006 Å. Eşlenmiş süre oranının medyanı 4,13×; yüksek bütçeli çalışmanın süresi bu karşılaştırmada daha uzun. RMSD farkı betimleyicidir; örnek küçük olduğu için bir üstünlük testi olarak okunmamalıdır. Ayrıca 144 aday poz döndürüldü. Kristalde 4,0 Å ağır atom mesafesiyle 13 temaslı kalıntı tanımlandı. İlk pozun temas-kümesi Jaccard medyanı A’da 0,433, B’de 0,444; Vina skorlarının medyanı sırasıyla -8,287 ve -8,294 kcal/mol. Bu geometrik yakınlık, tek başına hidrojen bağı veya afinite kanıtı değildir. Her koşuda kristale en yakın aday, Vina’nın ilk sırasındaydı.

![Şekil 1. Aynı tohumla yürütülen A ve B çalışmaları eşli olarak gösterilmiştir.](sekiller/paired.png)

> Birinci poz ve en yakın poz aynı aday olmak zorunda değildir. Sorular ayrı tutulur: “Arama buldu mu?” ve “Skor sıralaması bunu öne çıkardı mı?”

---
**03.B / KEŞİFSEL SONUÇ**
# Ligandsız reseptörle kontrol
## 6.2. 3KAZ çapraz yerleştirme
3KAZ zincir C, 3KB0 zincir A ile 176 eşleşmiş Cα koordinatı kullanılarak Kabsch dönüşümüyle aynı koordinat sistemine getirildi. Hizalama Cα RMSD’si 1,184 Å’dur; bu, ligand RMSD'si değildir. BU2 ve su kayıtları kullanılmadı. Arama kutusu holo deneyindekiyle aynı merkezde ve boyutta; arama bütçesi 4. 3KAZ’da deneysel ABA pozu bulunmadığından, tüm ligand uzaklıkları aynı 3KB0 holo kristal ABA pozuna göredir.

| Tohum | İlk poz | En yakın aday | En yakın sıra | İlk skor<br/>(kcal/mol) |
| --- | --- | --- | --- | --- |
| 11 | 6,336 Å | 4,836 Å | 3 | -7,296 |
| 22 | 6,364 Å | 3,503 Å | 3 | -7,322 |
| 33 | 6,332 Å | 2,506 Å | 8 | -7,294 |

![Şekil 2. Apo ve aynı tohumlu holo A pozları, aynı holo referansa göre değerlendirilmiştir.](sekiller/apo.png)

İlk poz RMSD medyanı 6,336 Å; en yakın aday RMSD medyanı 3,503 Å. 2 Å ölçütü ilk pozda 0/3 (%0,0), herhangi bir adayda 0/3 (%0,0); bu sayılar yalnız holo poza yakınlığı ifade eder.

> Apo ve holo girdileri farklı yapısal durumlardır. Aradaki fark, reseptör durumunun etkisini araştırmak için başlangıç noktasıdır; tek başına bir mekanizma veya afinitenin kanıtı değildir.

---
**04 / TARTIŞMA**
# Geometri neyi gösteriyor?
![Şekil 3. Kristal referans ve hesaplanan pozların yapı üzerinde görsel karşılaştırması.](sekiller/poses.png)

<b>Şekildeki örnek (tohum 11, A, ilk poz):</b> Kristalde 13, tahminde 13 kalıntı temas olarak sayıldı; 8 ortak. Jaccard = 8/18 = 0,444. Örneğin GLU A 98 eşik dışında, ARG A 120 yeni yakınlık. En büyük ağır atom sapması C14 için 5,083 Å. İzdüşüm iki boyutlu, RMSD hesabı ise sabit protein çerçevesinde üç boyutludur.

## 7. Bilimsel yorum ve sınırlamalar
Kristal yapıya düşük RMSD, aynı koşullardaki poz benzerliğini gösterir. Buna rağmen benzer RMSD’li iki pozun farklı atomik temaslar içermesi mümkündür. Hidrojen bağı gibi belirli bir temas raporlanacaksa uygun atom kimliğiyle mesafe ve geometri ayrıca kontrol edilmelidir. Skor, deneye ölçülmüş bağlanma enerjisi gibi aktarılamaz; yakın poz da ABA sinyalinin bütün-bitki düzeyindeki etkisini tahmin etmez.

Model, tek bir holo reseptör ve kristal merkezli araştırma alanı kullanır. Biyolojik örnekler tekrarlanmamış, aynı yapıda arama tekrarlanmıştır. Sabit reseptör, modelleme tercihleri ve kristal koşulları nedeniyle performans başka ceplere, farklı PYL proteinlerine veya nohut türlerine genellenemez. Ligandsız yapıda yapılan çapraz yerleştirme yalnız holo referansa yakınlığı ölçer; 3KAZ için deneysel ABA bağlanma pozu yerine geçmez.

## 8. Bir sonraki deney için karar
Yakın aday var ama geride sıralanıyorsa adayları değiştirmeden yeniden sıralama denenebilir (GNINA [9]). Her iki koşulda da yakın aday yoksa önce atom eşleşmesi, bağımsız ligand hazırlama, kutu ve arama bütçesi incelenmelidir. Farklı bir motor kullanmak arama ve skorlamayı birlikte değiştirebilir; sonuç farkı tek başına genetik algoritmaya veya herhangi bir bileşene yüklenemez.

---
**05 / TEKRARLANABİLİRLİK VE KAYNAKLAR**
# Bulgudan girdiye geri dönmek
## 9. Tekrarlanabilirlik dosyaları
Grafik → özet tablo → ham poz ve günlük → yapı/ligand dosyası → koşu ayarı zincirini korumak gerekir. İki grubun aynı tohumlarını aynı satırda göstermek hata teşhisini kolaylaştırır. Bir koşu başarısız olursa bu satır “yakın poz yok” diye yorumlanmaz. Başarısızlık ayrıca raporlanır; çift analizine alınma kuralı açık olmalıdır. Repo girdi, parametre, analiz ve sunum katmanlarını ayırır. Yeni bir örnekte araştırma sorusu ve ölçütler, sonucu görmeden önce tanımlanmalıdır.

> Çalışma deposu | https://github.com/sanlibrk/Molek-ler-Docking

<b>İki doğrulama sorusu:</b> “Bütün atomlar 5 Å aynı yönde kayarsa ne olur?” Sabit protein çerçevesinde RMSD 5 Å kalır. Hesaplama kodu bu yapay 5 Å ötelemeyi ve referansın kendisiyle karşılaştırmasını kontrol eder. “Vina’nın ilk adayında terminal RMSD’si neden 0?” O sütun kristale değil, Vina’nın kendisine ait ilk adaya göre hesaplandığı için. Grafiği değiştirmek bu iki kontrolü veya docking çalışmasını yeniden yürütmeyi gerektirmez.

## 10. Kaynakça
[1] Çevik, S. vd. (2019). Comparative physiological and leaf proteome analysis between drought-tolerant chickpea <i>Cicer reticulatum</i> and drought-sensitive chickpea <i>C. arietinum</i>. <i>Journal of Biosciences</i>, 44(1). PMID: 30837371. https://pubmed.ncbi.nlm.nih.gov/30837371/

[2] Melcher, K. vd. (2009). A gate-latch-lock mechanism for hormone signalling by abscisic acid receptors. <i>Nature</i>, 462, 602-608. https://doi.org/10.1038/nature08613

[3] RCSB PDB. 3KB0: Crystal structure of abscisic acid-bound PYL2. https://doi.org/10.2210/pdb3KB0/pdb

[4] RCSB PDB. 3KAZ: Crystal structure of abscisic acid receptor PYL2. https://doi.org/10.2210/pdb3KAZ/pdb

[5] RCSB PDB Chemical Component Dictionary. A8S (abscisic acid). https://www.rcsb.org/ligand/A8S

[6] Trott, O. ve Olson, A. J. (2010). AutoDock Vina: improving the speed and accuracy of docking with a new scoring function, efficient optimization, and multithreading. <i>J. Comput. Chem.</i>, 31, 455-461. https://doi.org/10.1002/jcc.21334

[7] Eberhardt, J. vd. (2021). AutoDock Vina 1.2.0: New Docking Methods, Expanded Force Field, and Python Bindings. <i>J. Chem. Inf. Model.</i>, 61, 3891-3898. https://doi.org/10.1021/acs.jcim.1c00203

[8] Meli, R. ve Biggin, P. C. (2020). spyrmsd: symmetry-corrected RMSD calculations in Python. <i>J. Cheminformatics</i>, 12, 49. https://doi.org/10.1186/s13321-020-00455-2

[9] McNutt, A. T. vd. (2021). GNINA 1.0: molecular docking with deep learning. <i>J. Cheminformatics</i>, 13, 43. https://doi.org/10.1186/s13321-021-00522-2

[10] Çevik, S. (2021). Effects of Severe Drought Stress on Some Physiological and Biochemical Parameters of AMF Inoculated <i>C. arietinum</i>. <i>Yüzüncü Yıl Üniversitesi Tarım Bilimleri Dergisi</i>, 31(3). https://dergipark.org.tr/en/pub/yyutbd/article/870384
