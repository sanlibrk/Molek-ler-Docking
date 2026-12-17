# Deneyi çalıştırma ve doğrulama

İlk okuma: [biyoloji ve R](../dersler/01-docking-mantigi-ve-R.md), [arama algoritması](../dersler/02-algoritma-mimari-alternatifler.md), [pilot ve A/B](../dersler/03-pilot-dogrulama-ve-ab.md).

## Kurulum

Yayımdaki deney Linux x86_64 ve Python 3.12 ile çalıştırıldı. Windows’ta aynı komutları WSL/Ubuntu terminalinde kullanın. Yerel R, R analizi için isteğe bağlıdır; Vina ve deneyin doğrulaması Python ortamında çalışır. Windows/WSL üzerinde çalışma ayrıca sınanmadı.

```bash
git clone https://github.com/sanlibrk/Molek-ler-Docking.git
cd Molek-ler-Docking
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
(cd inputs && sha256sum -c SHA256SUMS)
python pilot.py --inputs inputs --out local-holo
python verify_pilot.py local-holo
python make_figures.py local-holo local-figures
python apo_control.py --inputs inputs --out local-apo
Rscript analysis/analyze.R local-holo/run_summary.csv local-r real
```

Yeni sonuç klasörleri önceden olmamalı. Arşiv verisini yanlışlıkla üzerine yazmayı önlemek için bu kural uygulanır. Çalıştırıcı 16 holo koşuyu birer çekirdekle sıralı çalıştırır; toplam süre bilgisayara bağlıdır. Arşivdeki süre yalnızca `Vina.dock()` çağrısıdır; harita üretimi, dönüştürme ve dosya yazma bunun dışında. Süreler aynı yürütme ortamındaki gözlemlerdir; özel/izole fiziksel CPU kıyaslaması değildir. Çalıştırma süresinin birebir yeniden üretilmesi beklenmez.

## Girdiler ve bilimsel sınırlar

| Dosya | İşlev |
|---|---|
| `inputs/3KB0.pdb` | [3KB0](https://www.rcsb.org/structure/3KB0): 1,95 Å PYL2–ABA kristal yapısı; zincir A ve yazar numarası A:189 olan A8S. Çalışmanın deneysel referansı. |
| `inputs/3KAZ.pdb` | [3KAZ](https://www.rcsb.org/structure/3KAZ): ABA içermeyen PYL2 yapısı; zincir C, zincir bütünlüğüne göre seçildi. BU2 ve su kayıtları modellenmedi. |
| `inputs/A8S.cif`, `inputs/A8S_ideal.sdf` | [RCSB A8S bileşeni](https://www.rcsb.org/ligand/A8S). Kimyasal grafik, stereoizomer ve koordinat–atom etiketi eşleştirme. |
| `data-run/prepared/` | Ayrılan protein, kristal ABA, farklı bir başlangıç konformasyonundan hazırlanan ligand ve Vina girdileri. |

Kristaldeki ABA koordinatları yalnız kutuyu merkezlemek ve poz geometrisini değerlendirmek için kullanıldı; arama bağımsız bir ETKDG konformerinden başlıyor. Referans bilindiğinden bu kör bağlanma yeri keşfi değildir. Sabit reseptör, suyun çıkarılması, ligandın karboksilat olarak modellenmesi, tek protonlanma/başlangıç konformasyonu ve sınırlı tekrarlar çalışmanın kapsamıdır. Malzeme nohut yaprak proteomu deneyinden değil, Arabidopsis yapısal veri arşivinden geliyor.

## Kodun katmanları

- `pilot.py`: CCD kimyasını ve kristal koordinatlarını eşler; Meeko ile PDBQT hazırlar; kutu, tohum, CPU ve koşu sırasını kaydeder. A/B arasında yalnız `exhaustiveness` değişir (A = 4, B = 16). Tohumlar 11–88, 11 artışla; sıra AB/BA dönüşümlü.
- `verify_pilot.py`: bağımsız RDKit grafik otomorfizması denetimi. Aynı poz, 5 Å öteleme ve eşdeğer atom permütasyonu kontrollerini yapar. Arşivde her pozun değerini ham koordinattan yeniden hesaplar.
- `apo_control.py`: 3KAZ C zincirini 3KB0 A koordinat çerçevesine ortak Cα atomları üzerinden Kabsch ile dönüştürür. Bilinen cebin aynı kutusunda üç keşif koşusu yürütür. RMSD'nin referansı yine 3KB0’daki ABA’dır; 3KAZ için ölçülmüş ABA pozu değildir. Sonuçlar holo A/B serisine katılmaz.
- `make_figures.py`: sayısal sonuçları tekrar eşleştirir ve tohum 11’deki ilk pozları kristal ile ortak protein çerçevesinde çizer. 2B izdüşüm, üç boyutlu RMSD’nin yerine geçmez.
- `analysis/analyze.R`: base R ile eşleştirilmiş tekrar, başarı oranı, süre oranı ve PDF grafik. Eksik koşu, geçersiz değer veya yinelenen tohum/kol varsa hata verir. Python ve R özetleri ayrı üretilebilir.

## Çıktı sözlüğü

| Konum | İçerik |
|---|---|
| `data-run/protocol.json` | Tohumlar, skor ve arama ayarları, yazılım sürümü, tanımlı ölçütler. |
| `data-run/A/<tohum>/`, `data-run/B/<tohum>/` | Vina’nın verdiği gerçek pozlar ve poz başına doğrulama. |
| `data-run/run_summary.csv` | Tohum başına bir satır/kol: birinci ve en yakın RMSD, süre, skor, geometrik en iyi adayın sırası. |
| `data-run/pose_metrics.csv` | Tüm pozlar; Kristal ABA'nın 4 Å çevresindeki kalıntı kümesiyle temas Jaccard oranı. 4 Å yakınlık hidrojen bağı kanıtı değildir. |
| `data-run/pilot_summary.json` | Kolların medyanları; eşik altında kalan koşu sayıları; eşleştirilmiş fark ve süre oranı. |
| `apo-run/` | Ayrı keşifsel karşılaştırmanın girdileri, pozları ve ölçümleri. |
| `r-results/` | Bağımsız R çıktıları ve grafik. |

RMSD, aynı protein çerçevesinde, **ligandı ayrıca çevirmeden/taşımadan**, ağır atomların element ve bağlantı grafiğine göre eşdeğer etiketlemeleri üzerinde alınan en küçük hatadır. Bu, Vina tablosundaki kendi en iyi pozuna göre hesaplanan RMSD sütunlarıyla karıştırılmamalı.
