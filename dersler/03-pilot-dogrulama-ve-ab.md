# Ders 3 | Kristal yapıdan pilot çalışmaya ve eşleştirilmiş A/B analizine

**Amaç:** Bir docking deneyinin girdilerini hazırlamak, motor çıktısını doğru okumak, bağımsız doğrulama yapmak ve arama bütçesinin etkisini diğer değişkenlerden ayırmak. Aşağıdaki örnek sayılar ve dosya adları öğretim amaçlıdır; bu sayfada gerçek docking sonucu açıklanmıyor.

## 1. Bir kristal yapı, üç ayrı görev

[RCSB PDB 3KB0](https://www.rcsb.org/structure/3KB0), *Arabidopsis thaliana* PYL2’nin ABA bağlı, 1,95 Å çözünürlüklü kristal yapısıdır. Çözünürlük, tahminin RMSD’si değildir. Yapı dosyası, atom kimlikleri ile üç boyutlu koordinatlar için deneysel bir referans sağlar.

| Nesne | Genetikçi gözüyle | Bilgisayar mühendisi gözüyle |
| --- | --- | --- |
| Reseptör | ABA ile temas eden PYL2 proteini. Su, eksik atomlar ve kimyasal durum hakkında bilinçli karar gerekir. | Motorun girdisi. Doğru zincir ve cep korunur; ABA reseptör girdisinden ayrılır. Girdi adı, sürümü ve hazırlık kararı kaydedilir. |
| Ligand | Hareket ettirilecek ABA. Stereoizomer, bağ düzeni ve protonlanma aynı ad altında farklı kimyasal temsiller doğurabilir. | Arama modelinin hareketli nesnesi. Atom türleri ve esnek bağlar temsil edilir; kristal pozun aynısını başlangıç olarak sabitlemek testin amacını bozar. |
| Referans | Kristalde deneysel olarak gözlenen ABA pozu. Biyolojik bağlamı yorumlamak için temasları da görürüz. | Sabit tutulup doğrulama aşamasında okunan dosya. Vina’ya hedef koordinatlar verilmez; kutu zaten bilinen cebe göre tanımlandığından bu kör arama değildir. |

Hazırlıktan önce protein zincirini, ABA örneğini, alternatif konumları ve cepteki eksik atomları kontrol et. Suları veya başka bileşenleri hiçbir gerekçe göstermeden kaldırma ya da koruma. Hangi protonlanma/atom türü kararının uygulandığı, hangi sürümle ve kimin hazırladığı, mümkünse kaynak dosya özetiyle kayda geçsin. **Düzgün çalışan program, yanlış yapı hazırlanmış olma ihtimalini ortadan kaldırmaz.**

[3KAZ](https://www.rcsb.org/structure/3KAZ) ligandsız aynı reseptörün ayrı yapısıdır. Bu yapıya geçildiğinde protein çerçevesi ve cep farkı incelenir; bu keşifsel kontrol, 3KB0 arama bütçesi A/B deneyine karıştırılmaz. Nohut yaprak proteomu bu çalışmanın biyolojik motivasyonudur; bu deney nohut proteomu ölçümü veya tarla dayanıklılığı testi değildir.

## 2. Terminalde ilk iş: tek pilot

Aşağıdaki çağrı, ilgili hazırlanmış dosyalar ve ayarlar mevcut olduğunda kullanılır:

```bash
vina --config pilot.txt
```

`pilot.txt` protein/ligand dosyalarını, kutunun merkezi ve boyutlarını, tohum ve arama bütçesini, çıktı konumunu tarif eder. Kutuyu nereye koyduğunu 3B görünümde denetle; yanlış kutudan çıkan iyi skor, ABA’nın orada bağlandığının kanıtı değildir. Kutunun yeri ile ızgara hızlandırması arasındaki ayrım için [Ders 2](02-algoritma-mimari-alternatifler.md) bölümüne bak.

**Pilotun kabulü işlevseldir:** program girdileri okudu mu, beklenen dosyayı oluşturdu mu, poz okunabiliyor mu, ağır atom sayısı ve kimliği doğrulanabiliyor mu? Hata kodu, standart çıktı/hata metni ve süre ayrı kaydedilir. Bu kontroller geçse bile “doğru bağlandı” demeyiz.

## 3. Çıktıyı okurken birbirine karışan üç soru

| Ölçüm | Hangi soruya cevap verir? | Ne söylemez? |
| --- | --- | --- |
| Vina `mode` ve `affinity` | Model adayları hangi sıraya koydu ve hangi skoru verdi? | Deneysel afinitenin ya da kristal poza yakınlığın ölçümü değildir. |
| Vina `dist from best mode`, `rmsd l.b.` ve `rmsd u.b.` | Aday poz, Vina’nın birinci adayından ne kadar farklı? | Kristal poza göre hata değildir; en iyi skor alan adayın bu sütunlarda sıfır olması doğaldır. |
| Bağımsız ağır atom RMSD + temas karşılaştırması | Tahmin kristale ne kadar yakın, cepteki hangi temasları koruyor? | Tek başına biyolojik aktivite, bağlanma kinetiği veya kuraklık direnci çıkarılamaz. |

RMSD, eşlenen atomların uzaklıklarının karelerinin ortalamasının kareköküdür. İki atom sırasıyla 0 ve 2 Å sapıyorsa RMSD yaklaşık 1,41 Å. Önce gerekliyse **proteinleri** ortak çerçeveye hizala ve aynı dönüşümü liganda uygula; ligandı tek başına hizalayıp yer hatasını yok etme. Ligand komple 5 Å ötelenmişse, aynı protein çerçevesindeki RMSD 5 Å’dır; ligandı kendisine uydurmak yapay biçimde sıfıra indirebilir. Eşdeğer atomları sadece indeks benzerliğine göre değil, kimyasal grafın izin verdiği eşleşmelerle ele al.

Son olarak kristal ve aday çevresindeki temasları karşılaştır. Aynı RMSD iki pozun aynı temasları kurduğu anlamına gelmez; hangi kalıntıyla hangi yakınlık ve hangi kuralla temas dediğini belirt. Yakın atom çiftini otomatik olarak hidrojen bağı sayma.

## 4. Eşleştirilmiş A/B: tek değişken, ayrı sonuçlar

**Soru:** Arama bütçesi artınca ABA’nın kristale daha yakın bir pozu bulunuyor mu ve bu süreye değer mi?

- A: düşük `exhaustiveness`, B: daha yüksek `exhaustiveness`. Reseptör, ligand hazırlığı, cep kutusu, skor fonksiyonu, sürüm, çıktı poz sayısı sınırı ve CPU ayarları aynı.
- Diyelim üç tohum var: her birinin A ve B kaydı var, toplam altı çalışma. Aynı tohum karşılaştırmayı eşler; algoritmanın iki ayarda özdeş rastgele adımlar izlediğini garanti etmez. Tohumlar biyolojik tekrar değildir. Süreyi yorumlamak için aynı donanım ve benzer koşullarda çalış; gerekirse çalışma sırasını dengele.
- Her çalışma için ilk pozun RMSD’si, raporlanan adaylar içindeki en düşük RMSD ve çalışma süresi yazılır. Gerekirse eşik ve aday sayısı önceden sabitlenir. Çöken çalışmayı sessizce silme; planlanan ve geçerli çift sayısını açıkla.
- Adayların en yakını iyileşip birinci poz iyileşmiyorsa, **arama** yakın bir adaya ulaşmış olabilir ama **sıralama** onu öne almamıştır. İkisi de iyileşmiyorsa, test edilen bütçe aralığında ek sürenin yararı gösterilmemiştir; bu tek başına nedenin hangi bileşen olduğunu kesinleştirmez.
- Örnek: A 3,2 Å, B 1,4 Å → B−A = −1,8 Å. Süre 5 sn ve 15 sn ise süre oranı 3’tür. Bunlar **temsili** sayılardır, deney çıktısı değil. Ham değer, mutlak fark ve varsa anlamlı yüzdeyi paydasıyla ayrı ver.

R’de her tohumun A ve B noktalarını bir çizgiyle bağla; çizgiler hem yönü hem değişkenliği gösterir. Tüm çiftleri çiz, medyan eşlenmiş farkı ver; küçük bir pilotu evrensel üstünlük gibi sunma. Üç tohumdan yalnız biri iyileşirse, ortalama tek başına yeterli özet değildir.

## 5. Yazılım mimarisi ve izlenebilirlik

```text
Deney ayarları
  └─ çalıştırıcı: her tohum × her kol → ham pozlar, log, süre ve durum
     └─ doğrulayıcı: poz okunuyor mu? → referans RMSD ve temas tablosu
        └─ R analizi: eşlenmiş özet, başarı oranı ve grafik
```

| Bileşen | Girdi | Çıktı | Başlıca denetim |
| --- | --- | --- | --- |
| Ayar tarifi | Protein, ligand, kutu, tohumlar, A/B arama bütçesi | Tekrarlanabilir deney tanımı | Aynı girdi ve aynı kutu mu? |
| Çalıştırıcı | Ayarlar ve Vina | Çalışma başına poz, süre, durum, komut ve sürüm | Hata görünür mü? Dosyalar birbirinin üzerine yazılıyor mu? |
| Doğrulayıcı | Pozlar ve kristal referans | Poz başına RMSD ve temas | Atom eşleme ve protein çerçevesi doğru mu? |
| R analizi | Doğrulanmış sonuç tablosu; tohum, kol, sıra, RMSD, süre, durum | Eşlenmiş özet ve grafik | Aynı tohum A/B ile doğru eşlendi mi? Eksikler açıklanmış mı? |

Hazırlanmış analiz betiği varsa `Rscript analiz.R` gibi ayrı çalıştırılır. **Grafiğin rengini değiştirmek docking’i tekrar çalıştırmayı gerektirmez.** Hocanın gördüğü her sayıya grafikten tabloya, tablodan ham poz ve çalışma ayarına geri gidebilmelisin.

### Hocanın sorabileceği üç soru

1. **Araştırma kutusunu neden biliyoruz?** Cebi keşfetme değil, bilinen cebe doğru yerleştirme yeteneğini sınadığımız için.
2. **Skor düştü ama RMSD yükseldi. Hangisi iyi?** Modelin tercihi iyileşmiş olabilir; kristal pozu yeniden elde etmek hedefse geometri kötüleşmiştir.
3. **Bütçeyi artırınca yakın poz çıkıyor ama ilk sıraya gelmiyor. Ne yaparsın?** Önce aynı adayları başka skorlama ile yeniden sıralamayı sınarım. Böylece aday üretme ve aday sıralama değişkenlerini birbirine karıştırmam.

### Kaynaklar

- [RCSB PDB: ABA bağlı PYL2, 3KB0](https://www.rcsb.org/structure/3KB0) ve [ligandsız PYL2, 3KAZ](https://www.rcsb.org/structure/3KAZ)
- [AutoDock Vina resmi temel docking örneği](https://autodock-vina.readthedocs.io/en/latest/docking_basic.html)
- [Trott ve Olson: AutoDock Vina özgün yöntem makalesi](https://pmc.ncbi.nlm.nih.gov/articles/PMC3041641/)
- [Çevik ve ark.: Nohutta kuraklık, fizyoloji ve yaprak proteomu](https://pubmed.ncbi.nlm.nih.gov/30837371/)
