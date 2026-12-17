# Triad Team — Değişken Komşuluk Arama ile kroA100

Karamanoğlu Mehmetbey Üniversitesi, Veri Bilimi ve Analitiği  
Python Programlama dönem projesi, 2026–2027 Güz

| Üye | Öğrenci numarası | GitHub deposu |
|---|---|---|
| Serkan İnanç | 251108014 | [serkaninnc](https://github.com/serkaninnc/TriadTeam_DegiskenKomsulukAramasi) |
| Salih Yusuf Abi | 251108018 | [salihyusufabi79-cloud](https://github.com/salihyusufabi79-cloud/Triad_Team-Degisken_komsuluk_aramasi) |
| Beyza Yılmaz | 251108016 | [beyzaaylmmaz](https://github.com/beyzaaylmmaz/Triad_Team-Degisken_komsuluk_aramasi) |

[Word raporu](Triad_Team_kroA100_Raporu.docx) ve [çevrimdışı sunum](Triad_Team_Sunum.html)

Sunum için HTML dosyasını bilgisayarınıza kaydedip tarayıcıda açın. Yön tuşlarıyla ilerleyin. **F** tam ekranı, **M** slayt listesini, **N** konuşmacı notlarını açar. **Esc** açık pencereyi kapatır. Sunumdaki resimler dosyaya gömülüdür. Yalnız yayın bağlantılarını açmak için internet gerekir.

## Çalıştırma

Python 3.12 ve [uv](https://docs.astral.sh/uv/) ile proje klasöründe çalıştırın. İlk kurulumda bağımlılıkların indirilmesi gerekebilir.

```powershell
uv sync --locked --python 3.12
uv run --locked python test_live.py
```

Paket, raporun dayandığı sonuçları içerir. Yukarıdaki testler bu sonuçları değiştirmez. Deneyleri baştan çalıştırmak için proje klasörünün bir kopyasında aşağıdaki komutu kullanın. Yeni ölçümler aynı adlı CSV ve PNG dosyalarının üzerine yazılır.

```powershell
uv run --locked python live.py
```

Kayıtlı CSV ve tur dosyalarından beş grafiği yeniden üretmek için `uv run --locked python live.py --plots-only` kullanın.

Ek GA deneyini tek başına yeniden çalıştırmak için aşağıdaki komutu kullanın. Komut yalnızca `ga_1000_` ile başlayan üç CSV’yi yeniler. Ana deney komutu ise bu üç dosyayı korur.

```powershell
uv run --locked python live.py --ga-1000
```

## Yöntem ve deney

Önce kroA100 referans turunu ölçüyoruz. Beklenen uzunluk **21.282** birimdir. Her tur bütün şehirleri tam bir kez içerir. Hesaba başlangıca dönüş de girer. Optimumdan sapma yüzdesi 100 × (uzunluk − optimum) / optimum ile hesaplanır.

1. En yakın komşuyla (NN) tur kurup 2-opt ile iyileştiriyoruz. Tohum 1–10 için başlangıç şehri aynı numaralı TSPLIB şehridir. Python indisi bu numaranın bir eksiğidir.
2. Değişken Komşuluk Arama (VNS), turun bir kopyasını sarsar ve 2-opt uygular. k = 1 yalnız takası, k = 2 takas ve ters çevirmeyi, k = 3 bunlara ek olarak çift köprüyü kullanır. Çift köprü dört parçayı A, D, C, B sırasına getirir.
3. Daha kısa aday kabul edilince takasa dönülür. Başarısızlıkta sıradaki komşuluk denenir. Sıra bittiğinde bir dış iterasyon tamamlanır.
4. kroA100’de üç ayarı ayrı ayrı on tohumla, önce 100 dış iterasyonla, sonra yaklaşık eşit süreyle çalıştırıyoruz.
5. Dersin genetik algoritmasında (GA) 100 birey, beşli turnuva, %90 sıralı çaprazlama, %50 ters çevirme ve iki elit birey kullanıyoruz. Süre hedefi, hazırlık dahil ana VNS ortalamasıdır. Program süreyi GA’da nesil, VNS’de dış iterasyon sınırında denetler.

## Kayıtlı kroA100 sonuçları

Her satır on koşuyu özetler. Standart sapma örnek standart sapmasıdır. Sapma ve süre sütunları koşu ortalamalarıdır.

| Yöntem | En iyi | Ortalama | Standart sapma | Sapma | Süre (s) |
|---|---:|---:|---:|---:|---:|
| NN | 26.133 | 27.110,6 | 785,2 | %27,39 | 0,000694 |
| NN + 2-opt | 22.065 | 22.653,8 | 466,7 | %6,45 | 0,010713 |
| GA | 51.465 | 54.525,4 | 2.709,7 | %156,20 | 2,664097 |
| VNS, k = 3 | 21.282 | 21.293,7 | 26,9 | %0,05 | 2,650595 |

| Ayar | 100 iterasyonda ortalama sapma | Optimum | Yaklaşık eşit sürede ortalama sapma | Optimum |
|---|---:|---:|---:|---:|
| k = 1 | %0,3815 | 2/10 | %0,0047 | 9/10 |
| k = 2 | %0,2490 | 4/10 | %0,1372 | 5/10 |
| k = 3 | %0,0550 | 6/10 | %0,0550 | 6/10 |

100 iterasyonda en düşük ortalama sapmayı k = 3 verdi. Süreyi yaklaşık eşitlediğimizde yalnız takas kullanan ayar daha fazla dış iterasyon tamamladı ve en düşük ortalama sapmayı verdi. k = 3 için %0,054976… doğrudan iki basamakta %0,05, dört basamakta %0,0550 görünür.

Süreler, GA’nın tamamladığı nesil sayısı ve süre sınırlı VNS sonuçları bilgisayar yüküne bağlıdır. Rapor ve sunum kaydedilen deneye aittir. Yeni çalıştırma bu belgeleri otomatik güncellemez.

## Ek deneyde GA’ya 1.000 nesil verirsek ne olur?

Dersin genetik algoritmasını 1–10 arasındaki aynı tohumlarla çalıştırdık. Başlangıç popülasyonu 0. nesil, son değerlendirme 1.000. nesildir. Karşılaştırmadaki tek ayar değişikliği durdurma kuralıdır.

| GA sınırı | Nesil | En iyi | Ortalama | Standart sapma | Ort. sapma | Ort. süre (s) |
|---|---:|---:|---:|---:|---:|---:|
| VNS süresi | 105–113 | 51.465 | 54.525,4 | 2.709,7 | %156,20 | 2,664097 |
| 1.000 nesil | 1.000 | 22.412 | 23.091,3 | 708,3 | %8,50 | 29,729059 |

Ortalama tur %57,65 kısaldı. Ek deneyde GA, süre sınırlı koşuların ortalama 11,2 katı süre kullandı. Bu nedenle dört yöntemin ana karşılaştırmasında süre sınırlı sonucu koruduk.

Her tohum için ilk deneyin durduğu nesli ikinci deneyin kaydından kontrol ettik. On uzunluk da eşleşti. Örneğin 1. tohumda 109. neslin en iyi turu her iki deneyde de 57.452 birimdir. Aynı koşunun 1.000. neslinde uzunluk 22.417 birime indi.

## Dosya rehberi

- [live.py](live.py) deney kodunu, [test_live.py](test_live.py) sekiz denetimi, [ek_deney.py](ek_deney.py) Bölüm 4 ek deneylerini içerir. Hazır metasezgisel kütüphane kullanılmadı.
- [data](data/) dizininde derste sağlanan [TSPLIB](https://comopt.ifi.uni-heidelberg.de/software/TSPLIB95/) kroA100 örneği ve referans turu yer alır. Veri okuma, mesafe, NN, 2-opt, çift köprü ve GA için KMÜ Python Programlama dersindeki koddan yararlandık.
- [graphs](graphs/) altında sekiz PNG (fig1–fig5 220 dpi, fig6–fig8 180 dpi), on iki CSV ve [en iyi tur](graphs/en_iyi.tour) bulunur. Bunlardan [ek_deneyler.csv](graphs/ek_deneyler.csv) ile fig6–fig8 `ek_deney.py` çıktısıdır. CSV ayırıcı virgül, ondalık işareti noktadır. Şehirler kayıtlarda 1’den başlar.
- [Başlangıçlar](graphs/baslangic_sonuclari.csv), [parametreler](graphs/parametre_sonuclari.csv), [süre kontrolü](graphs/esit_sure.csv) ve [karşılaştırma](graphs/karsilastirma_tablosu.csv) deneyin iki durdurma kuralını açıklar.
- [VNS](graphs/vns_sonuclari.csv), [GA](graphs/ga_sonuclari.csv), [yakınsama](graphs/yakinsama.csv) ve [şehir sıraları](graphs/vns_turlari.csv) ham sonuçlardır. VNS ana tablosu k = 3 satırlarının kopyasıdır, ek on koşu sayılmaz.
- Ek GA deneyinin [10 koşusu](graphs/ga_1000_sonuclari.csv), [her neslin en kısa tur uzunluğu](graphs/ga_1000_yakinsama.csv) ve [son turların şehir sıraları](graphs/ga_1000_turlari.csv) ayrı dosyalardadır. Her satırda tohum ve 1’den başlayan 100 şehir numarası bulunan tur dosyası, maliyetleri yeniden hesaplamak için kullanılabilir.
- [pdf](pdf/) dizininde raporda incelenen beş makalenin tam metni yer alır. Kaynaklar ve DOI adresleri rapordadır.


## Ek deneyler

Raporun 4. bölümündeki hamle sırası, tek hamle ve başlangıç turu deneyleri `uv run --locked python ek_deney.py` ile çalıştırılır. Sonuçlar `graphs/ek_deneyler.csv` ve `fig6`–`fig8` dosyalarına yazılır.
