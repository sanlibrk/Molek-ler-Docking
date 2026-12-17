# Ders 2 | Vina pozları nasıl arar? Algoritma, mimari ve alternatifler

## Neyi arıyoruz?

Bir durum: `poz = (konum, yön, esnek bağ açıları)`. Bunlar sürekli değerlerdir; ligandı 1° de 1,01° de döndürebiliriz. Skor fonksiyonunun düşük olduğu pozları arıyoruz. BFS ve DFS ise tanımlı düğüm ve kenarlara sahip grafı dolaşır. İstersek pozları kaba aralıklarla yapay bir grafa dönüştürebiliriz, ama aralıklar inceldikçe veya esnek bağlar arttıkça aday sayısı hızla büyür; kaba aralıklar da iyi pozları atlayabilir.

## Neden tekrarlı yerel arama?

Pozun yakınında, eğim bilgisi hangi yönde puanın düşebileceğini söyler. Fakat sadece en yakındaki minimuma inersek başka bölgeleri kaçırabiliriz. Vina'nın [özgün çalışması](https://pmc.ncbi.nlm.nih.gov/articles/PMC3041641/) çeşitli küresel yöntemleri değerlendirdiğini ve tekrarlı yerel aramayı seçtiğini bildirir; bu seçim bütün proteinlerde üstünlük iddiası değildir.

| Mekanizma | Ne yapıyor? | Neden var? | Sınırı |
| --- | --- | --- | --- |
| Rastgele poz değişikliği | Konumu, yönü veya bir burulmayı değiştirir. | Yeni bölgelere geçmeye fırsat verir. | Her iyi bölgenin ziyaret edildiğini garanti etmez. |
| BFGS | Skor ve gradyanla yakındaki pozu iyileştirir; önceki adımlardaki eğim farklarından eğriliği yaklaşık öğrenir. | Her yönü taramak veya tam ikinci türevleri yeniden hesaplamak yerine yerel bilgiyi kullanır. | Yerel minimumu iyileştirebilir, küresel minimumu tek başına bulmaz. |
| Metropolis kabulü | Daha düşük skora geçer; daha yüksek skora da bir olasılıkla geçebilir. | İlk yerel minimuma kilitlenme riskini azaltır. | Başarı arama bütçesine ve puanlama modeline bağlıdır. |
| Ayrı başlangıçlar | Birden çok arama aynı soruna farklı pozlardan yaklaşır; paralel çalışabilir. | Kapsamı artırır, çok çekirdeği kullanır. | Tekrar sayısının artması fiziksel doğruluk garantisi değildir. |

Basitleştirilmiş akış: `başlangıç → rastgele hamle → BFGS ile yerel iyileştirme → Metropolis ile kabul/ret → tekrarla → benzer pozları grupla ve sırala`. Bu bir açıklama şemasıdır, kaynak kodunun satır satır kopyası değildir.

## Yazılım mimarisi: hangi modül hangi soruya cevap verir?

1. **Girdi hazırlama:** Kristal yapıdan reseptör, hareketli ligand ve ayrı deneysel referansı ayır. Kimyasal temsil kararlarını (atom tipi, protonlanma, esnek bağlar) belgeye yaz.
2. **Arama kutusu ve skor ızgarası:** Kutu, aramanın fiziksel sınırıdır. Izgara, sabit reseptörün katkısını önceden hesaplayıp tekrar kullanır. Aradaki konumlarda skor enterpolasyonla değerlendirilir; ligand ızgara düğümlerine kilitlenmez. Izgara, bir arama ağacı değildir.
3. **Optimizasyon motoru:** Bir poz üretir, puanlar ve iyileştirir. Arama bütçesi ve tohumlar deney parametresidir. Bunları değiştirmek farklı bir biyolojik hipotez değil, hesaplama duyarlılığı kontrolüdür.
4. **Pozlar ve değerlendirme:** Ham pozları ve skorları kaydet. Kristal referansa göre RMSD'yi bağımsız hesapla; birinci sıradaki ve geometriye göre en yakın adayı ayrı raporla. R veriyi özetler; Vina'nın görevini üstlenmez.

**Biyolog ↔ mühendis:** Aynı atomların uygun teması biyolojik sorudur; “uygun teması temsil eden skor ve arama onu buluyor mu?” sayısal sorudur. Kötü bir girdi, modelin sınırlı skoru ve eksik arama üç farklı hata kaynağıdır. Bir tek düşük skor bunları ayıramaz.

## Alternatifler: hangisi hangi soruya cevap verir?

| Alternatif | Ne farklı? | Ne zaman deneriz? |
| --- | --- | --- |
| [AutoDock4](https://pmc.ncbi.nlm.nih.gov/articles/PMC2760638/) | Popülasyon tabanlı Lamarckçı genetik algoritma; yerel iyileştirme bireye geri yazılır. Kendi skor modeli vardır. | Farklı bir arama yaklaşımı ve skor ailesi ile bağımsız kıyas gerektiğinde. İki unsur birden değiştiği için tek farkın algoritma olduğunu söylemeyiz. |
| [GNINA](https://doi.org/10.1186/s13321-021-00522-2) | Sinir ağıyla poz puanlama / yeniden sıralama seçeneği. | Aynı adaylar arasında kristale yakın poz var ama Vina geriye atıyorsa, sabit adaylar üzerinde yeniden sıralama sorusunu incelemek için. |
| Kaba ızgara taraması | Az boyutlu bir oyuncak problemde noktaları sırayla değerlendirir. | Optimizasyon fikrini öğrenmek için iyi bir karşılaştırma; gerçek, esnek liganda ana yöntem olarak seçilmedi. |

**Bu proje için seçim:** Önce tek araçla PYL2–ABA yeniden yerleştirmesini doğrula: ölçütleri önceden yaz, aynı girdi ve kurallarla tekrarla. İlk sıra kötü ama yakın aday varsa yeniden sıralamayı; hiç yakın aday yoksa önce girdi ve arama bütçesini incele. Alternatifler literatür seçenekleridir; henüz PYL2 üzerinde ölçülmüş karşılaştırmalar değildir.

**Hocanın sorabileceği soru:** “Grid varsa niye BFS yok?” Grid bir tablo, algoritmanın adayları sırayla dolaştığı bir graf değil. Skor sorgusunu ucuzlatır; arama sürekli poz uzayında yürür.
