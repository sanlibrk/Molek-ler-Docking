# Moleküler Docking | Bitkide kuraklık sinyali

**Araştırma sorusu:** *Arabidopsis thaliana* ABA reseptörü PYL2’nin deneyde gözlenen absisik asit (ABA) bağlanma pozu, moleküler docking ile ne ölçüde yeniden elde edilebilir?

## Çalışmanın dayanağı

Sertan Çevik ve arkadaşlarının [iki nohut türünde kuraklık yanıtı ve yaprak proteomu çalışması](https://pubmed.ncbi.nlm.nih.gov/30837371/) biyolojik bağlamı sağlıyor. Bu proje nohut makalesinin tekrarı değil: yapısal yöntem, deneysel referansı olan model bitki *Arabidopsis* üzerinde sınanacak. Sonuç, nohut proteomunda ABA reseptörü etkinliğinin veya kuraklık direncinin kanıtı sayılmayacak.

## Veri ve değerlendirme

- [RCSB PDB 3KB0](https://www.rcsb.org/structure/3KB0): ABA bağlı PYL2; ana yeniden yerleştirme deneyi ve kristal poz referansı.
- [RCSB PDB 3KAZ](https://www.rcsb.org/structure/3KAZ): ligandsız PYL2; aynı protokolün referans yapıdan bağımsızlığını sorgulamak için ayrı, keşifsel karşılaştırma. İki yapıdaki cep geometrisi ve zincir seçimi çalışmada ayrı belgelenecek.
- [AutoDock Vina](https://autodock-vina.readthedocs.io/): poz üretimi. R: sonuç tablosu, tekrarlara göre dağılımlar ve şekiller.
- Birincil ölçüt: en üst sıradaki pozun kristal poza göre, ağır atomlar ve eşdeğer atomlar gözetilerek hesaplanan RMSD’si. En iyi geometrik poz ayrıca raporlanacak; algoritmanın kendi skoruyla karıştırılmayacak. Sabit protokolle farklı tohumlar kullanılacak ve tüm tekrarlar gösterilecek. Bağlı referans pozdan belirlenen cep ile yapılan deney, kör bağlanma yeri keşfi değildir. Docking skoru deneysel bağlanma afinitesinin yerini tutmaz.

## Çalışmanın bilimsel akışı

1. **Araştırma sorusu ve literatür.** [Sertan Çevik’in çalışmaları ve PYL2–ABA kaynakları](docs/literatur-incelemesi.md).
2. **Girdiler ve protokol.** Referans yapı, protein zinciri, ligand kimyası, arama kutusu ve kayıt altına alınan ayarlar.
3. **Çalıştırma ve doğrulama.** Poz üretimi, ağır atom RMSD’si, temas denetimi ve eşleştirilmiş arama bütçesi karşılaştırması.
4. **Analiz ve yayın.** Ham ölçüm, R ile tablolar ve grafikler, akademik rapor ile ders sunumu.

**Durum:** Araştırma tasarımı hazır. Henüz deney sonucu veya performans iddiası yok.

## Uygulamalı eğitim

**Ders düzeni:** Her derste aynı adımı iki açıdan okuyacağız: *Genetikçi gözüyle* biyolojik soru ve kanıt; *bilgisayar mühendisi gözüyle* veri temsili, algoritma, doğrulama ve hata kaynakları. Bir kısa **Bağlantı** notu, teknik kararın biyolojik yorumu nasıl etkilediğini gösterecek.

- [Ders 1 · Docking mantığı, algoritma, yazılım akışı ve R alıştırması](dersler/01-docking-mantigi-ve-R.md)
- [Ders 2 · Vina algoritması, mimari ve alternatifler](dersler/02-algoritma-mimari-alternatifler.md)
- [Ders 3 · Kristal referans, terminal pilotu, RMSD ve eşleştirilmiş A/B](dersler/03-pilot-dogrulama-ve-ab.md)
