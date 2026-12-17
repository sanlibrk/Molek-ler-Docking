# Sertan hocaya sunum: 10–12 dakikalık anlatım notları

Sunumun amacı bir molekülün nohut verimine etkisini göstermek değil. Bir docking iş akışını doğrulamak ve bunun nerede yararlı, nerede yetersiz olduğunu göstermek.

| Slayt | Anlatırken vurgula |
| --- | --- |
| 01 · Açılış | “Hormonun reseptör cebindeki deneysel konumuna hesaplamalı olarak ne kadar yaklaşabiliriz?” diye başla. Sağdaki görsel PDB koordinatlarından çizilmiş bir yapı izdüşümü. |
| 02 · Biyolojik bağlam | Sertan hocanın çalışması kuraklığın yaprak proteomuna etkisiyle ilgili. Biz aynı temayı alıp ayrı bir yapısal soruya dönüştürüyoruz. Nohut ile Arabidopsis’i aynı deney gibi sunma. |
| 03 · Mekanizma | ABA’nın PYL2’yi nasıl etkileyebildiğini anlat, sonra PP2C ve SnRK2’nin bu pilotta ölçülmediğini açıkça belirt. |
| 04 · Kristal referans | 3KB0’ın iki rolünü açıkla: reseptörün konumunu verir ve ABA için bağımsız karşılaştırma koordinatlarını sağlar. Cebin önceden bilinmesi kör arama yapılmadığı anlamına gelir. |
| 05 · Hazırlama | PDB koordinatları hazır bir docking girdisi değildir. Kimyasal temsil ve zincir kararı yanlışsa motor çalışır ama yanlış soruya cevap verebilir. |
| 06 · Algoritma | “BFS’de komşular belli; burada yer ve açılar sürekli” cümlesiyle başla. Rastgele adımın keşif, BFGS’nin ince ayar, Metropolis’in konumu değiştirme kararı olduğunu söyle. Izgara skor hesabını hızlandırır. |
| 07 · Alternatifler | “İyi poz bulunmuş ama geriye atılmışsa aday listesini sabit tutup skoru değiştiririz.” AutoDock4’e geçişin karma bir karşılaştırma olduğunu unutma. |
| 08 · Mimari | Hocaya bir ölçümün ham dosyaya ve ayarlara kadar izlenebildiğini göster. Vina’yı R ile karıştırma: ilki modelleri üretir, ikincisi tabloyu analiz eder. |
| 09 · Ölçüm | RMSD’yi 0 ve 2 Å örneğiyle bir kez sözlü hesapla. Vina’nın göreli RMSD sütununun kristal referansı kullanmadığını özellikle söyle. |
| 10 · Hizalama | “Ligand aynı şekli korusa da cebin yanlış tarafında durabilir.” İki grafik o farkı gösteriyor. |
| 11 · A/B | Aynı tohumların tekrar kullanılmasının hesaplama karşılaştırması olduğunu belirt. Bunlar farklı bitkiler veya biyolojik tekrarlar değil. |
| 12 · Geometrik sonuç | Önce dikey ekseni ve bir çizginin neyi temsil ettiğini açıkla. Sonra medyan eşli farkı ve 2 Å eşiğini oku. Grafiğin göstermediği bir etkiyi iddia etme. |
| 13 · Aday ve sıra | Birinci aday başarı oranıyla herhangi bir aday başarı oranının paydalarını açıkla. Süreyi not et: aynı başarı daha çok hesaplama isteyebilir. |
| 14 · Sınırlar | “Neyi söyleyebiliriz?” diye sor. Bir yapı ve bir ligandla yöntemin genel doğruluğu veya bir bitkinin kuraklık direnci kanıtlanmaz. |
| 15 · Gerçek pozlar | Kristal ABA ile top-1 tahminleri aynı protein çerçevesinde göster. Seçilenler en düşük ve en yüksek RMSD’li iki uç örnek. Temas benzerliği mesafe eşiğine bağlı ve hidrojen bağı kanıtı değil. |
| 16 · Kaynaklar | Hocanın nohut çalışmasını, PDB verisini ve Vina yöntem makalesini ayrı ayrı göster. Ayrıntı ve yeniden çalıştırma için repoya geç. |

**Sık soru:** “RMSD iyi ama skor niye daha kötü?” Geometri ve skor iki ayrı ölçüm. Doğruya yakın bir poz listede bulunduysa yeniden sıralama incelenebilir. Yakın poz yoksa önce girdiyi ve örneklenen alanı kontrol ederiz.
