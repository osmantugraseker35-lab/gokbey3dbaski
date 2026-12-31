[English](#english) · [Türkçe](#turkce)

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

![Montaj kesitleri](render_montaj.png)

<a id="english"></a>

# Gökbey (TAI T625) – 3D-Printable Model

> **Before printing** · [Current per-part settings and 3MF files](BASKI.md). If the orientation, support or brim advice below differs, use the current table.

A 1:100 scale, 3D-printable hobby model of the TAI T625 Gökbey utility helicopter.
The model is generated entirely by Python scripts: geometry `gokbey.py` (manifold3d), colours/renders
`gokbey_blender.py` (Blender).

## Size

- Scale **1:100** – length **140 mm** (nose tip to tail rotor), width 46 mm (including stabilizer), height 47 mm
- Main rotor diameter **132 mm** (real 13.2 m), 5 blades
- Real dimensions: overall length 15.87 m, rotor 13.2 m (Wikipedia); other proportions from photos

## Version

The exterior of the first series Gökbey delivered to the Turkish Land Forces on 30 April 2026
([Scramble news](https://www.scramble.nl/military-news/first-goekbey-for-turkish-land-forces-command)).
Not the blue prototype.

## Details

- **Fuselage:** two-piece windscreen and centre post, roof windows, chin windows, 4 frameless side windows,
  blunt nose, pitot probes beside the nose, windscreen wipers
- **Surface:** panel lines, rivet rows, service and fuel caps, door lines, handles, hinges,
  sliding door rail, full-length tube step under the door
- **Engine cowling:** oval wire-mesh air intakes on the sides, louvres, short round exhausts with lip rings
- **Main rotor:** 5 aerofoil blades, exposed hub mechanism (flange, shaft nut, arm lugs), blade attachment bolts, dampers, pitch horn and
  rods, root and tip lines; swashplate lugs and control rods on the fuselage
- **Tail:** thin swept-back fin, round gearbox on top, 4-blade tail rotor and hub control, tail shaft fairing, rudder and elevator lines,
  horizontal stabilizer, ventral fin
- **Landing gear:** twin nose wheel and scissor, main wheel rims with wheel nuts, sponsons
- **Other:** blade and rod antennas, cargo hook recess, navigation and strobe lights
- **In the colour file only:** **TÜRK KARA KUVVETLERİ** (Turkish Land Forces) lettering on the tail boom (cannot be printed at this size with a 0.4 mm nozzle,
  the boom is flat in the STL), roundels, flag, small white markings on the nose,
  yellow blade tips

## Paint

Following the delivered aircraft in photos: single-colour matt dark olive (grey-green) fuselage, frameless dark glazing,
light silver rotor hub, metal grey landing gear, dark metal exhaust, dark blades, black tyres. A red and white roundel on both sides at the start of the tail
boom, black lettering on the tail boom, Turkish flag on the vertical tail.

## Folders

| Folder | Contents |
|---|---|
| `renksiz_STL/` | **For printing:** 11 model parts and the stand (below), each in its own print orientation |
| `STEP/` | STEP file of the stand |
| `renkli_OBJ/` | Colour view (Blender: File → Import → Wavefront .obj). The `.mtl` file must stay next to it |
| `renkli_GLB/` | The same parts as colour GLB |
| `gokbey.blend` | Full Blender scene (rotor fitted) |
| `kontrol_*.png` | Check images from 4 sides |

## Print parts (`renksiz_STL/`)

The STLs are saved in the orientation that sits on the bed; do not rotate. **Supports** are on only for `1_govde_sol`, `2_govde_sag`, `4_kuyruk_rotoru`, `5_stabilizer_sol` ([BASKI.md](BASKI.md)). Right/left are the aircraft's own right and left
(the tail rotor is on the right).

| File | Face on the bed | Support |
|---|---|---|
| `1_govde_sol.stl` | cut face (marked SOL) | on |
| `2_govde_sag.stl` | cut face (marked SAG), tail rotor pin on top | on |
| `3_ana_rotor.stl` | flat | none |
| `4_kuyruk_rotoru.stl` | back face of the hub | on |
| `5_stabilizer_sol.stl` | end plate (upright) | on |
| `6_stabilizer_sag.stl` | end plate (upright) | none |
| `7_burun_teker.stl` | upright, flat wheel bottoms | none |
| `8_ana_teker_sol.stl` | inner face of the wheel (marked SOL) | none |
| `9_ana_teker_sag.stl` | inner face of the wheel (marked SAG) | none |
| `10_kucuk_parcalar.stl` | flat: two antennas, attached to a frame | none |
| `11_stand.stl` | flat base | none |
| `12_govde_pimleri.stl` | lying on the wide face: two fuselage pins | none |

**Fuselage pins:** the large pin with an 8 × 5 mm section goes into the cabin, the small 4 × 3 mm one into the tail root. They are 8.6 mm long
and seat 4.3 mm into each half. The upper front corners are clipped, so they fit one way only. The slots have 0.13 mm clearance on each side
and their ceilings are short bridges. If tight, sand the faces of the pin lightly.

Recommendations (0.4 mm nozzle): 0.12 mm layers, 15% infill on the fuselage, 100% on small parts. Use a brim on the stabilizers, nose wheel
and small parts, and slow the print down. On the fuselage halves the undersides of the exhaust and the back of the sponson
are flatter than 45°; supports are on for the fuselage halves ([BASKI.md](BASKI.md)). A 0.2 mm nozzle gives better fine detail.

## Stand

A flat 125 × 58 × 12 mm anthracite block. The nose wheel and two main wheels sit in the 0.8 mm deep sockets on top
with 0.3 mm clearance, and the model stands level. On the front face a 0.6 mm raised crescent and star and **GÖKBEY**, bottom right
a small **OTS** signature (2 mm letters, 0.4 mm raised). Paint the raised detail white or print it with a colour change
from layer 0 of it. For OTS turn on thin wall detection with a 0.4 mm nozzle; a 0.2 mm nozzle prints it more clearly.
The front face is vertical, so the raised detail prints without support.

## Assembly order

Paint before gluing; leave the gluing faces unpainted. Glue: CA.

1. Push the large pin into the cabin slot and the small pin into the tail slot (in `2_govde_sag`), clipped corner at the top front,
   then close `1_govde_sol` onto it. Apply glue to the cut face and hold tight with rubber bands or tape.
2. Cut the antennas from the frame. Their ends are 1.5 × 1 mm flat tongues that go into the slots above the cockpit. The lower rear corner of the tongue
   is clipped; fitted backwards it stays at least 0.7 mm high. The two antennas are identical.
3. There are two slots in the tail: the narrow, tall key of the left stabilizer goes into the front one, the wide, low key of the right into the rear one.
   Fit each from its own side with glue. It does not go into the wrong slot or backwards, do not force it.
4. Fit the nose wheel from below (chamfered corners forward).
5. Fit the main wheels under the sponsons: flat face with lettering inward, brace arm forward. All three wheels should touch the table.
6. Push the tail rotor all the way onto the pin on the right (3 mm). So that it can turn, put very little glue on the tip of the pin only, or none.
7. Fit the main rotor onto the Ø2.8 mm pin on the mast (4.7 mm blind hole Ø3.1 mm, it can turn; a drop of CA to fix it).
8. Seat the wheels in the sockets on the stand.

Paint: fuselage and stabilizers matt dark olive, glazing dark, rotor hub light silver, mesh dark, blades and tyres black
(for the colour boundaries see the `render_yan.png` and `kontrol_*.png` images).

Section of each joint as assembled:

## Regenerating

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

`gokbey.py` creates the part STLs and colour layers, `stand_pocket.py` the wheel sockets, `stand.py` the stand
(build123d and the `cad` tool are required), and Blender 5.3 the colour OBJ/GLB files, renders and the `.blend`
scene. The stand steps (stand_pocket.py and cad) can be skipped as long as the wheel layout does not change. The fuselage shape can be changed from the `FUS` section table in `gokbey.py`, details from the relevant
constants.

## Uncertainties

- The lettering, roundel and air intake on the left side were taken to be the same as the right.
- Dimensions of the air intake and gearbox are by eye from photos.
- The rotor hub is simplified; the parts of the real mechanism were not modelled one by one.

## License

- Code (`gokbey.py`, `gokbey_blender.py`, `stand.py`, `stand_pocket.py`): **MIT** – see `LICENSE`
- 3D models, renders and other files: **CC BY 4.0** – see `LICENSE-MODELS`

## Notice

This project is **unofficial**; it is not connected with TUSAŞ (Turkish Aerospace Industries) or any other organisation.
It is a **hobby / display model** made only from the exterior seen in public
photos; it contains no technical information about the real aircraft.
The names "Gökbey" and "T625" and the design belong to their respective rights holders.

---

<a id="turkce"></a>

# Gökbey (TAI T625) – 3D Baskı Maketi

> **Baskı öncesi** · [Güncel parça ayarları ve 3MF dosyaları](BASKI.md). Aşağıdaki yön, destek veya kenarlık önerileri farklıysa güncel tabloyu kullanın.

TAI T625 Gökbey genel maksat helikopterinin 1:100 ölçekli, 3D yazıcıyla basılabilir hobi modeli.
Model tamamen Python scriptleriyle üretilir: geometri `gokbey.py` (manifold3d), renkler/renderlar
`gokbey_blender.py` (Blender).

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

STL'ler tablaya oturacak yönde kayıtlıdır; döndürme. **Destek** yalnız `1_govde_sol`, `2_govde_sag`, `4_kuyruk_rotoru`, `5_stabilizer_sol` için açık ([BASKI.md](BASKI.md)). Sağ/sol uçağın kendi sağı ve solu
(kuyruk rotoru sağda).

| Dosya | Tablaya basan yüz | Destek |
|---|---|---|
| `1_govde_sol.stl` | kesit yüzü (SOL yazılı) | var |
| `2_govde_sag.stl` | kesit yüzü (SAG yazılı), kuyruk rotoru pimi üstte | var |
| `3_ana_rotor.stl` | düz | yok |
| `4_kuyruk_rotoru.stl` | göbeğin arka yüzü | var |
| `5_stabilizer_sol.stl` | uç plakası (dik) | var |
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
alt yüzü 45°'den yatıktır; gövde yarılarında destek açıktır ([BASKI.md](BASKI.md)). İnce detay için 0,2 mm uç daha iyi sonuç verir.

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
