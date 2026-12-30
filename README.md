# Gökbey (TAI T625) – 3D Baskı Maketi

> **Baskı öncesi** · [Güncel parça ayarları ve 3MF dosyaları](BASKI.md). Aşağıdaki yön, destek veya kenarlık önerileri farklıysa güncel tabloyu kullanın.

TAI T625 Gökbey genel maksat helikopterinin 1:100 ölçekli, 3D yazıcıyla basılabilir hobi modeli.
Model tamamen Python scriptleriyle üretilir: geometri `gokbey.py` (manifold3d), renkler/renderlar
`gokbey_blender.py` (Blender).

![3/4 önden](render_34.png)

| | |
|---|---|
| ![Yandan](render_yan.png) | ![Kokpit](render_kokpit.png) |
| ![Kuyruk](render_kuyruk.png) | ![Rotor göbeği](render_rotor.png) |
| ![Burun](render_burun.png) | ![Motor kaportası](render_kaporta.png) |

![Parçalar](render_parcalar.png)

| | |
|---|---|
| ![Stand](render_stand.png) | ![Stand önden](render_stand_on.png) |

## Ölçüler

- Ölçek **1:100** – boy **140 mm** (burun ucundan kuyruk rotoruna), genişlik 46 mm (stabilizer dahil), yükseklik 47 mm
- Ana rotor çapı **132 mm** (gerçeği 13,2 m), 5 pala
- Gerçek ölçüler: toplam uzunluk 15,87 m, rotor 13,2 m (Wikipedia); diğer oranlar fotoğraflardan

## Sürüm

