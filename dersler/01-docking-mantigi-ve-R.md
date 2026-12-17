# Ders 1 | Docking neyi çözüyor, R nerede devreye giriyor?

**Bu dersin sonunda:** bir docking çalışmasının girdilerini, arama ile skorlamanın farkını ve referans poz denetimini kendi cümlelerinle açıklayabileceksin.

![Docking iş akışı: veri, arama, skor ve kristal referansla doğrulama](gorseller/docking-akisi.svg)

## 1. Biyolojik soru ve sayısal model

ABA, bitkinin kuraklık yanıtında rol oynayan bir hormondur. PYL2, bu hormonu bağlayan reseptörlerden biridir. [3KB0 kristal yapısı](https://www.rcsb.org/structure/3KB0), ABA’nın PYL2 içindeki deneysel konumunu içerir. İlk deneyde bu ABA pozunu arama programına cevap olarak vermiyoruz; ligandı çıkarıp yeniden yerleştiriyoruz. Bağlanma cebinin yerini bu yapıdan biliyoruz, o yüzden bu **kör docking değil**, bilinen cebe **yeniden yerleştirme (redocking)** deneyi.

Protein–ligand yapısı, atomların kimliğini ve üç boyutlu koordinatlarını verir. Bir **poz**, ligandın üç boyutlu konumu, yönü ve bükülebilen bağlarının aldığı biçimdir. Aynı molekül birden fazla pozda denenebilir.

## 2. Algoritma: arama ayrı, puanlama ayrı

- **Arama uzayı:** Bir kutu tanımlarız; ligand bunun içinde hareket eder. Esas değişkenler öteleme, dönme ve izin verilen bağ burulmalarıdır. Başlangıç deneyinde protein sabittir. Bu bir modelleme kararıdır, proteinlerin gerçekte hareket etmediği anlamına gelmez.
- **Örnekleme ve yerel iyileştirme:** [Vina’nın yönteminde](https://vina.scripps.edu/) farklı başlangıçlar, rastlantısal değişiklikler ve yerel optimizasyon birlikte kullanılır. Amaç her olası pozu tek tek denemeden iyi adaylar bulmaktır. Arama bütçesi ve rastgelelik tohumu, hangi adayların bulunduğunu etkileyebilir.
- **Skorlama:** Puanlama fonksiyonu bulunan adayları karşılaştırır. Örneğin atomların birbirine gereğinden fazla yaklaşması ve elverişli temaslar skoru etkiler. Daha elverişli skorun doğru kristal pozu garanti etmemesi, aramanın veya puanlamanın sınırını gösterebilir. Tek başına skor, deneysel bağlanma afinitesi değildir.
- **Dış değerlendirme:** Referans yapıyla pozları aynı protein koordinat çerçevesine getirir, ligandın eşdeğer atomlarını da gözeterek ağır atom RMSD’sini hesaplarız. Ligandı kendi başına hizalayıp farkı yok etmeyiz. Vina çıktısındaki pozlar arası RMSD, kristal yapıya karşı hesapladığımız RMSD ile aynı değildir.

## 3. Mühendislik: sorumlulukları ayır

`Kaynak yapı ve ligand → girdi hazırlama → Vina ile arama ve skorlama → bağımsız poz karşılaştırma → R ile tablo/grafik → bilimsel yorum`

Vina, docking motoru; R, onun yerine docking yapan bir dil değil. R’de CSV okur, satırları gruplar, özet istatistik hesaplar ve grafik çizeriz. Sürüm, giriş dosyaları, kutunun merkezi/boyutu, tohum ve arama ayarı kayda geçmezse aynı sonucun nasıl elde edildiği denetlenemez. Ham motor çıktısını dönüştürülmüş tablodan ayrı saklamak, hatanın motor çalıştırmada mı analizde mi olduğunu bulmayı kolaylaştırır.

## İki gözle aynı problem

| Adım | Genetikçi gözüyle | Bilgisayar mühendisi gözüyle | Bağlantı |
| --- | --- | --- | --- |
| Gen → protein → yapı | PYL2 geni reseptörü kodlar; bağlanma cebini anlamak için proteinin üç boyutlu yapısına bakarız. | Bir gen dizisi karakter dizisidir; yapı dosyası atom kimliği ve 3B koordinatlar içerir. | DNA dizisi doğrudan Vina girdisi değildir. Aynı biyolojik varlığın temsili, sorduğumuz soruya göre değişir. |
| Bağlanma cebi → arama kutusu | ABA’nın oturabileceği cep, çevresindeki amino asitlerle anlam kazanır. | Arama kutusu algoritmanın değerlendirebileceği konumları sınırlar. | Kutu yanlış yerdeyse iyi skor bile doğru cebin bulunduğunu göstermez. Bilinen cebi vermek, yöntemi sınar; cebi keşfetmiş olmak değildir. |
| Kristal poz → doğrulama | Kristal yapı, belirli deney koşullarında gözlenen bağlanma biçiminin referansıdır. | Kristal poz, tahminle karşılaştırılan referanstır; sıralama ve geometri ayrı ölçülür. | İkinci poz kristale yakınsa arama yakın bir aday üretmiştir; birinci pozun uzak olması, sıralamanın bu adayı öne almadığını gösterir. |
| Hücresel yorum → model sınırı | Yakın bir poz, tek başına gen ifadesini ya da bitkinin kuraklığa dayanıklılığını açıklamaz. | Geometrik hata metriği, ölçmediğimiz biyolojik bir hedefin metriğine dönüşmez. | Yapısal tahmin ile proteomik gözlem birbirini tamamlayabilir; biri diğerinin yerine geçmez. |

## 4. İlk R alıştırması

Aşağıdaki **sentetik** tablo deney sonucu değildir. Her satır bir aday poz; her tohum bağımsız bir arama tekrarı. Skor sütunu Vina benzeri bir sıralama örneği, RMSD sütunu ise kristal benzetimine olan uzaklık, ångström birimindedir.

```r
poz <- data.frame(
  tohum = rep(c(11L, 22L, 33L), each = 2),
  sira = rep(1:2, times = 3),
  skor = c(-8.3, -8.0, -8.2, -7.9, -8.1, -7.8),
  rmsd = c(3.4, 0.9, 1.1, 2.4, 2.8, 1.5)
)

ilk_pozlar <- subset(poz, sira == 1L)
en_yakin <- aggregate(rmsd ~ tohum, data = poz, FUN = min)
data.frame(tohum = ilk_pozlar$tohum,
           ilk_poz_rmsd = ilk_pozlar$rmsd,
           en_iyi_geometri = en_yakin$rmsd)
mean(ilk_pozlar$rmsd <= 2) * 100
mean(en_yakin$rmsd <= 2) * 100
plot(poz$skor, poz$rmsd, xlab = "Örnek docking skoru",
     ylab = "Referansa göre RMSD (Å)", pch = poz$sira)
abline(h = 2, lty = 2)
```

1. Yüzdeleri çalıştırmadan önce tahmin et. Neden farklı çıkıyorlar?
2. 11 tohumu için motorun seçtiği ilk poz mu, ikinci poz mu kristale daha yakın?
3. Sadece en düşük skoru görseydin bu farkı anlayabilir miydin?

**Kontrol:** Tanımladığımız örnek eşikle en üst sıra 1/3 (%33,3); herhangi bir aday 3/3 (%100). Aday üretme ve adayı birinci sıraya koyma ayrı başarılardır. Buradaki 2 Å alıştırmanın örnek eşiği; deneyde eşik önceden yazılır ve sürekli RMSD değerleri ayrıca raporlanır.

## Kodu satır satır nasıl okuruz?

**Vina’ya ne veriyoruz?** Protein ve ABA girdileri, arama kutusu ve arama ayarları. Örnekte 11, 22 ve 33 birer *rastgelelik tohumu*: aramanın rastlantısal adımlarını farklı başlangıç dizileriyle yürütürler. Biyolojik örnek ya da molekül sayısı değildir. Tohum dışında ayarları aynı tutarsak, bu küçük deneyde arama sonuçlarının rastgeleliğe duyarlılığını karşılaştırabiliriz. Her çalışmanın ayarını ve ham çıktısını ayrı saklarız.

**R tablosunda bir satır ne demek?** Bir tohumla yapılan çalışmada üretilen tek aday poz. `sira` Vina’nın sıralaması, `skor` puanlama fonksiyonunun çıktısı, `rmsd` ise kristal poza göre ayrı hesapladığımız uzaklık. Skorla RMSD aynı şeyi ölçmez.

1. `subset(poz, sira == 1L)`: `poz` tablo; `==` “eşit mi?” demek. Her çalışmanın yalnızca birinci sıradaki pozunu bırakır.
2. `ilk_pozlar$rmsd <= 2`: `# Ders 1 | Docking neyi çözüyor, R nerede devreye giriyor?

**Bu dersin sonunda:** bir docking çalışmasının girdilerini, arama ile skorlamanın farkını ve referans poz denetimini kendi cümlelerinle açıklayabileceksin.

![Docking iş akışı: veri, arama, skor ve kristal referansla doğrulama](gorseller/docking-akisi.svg)

## 1. Biyolojik soru ve sayısal model

ABA, bitkinin kuraklık yanıtında rol oynayan bir hormondur. PYL2, bu hormonu bağlayan reseptörlerden biridir. [3KB0 kristal yapısı](https://www.rcsb.org/structure/3KB0), ABA’nın PYL2 içindeki deneysel konumunu içerir. İlk deneyde bu ABA pozunu arama programına cevap olarak vermiyoruz; ligandı çıkarıp yeniden yerleştiriyoruz. Bağlanma cebinin yerini bu yapıdan biliyoruz, o yüzden bu **kör docking değil**, bilinen cebe **yeniden yerleştirme (redocking)** deneyi.

Protein–ligand yapısı, atomların kimliğini ve üç boyutlu koordinatlarını verir. Bir **poz**, ligandın üç boyutlu konumu, yönü ve bükülebilen bağlarının aldığı biçimdir. Aynı molekül birden fazla pozda denenebilir.

## 2. Algoritma: arama ayrı, puanlama ayrı

- **Arama uzayı:** Bir kutu tanımlarız; ligand bunun içinde hareket eder. Esas değişkenler öteleme, dönme ve izin verilen bağ burulmalarıdır. Başlangıç deneyinde protein sabittir. Bu bir modelleme kararıdır, proteinlerin gerçekte hareket etmediği anlamına gelmez.
- **Örnekleme ve yerel iyileştirme:** [Vina’nın yönteminde](https://vina.scripps.edu/) farklı başlangıçlar, rastlantısal değişiklikler ve yerel optimizasyon birlikte kullanılır. Amaç her olası pozu tek tek denemeden iyi adaylar bulmaktır. Arama bütçesi ve rastgelelik tohumu, hangi adayların bulunduğunu etkileyebilir.
- **Skorlama:** Puanlama fonksiyonu bulunan adayları karşılaştırır. Örneğin atomların birbirine gereğinden fazla yaklaşması ve elverişli temaslar skoru etkiler. Daha elverişli skorun doğru kristal pozu garanti etmemesi, aramanın veya puanlamanın sınırını gösterebilir. Tek başına skor, deneysel bağlanma afinitesi değildir.
- **Dış değerlendirme:** Referans yapıyla pozları aynı protein koordinat çerçevesine getirir, ligandın eşdeğer atomlarını da gözeterek ağır atom RMSD’sini hesaplarız. Ligandı kendi başına hizalayıp farkı yok etmeyiz. Vina çıktısındaki pozlar arası RMSD, kristal yapıya karşı hesapladığımız RMSD ile aynı değildir.

## 3. Mühendislik: sorumlulukları ayır

`Kaynak yapı ve ligand → girdi hazırlama → Vina ile arama ve skorlama → bağımsız poz karşılaştırma → R ile tablo/grafik → bilimsel yorum`

Vina, docking motoru; R, onun yerine docking yapan bir dil değil. R’de CSV okur, satırları gruplar, özet istatistik hesaplar ve grafik çizeriz. Sürüm, giriş dosyaları, kutunun merkezi/boyutu, tohum ve arama ayarı kayda geçmezse aynı sonucun nasıl elde edildiği denetlenemez. Ham motor çıktısını dönüştürülmüş tablodan ayrı saklamak, hatanın motor çalıştırmada mı analizde mi olduğunu bulmayı kolaylaştırır.

## İki gözle aynı problem

| Adım | Genetikçi gözüyle | Bilgisayar mühendisi gözüyle | Bağlantı |
| --- | --- | --- | --- |
| Gen → protein → yapı | PYL2 geni reseptörü kodlar; bağlanma cebini anlamak için proteinin üç boyutlu yapısına bakarız. | Bir gen dizisi karakter dizisidir; yapı dosyası atom kimliği ve 3B koordinatlar içerir. | DNA dizisi doğrudan Vina girdisi değildir. Aynı biyolojik varlığın temsili, sorduğumuz soruya göre değişir. |
| Bağlanma cebi → arama kutusu | ABA’nın oturabileceği cep, çevresindeki amino asitlerle anlam kazanır. | Arama kutusu algoritmanın değerlendirebileceği konumları sınırlar. | Kutu yanlış yerdeyse iyi skor bile doğru cebin bulunduğunu göstermez. Bilinen cebi vermek, yöntemi sınar; cebi keşfetmiş olmak değildir. |
| Kristal poz → doğrulama | Kristal yapı, belirli deney koşullarında gözlenen bağlanma biçiminin referansıdır. | Kristal poz, tahminle karşılaştırılan referanstır; sıralama ve geometri ayrı ölçülür. | İkinci poz kristale yakınsa arama yakın bir aday üretmiştir; birinci pozun uzak olması, sıralamanın bu adayı öne almadığını gösterir. |
| Hücresel yorum → model sınırı | Yakın bir poz, tek başına gen ifadesini ya da bitkinin kuraklığa dayanıklılığını açıklamaz. | Geometrik hata metriği, ölçmediğimiz biyolojik bir hedefin metriğine dönüşmez. | Yapısal tahmin ile proteomik gözlem birbirini tamamlayabilir; biri diğerinin yerine geçmez. |

## 4. İlk R alıştırması

Aşağıdaki **sentetik** tablo deney sonucu değildir. Her satır bir aday poz; her tohum bağımsız bir arama tekrarı. Skor sütunu Vina benzeri bir sıralama örneği, RMSD sütunu ise kristal benzetimine olan uzaklık, ångström birimindedir.

```r
poz <- data.frame(
  tohum = rep(c(11L, 22L, 33L), each = 2),
  sira = rep(1:2, times = 3),
  skor = c(-8.3, -8.0, -8.2, -7.9, -8.1, -7.8),
  rmsd = c(3.4, 0.9, 1.1, 2.4, 2.8, 1.5)
)

ilk_pozlar <- subset(poz, sira == 1L)
en_yakin <- aggregate(rmsd ~ tohum, data = poz, FUN = min)
data.frame(tohum = ilk_pozlar$tohum,
           ilk_poz_rmsd = ilk_pozlar$rmsd,
           en_iyi_geometri = en_yakin$rmsd)
mean(ilk_pozlar$rmsd <= 2) * 100
mean(en_yakin$rmsd <= 2) * 100
plot(poz$skor, poz$rmsd, xlab = "Örnek docking skoru",
     ylab = "Referansa göre RMSD (Å)", pch = poz$sira)
abline(h = 2, lty = 2)
```

1. Yüzdeleri çalıştırmadan önce tahmin et. Neden farklı çıkıyorlar?
2. 11 tohumu için motorun seçtiği ilk poz mu, ikinci poz mu kristale daha yakın?
3. Sadece en düşük skoru görseydin bu farkı anlayabilir miydin?

**Kontrol:** Tanımladığımız örnek eşikle en üst sıra 1/3 (%33,3); herhangi bir aday 3/3 (%100). Aday üretme ve adayı birinci sıraya koyma ayrı başarılardır. Buradaki 2 Å alıştırmanın örnek eşiği; deneyde eşik önceden yazılır ve sürekli RMSD değerleri ayrıca raporlanır.

 ile RMSD sütununu seçeriz. R, her poz için “2 Å veya daha yakın mı?” diye sorar ve `TRUE` ya da `FALSE` üretir.
3. `mean(ilk_pozlar$rmsd <= 2) * 100`: Ortalamada `TRUE` 1, `FALSE` 0 sayılır. Örneğin `FALSE, TRUE, FALSE` → `(0 + 1 + 0) / 3` → **%33,3**. Payda üç **çalışmadır**, altı poz değil.
4. `aggregate(rmsd ~ tohum, data = poz, FUN = min)`: Pozları tohuma göre gruplar; her çalışmadaki en düşük RMSD’yi bulur. Örnekte (0,9; 1,1; 1,5) Å → **3/3 (%100)** çalışmada en az bir yakın poz. Bu hesap, Vina’nın hangisini birinci seçtiğine bakmaz.

**Hoca sorarsa:** “Birinci poz uzak, ikinci yakınsa sorun ne?” → Bu örnekte arama yakın bir aday buldu fakat skorlama onu birinciye koymadı. “Hiçbir aday yakın değilse?” → Yakın bir poz elde etmedik; yalnız bu tablodan nedenin arama bütçesi mi, giriş hazırlığı mı, model mi olduğunu ayıramayız. “Yüzde 100 çıktıysa yöntem kesin doğru mu?” → Hayır. Bu alıştırmadaki yüzdeler sentetik, gerçek çalışmada ise böyle bir oran yalnızca test edilen yapı, koşullar, tekrarlar ve tanımlanan eşik için geçerli olur.

**Bir sonraki ders:** Gerçek yapıda zincir, ligand ve bağlanma cebini tanımak; hazırlık kararlarını kaydetmek.

Kaynaklar: [AutoDock Vina: özgün yöntem ve yayın](https://vina.scripps.edu/), [Vina resmi dokümantasyonu](https://autodock-vina.readthedocs.io/), [RCSB PDB 3KB0](https://www.rcsb.org/structure/3KB0).
