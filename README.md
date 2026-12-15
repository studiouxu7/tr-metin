# tr-metin

Python'un `lower`, `upper` ve `sorted` işlevleri Türkçe kurallarını bilmez: `"IĞDIR".lower()` sonucu `iğdır` olur, `Çan` listede `Zil`den sonra gelir.
tr-metin bunları düzeltir, özel adlara da ek getirir.
Ağ bağlantısı kurmaz, bağımlılığı yoktur.

*Correct Turkish casing, alphabetical sorting, slugs and case suffixes for proper nouns. No dependencies.*

## Kurulum

```bash
pip install git+https://github.com/studiouxu7/tr-metin
```

## Kullanım

```python
from tr_metin import kucuk, buyuk, baslik, sirala, slug, ek

print(kucuk("IĞDIR"))                      # ığdır
print(buyuk("izmir"))                      # İZMİR
print(baslik("KONYA'DA ilk gün"))          # Konya'da İlk Gün
print(sirala(["Zil", "Çan", "Can"]))       # ['Can', 'Çan', 'Zil']
print(slug("Iğdır'da Çığ Uyarısı!"))       # igdirda-cig-uyarisi

print(ek("Konya", "bulunma"))              # Konya'da
print(ek("Ahmet", "ayrilma"))              # Ahmet'ten
print(ek("Zonguldak", "yonelme"))          # Zonguldak'a
```

`sirala`, `sorted` gibi `anahtar` (işlev) ve `ters` alır. `list.sort` veya başka bir yerde kullanmak için `siralama_anahtari` vardır.
Sıra: boşluk, noktalama, rakam, harf. `â`, `î`, `û` şapkasız harf gibi sıralanır; rakamlar tek tek karşılaştırılır (`10`, `2`den önce gelir).

## Ekler

| `durum` | Ayşe | Yusuf |
| --- | --- | --- |
| `belirtme` | Ayşe'yi | Yusuf'u |
| `yonelme` | Ayşe'ye | Yusuf'a |
| `bulunma` | Ayşe'de | Yusuf'ta |
| `ayrilma` | Ayşe'den | Yusuf'tan |
| `tamlayan` | Ayşe'nin | Yusuf'un |
| `vasita` | Ayşe'yle | Yusuf'la |

İki istisna yazıdan anlaşılmaz, siz belirtirsiniz:

```python
# Son ünlüsü kalın olduğu hâlde ince ek alan adlar: Kemal, Cemal, Bilal, İclal...
print(ek("Kemal", "yonelme", ince=True))           # Kemal'e

# Üçüncü kişi iyelik ekiyle biten adlar
print(ek("Kapalıçarşı", "yonelme", iyelik=True))   # Kapalıçarşı'na
print(ek("Van Gölü", "bulunma", iyelik=True))      # Van Gölü'nde
```

## Sınırlar

- **İstisnaları kendisi bulmaz.** `ince=True` verilmezse `Kemal'a` gibi yanlış bir sonuç döner.
- Kısaltmalar harf harf okunuyorsa sonuç yanlış olabilir (`ABD'ye` yerine `ABD'a`). Ünlüsü olmayanlar (`TDK`) `ValueError` verir.
- Rakam veya noktalamayla biten adlar `ValueError` verir.
- Yabancı adlarda ek okunuşa göre gelir, kütüphane ise yazılışa bakar (`Shakespeare`, `Bordeaux` yanlış çıkar).
- TDK'ye göre kurum adlarına gelen ekler kesmeyle ayrılmaz (Anadolu Üniversitesine). `ek` her zaman kesme koyar.
- Yalnızca özel adlar içindir; `kitap` → `kitaba` gibi yumuşamaları yapmaz.
- Harf çevirisi her metni Türkçe sayar: `kucuk("WINDOWS")` → `wındows`.
- `baslik` "ve", "ile" gibi bağlaçları da büyütür, kısaltmaları bozar (`TDK` → `Tdk`).
- `slug` Latin dışı harfleri atar.

## Geliştirme

```bash
pip install -e ".[test]"
pytest
```

## Lisans

MIT