30 Nisan 2026'da Türk Kara Kuvvetleri'ne teslim edilen ilk seri Gökbey'in dış görünüşü
([Scramble haberi](https://www.scramble.nl/military-news/first-goekbey-for-turkish-land-forces-command)).
Mavi prototip değil.

## Detaylar

- **Gövde:** iki parçalı ön cam ve orta dikme, tepe camları, burun altı (chin) camlar, 4 çerçevesiz yan pencere,
  küt burun, burun yanında pitot çubukları, cam silecekleri
- **Yüzey:** panel çizgileri, perçin sıraları, servis ve yakıt kapakları, kapı çizgileri, kulplar, menteşeler,
  sürgülü kapı rayı, kapı altında boydan boru basamak
- **Motor kaportası:** yanlarda oval tel kafesli hava girişleri, panjurlar, ağız halkalı kısa yuvarlak egzozlar
- **Ana rotor:** 5 profilli pala, açık göbek mekanizması (flanş, mil somunu, kol kulakları), pala bağlantı civataları, damperler, hatve kolu ve
  çubukları, kök ve uç çizgileri; gövdede swashplate kulakları ve kumanda çubukları
- **Kuyruk:** geriye yatık ince dikme, tepede yuvarlak dişli kutusu, 4 palalı kuyruk rotoru ve göbek kumandası, kuyruk mili kaportası, istikamet ve irtifa dümeni çizgileri,
  yatay stabilizer, alt yüzgeç
- **Alt takım:** çift burun tekeri ve makası, bijonlu ana teker jantları, sponsonlar
- **Diğer:** bıçak ve çubuk antenler, yük kancası yuvası, seyir ve çakar ışıkları
- **Yalnız renkli dosyada:** kuyruk bomunda **TÜRK KARA KUVVETLERİ** yazısı (bu boyda 0,4 mm uçla basılamaz,
  STL'de bom düzdür), kokartlar, bayrak, burundaki küçük beyaz işaretler,
  sarı pala uçları

## Boya

Fotoğraflardaki teslim edilen araca göre: tek renk mat koyu zeytin (gri-yeşil) gövde, çerçevesiz koyu camlar,
açık gümüş rotor göbeği, metal gri iniş takımı, koyu metal egzoz, koyu palalar, siyah lastikler. Her iki yanda, kuyruk
kirişinin başında bir kırmızı-beyaz kokart, kuyruk bomunda siyah yazı, dikey kuyrukta Türk bayrağı.

## Klasörler

| Klasör | İçerik |
|---|---|
| `renksiz_STL/` | **Baskı için** 11 maket parçası ve stand (aşağıda), hepsi kendi baskı yönünde |
| `STEP/` | Standın STEP dosyası |
| `renkli_OBJ/` | Renkli görünüm (Blender: Dosya → İçe Aktar → Wavefront .obj). `.mtl` dosyası yanında kalmalı |
| `renkli_GLB/` | Aynı parçalar renkli GLB olarak |
| `gokbey.blend` | Tam Blender sahnesi (rotor takılı) |
| `kontrol_*.png` | 4 yandan kontrol görüntüleri |

## Baskı parçaları (`renksiz_STL/`)

STL'ler tablaya oturacak yönde kayıtlıdır; döndürme, **destek yok**. Sağ/sol uçağın kendi sağı ve solu
(kuyruk rotoru sağda).

| Dosya | Tablaya basan yüz | Destek |
|---|---|---|
| `1_govde_sol.stl` | kesit yüzü (SOL yazılı) | yok |
| `2_govde_sag.stl` | kesit yüzü (SAG yazılı), kuyruk rotoru pimi üstte | yok |
| `3_ana_rotor.stl` | düz | yok |
| `4_kuyruk_rotoru.stl` | göbeğin arka yüzü | yok |
| `5_stabilizer_sol.stl` | uç plakası (dik) | yok |
| `6_stabilizer_sag.stl` | uç plakası (dik) | yok |
| `7_burun_teker.stl` | dik, düz tekerlek altları | yok |
| `8_ana_teker_sol.stl` | tekerin iç yüzü (SOL yazılı) | yok |
| `9_ana_teker_sag.stl` | tekerin iç yüzü (SAG yazılı) | yok |
| `10_kucuk_parcalar.stl` | düz: iki anten, çerçeveye bağlı | yok |
| `11_stand.stl` | düz taban | yok |
| `12_govde_pimleri.stl` | yatık, geniş yüz: iki gövde pimi | yok |

**Gövde pimleri:** büyük 8 × 5 mm kesitli pim kabine, küçük 4 × 3 mm olan kuyruk dibine girer. Boyları 8,6 mm,
her yarıya 4,3 mm oturur. Üst ön köşeleri kesik olduğu için tek yönde girer. Yuvalarda her yanda 0,13 mm boşluk
var, tavanları kısa köprüdür. Sıkı gelirse pimin yüzlerini hafifçe zımparala.

Öneriler (0,4 mm uç): 0,12 mm katman, gövdede %15 doluluk, küçük parçalarda %100. Stabilizer, burun tekeri
ve küçük parçalarda kenarlık (brim) kullan, baskıyı yavaşlat. Gövde yarılarında egzozun ve sponson arkasının
alt yüzü 45°'den yatıktır; desteksiz basılır ama hafif pürüzlü çıkabilir. İnce detay için 0,2 mm uç daha iyi sonuç verir.

## Stand

125 × 58 × 12 mm düz antrasit blok. Üstündeki 0,8 mm derin yuvalara burun tekeri ve iki ana teker
0,3 mm boşlukla oturur, maket düz durur. Ön yüzde 0,6 mm kabartma ay yıldız ve **GÖKBEY**, sağ altta
küçük bir **OTS** imzası (2 mm harf, 0,4 mm kabartma) var. Kabartmayı beyaza boya ya da 0. katmandan
itibaren renk değişimiyle bas. OTS için 0,4 mm uçta ince duvar algılamayı aç, 0,2 mm uç daha net basar.
Ön yüz dikey olduğundan kabartma desteksiz basılır.

## Montaj sırası

Boyayı yapıştırmadan önce yap; yapışma yüzlerini boyasız bırak. Yapıştırıcı: CA.

1. Büyük pimi kabindeki, küçük pimi kuyruk tarafındaki yuvaya (`2_govde_sag`) kesik köşesi üst öne gelecek
   şekilde sok, `1_govde_sol`u üstüne kapat. Kesit yüzüne yapıştırıcı sür, lastik veya bantla sıkılı tut.
2. Antenleri çerçeveden kes. Uçları 1,5 × 1 mm yassı dildir, kokpit üstündeki yuvalara girer. Dilin alt arka köşesi
   kırıktır; ters takarsan en az 0,7 mm yukarıda kalır. İki anten aynıdır.
3. Kuyrukta iki yuva var: sol stabilizerin dar ve yüksek kaması öndekine, sağın geniş ve alçak kaması arkadakine
   girer. Her birini kendi yanından yapıştırıcıyla tak. Yanlış yuvaya ya da ters girmez, zorlama.
4. Burun tekerini alttan tak (pahlı köşeler öne).
5. Ana tekerleri sponsonların altından tak: yazılı düz yüz içeri, destek kolu öne. Üç teker de masaya değmeli.
6. Kuyruk rotorunu sağdaki pime sonuna kadar geçir (3 mm). Dönmesi için yapıştırıcıyı yalnız pimin ucuna çok az sür ya da hiç sürme.
7. Ana rotoru direğin üstündeki Ø2,8 mm pime tak (4,7 mm kör delik Ø3,1 mm, dönebilir; sabitlemek için bir damla CA).
8. Tekerleri standdaki yuvalara oturt.

Boya: gövde ve stabilizerler mat koyu zeytin, camlar koyu, rotor göbeği açık gümüş, kafes koyu, palalar ve lastikler siyah
(renk sınırları için `render_yan.png` ve `kontrol_*.png` görüntülerine bak).

Her geçmenin takılı halde kesiti:

![Montaj kesitleri](render_montaj.png)

## Yeniden üretme

```
pip install manifold3d numpy
python gokbey.py .
python stand_pocket.py
cad server start          # kapalıysa
cad run stand.py          # çıktıdaki "id:" değerini kullan
cad model export <id> STEP/11_stand.step
cad model export <id> renksiz_STL/11_stand.stl --tolerance 0.005
blender --background --factory-startup --python gokbey_blender.py -- .
```

`gokbey.py` parça STL'lerini ve renk katmanlarını, `stand_pocket.py` teker yuvalarını, `stand.py` standı
(build123d ve `cad` aracı gerekir), Blender 5.3 ise renkli OBJ/GLB dosyalarını, renderları ve `.blend`
sahnesini oluşturur. Teker yerleşimi değişmedikçe stand adımları (stand_pocket.py ve cad) atlanabilir. Gövde şekli `gokbey.py` içindeki `FUS` kesit tablosundan, detaylar ilgili
sabitlerden değiştirilebilir.

## Emin olunmayanlar

- Sol yandaki yazı, kokart ve hava girişi sağ yanın aynısı kabul edildi.
- Hava girişinin ve dişli kutusunun ölçüleri fotoğraftan göz kararıdır.
- Rotor göbeği sadeleştirildi; gerçek mekanizmanın parçaları tek tek işlenmedi.

## Lisans

- Kod (`gokbey.py`, `gokbey_blender.py`, `stand.py`, `stand_pocket.py`): **MIT** – bkz. `LICENSE`
- 3D modeller, renderlar ve diğer dosyalar: **CC BY 4.0** – bkz. `LICENSE-MODELS`

## Uyarı

Bu proje **resmi değildir**; TUSAŞ (Türk Havacılık ve Uzay Sanayii) veya başka bir kurumla
bağlantısı yoktur. Yalnızca kamuya açık fotoğraflardaki dış görünüşe bakılarak yapılmış bir
**hobi / sergi maketidir**; gerçek hava aracına ait hiçbir teknik bilgi içermez.
"Gökbey" ve "T625" adları ve tasarımı ilgili hak sahiplerine aittir.
