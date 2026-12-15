import random
import re
import unicodedata
from pathlib import Path

import pytest

from tr_metin import baslik, buyuk, ek, kucuk, sirala, siralama_anahtari, slug

DURUMLAR = ["belirtme", "yonelme", "bulunma", "ayrilma", "tamlayan", "vasita"]


def nfd(s):
    return unicodedata.normalize("NFD", s)


@pytest.mark.parametrize(
    "buyugu, kucugu",
    [
        ("IĞDIR", "ığdır"),
        ("İZMİR", "izmir"),
        ("DİYARBAKIR", "diyarbakır"),
        ("ÇÖĞÜŞ", "çöğüş"),
        ("HÂLÂ MİLLÎ", "hâlâ millî"),
        ("", ""),
    ],
)
def test_buyuk_kucuk(buyugu, kucugu):
    assert kucuk(buyugu) == kucuk(nfd(buyugu)) == kucugu
    assert buyuk(kucugu) == buyuk(nfd(kucugu)) == buyugu


def test_artik_nokta_temizlenir():
    bozuk = "İzmir".lower()  # i + U+0307
    assert len(bozuk) == 6
    assert kucuk(bozuk) == "izmir"
    assert buyuk(bozuk) == "İZMİR"


@pytest.mark.parametrize(
    "girdi, beklenen",
    [
        ("ığdır ve izmir", "Iğdır Ve İzmir"),
        ("KONYA'DA", "Konya'da"),
        ("istanbul’un ilçeleri", "İstanbul’un İlçeleri"),
        ("türk-islam", "Türk-İslam"),
        ("'ılgaz' (ilgaz)", "'Ilgaz' (İlgaz)"),
        ("saat 5'te", "Saat 5'te"),
        (nfd("İSTANBUL çarşısı"), "İstanbul Çarşısı"),
    ],
)
def test_baslik(girdi, beklenen):
    assert baslik(girdi) == beklenen


@pytest.mark.parametrize(
    "sirali",
    [
        list("abcçdefgğhıijklmnoöpqrsştuüvwxyz"),
        ["Can", "Cem", "Çan", "Dal"],
        ["ısı", "Isparta", "iğne", "İzmir"],
        ["kar", "kâr", "kara"],  # â ancak eşitlikte ayırt eder
        ["hala", "Hala", "hâlâ"],
        ["Ali Veli", "Ali-Can", "Ali2", "Alican"],
        ["", " ", "1", "10", "2", "a", "z", "я"],
        ["resim", "résim", "resin"],
    ],
)
def test_sirala(sirali):
    karisik = sirali[:]
    random.Random(1).shuffle(karisik)
    assert sirala(karisik) == sirali
    assert sirala(karisik, ters=True) == sirali[::-1]


def test_sirala_anahtar():
    kisiler = [{"ad": "Şule"}, {"ad": "Suat"}]
    assert sirala(iter(kisiler), anahtar=lambda k: k["ad"])[0]["ad"] == "Suat"
    assert siralama_anahtari(nfd("Çiğdem")) == siralama_anahtari("Çiğdem")


@pytest.mark.parametrize(
    "girdi, beklenen",
    [
        ("Iğdır'da Çığ: 3 İhbar!", "igdirda-cig-3-ihbar"),
        ("  Hâlâ -- ÖĞÜŞ  ", "hala-ogus"),
        (nfd("Şişli İğne"), "sisli-igne"),
        ("café", "cafe"),
        ("???", ""),
    ],
)
def test_slug(girdi, beklenen):
    assert slug(girdi) == beklenen


# belirtme, yonelme, bulunma, ayrilma, tamlayan, vasita
@pytest.mark.parametrize(
    "isim, ekler",
    [
        ("Konya", "yı ya da dan nın yla"),
        ("Ayşe", "yi ye de den nin yle"),
        ("Ali", "yi ye de den nin yle"),
        ("Ordu", "yu ya da dan nun yla"),
        ("Ürgüp", "ü e te ten ün le"),
        ("Bodrum", "u a da dan un la"),
        ("Iğdır", "ı a da dan ın la"),
        ("İzmir", "i e de den in le"),
        ("Gönül", "ü e de den ün le"),
        ("Hatay", "ı a da dan ın la"),
        ("Göksu", "yu ya da dan nun yla"),
        # Sert ünsüz: d -> t; yazıda yumuşama yok.
        ("Ahmet", "i e te ten in le"),
        ("Zonguldak", "ı a ta tan ın la"),
        ("Sinop", "u a ta tan un la"),
        ("Muş", "u a ta tan un la"),
        ("Maraş", "ı a ta tan ın la"),
        ("Haliç", "i e te ten in le"),
        ("Yusuf", "u a ta tan un la"),
        ("Fatih", "i e te ten in le"),
        ("Paris", "i e te ten in le"),
        # Uyum son kelimeye göre; büyük harf ve kısaltma okunuşu yazıya uyanlar.
        ("Mehmet Akif Ersoy", "u a da dan un la"),
        ("IĞDIR", "ı a da dan ın la"),
        ("ODTÜ", "yü ye de den nün yle"),
    ],
)
def test_ek(isim, ekler):
    for durum, beklenen in zip(DURUMLAR, ekler.split(), strict=True):
        assert ek(isim, durum) == ek(nfd(isim), durum) == f"{isim}'{beklenen}"


@pytest.mark.parametrize(
    "isim, ekler",
    [
        ("Kemal", "i e de den in le"),
        ("İclal", "i e de den in le"),
        ("Resul", "ü e de den ün le"),
    ],
)
def test_ek_ince(isim, ekler):
    assert [ek(isim, d, ince=True) for d in DURUMLAR] == [f"{isim}'{e}" for e in ekler.split()]


@pytest.mark.parametrize(
    "isim, ekler",
    [
        ("Kapalıçarşı", "nı na nda ndan nın yla"),
        ("İstanbul Üniversitesi", "ni ne nde nden nin yle"),
        ("Beyoğlu", "nu na nda ndan nun yla"),
        ("Van Gölü", "nü ne nde nden nün yle"),
    ],
)
def test_ek_iyelik(isim, ekler):
    assert [ek(isim, d, iyelik=True) for d in DURUMLAR] == [f"{isim}'{e}" for e in ekler.split()]


@pytest.mark.parametrize(
    "isim", ["", "  ", "TDK", "Ahmet B", "Windows 11", "Covid-19", "A.Ş.", "Москва"]
)
def test_ek_gecersiz_isim(isim):
    with pytest.raises(ValueError):
        ek(isim, "yonelme")


def test_ek_gecersiz_secenek():
    with pytest.raises(ValueError, match="bilinmeyen durum"):
        ek("Konya", "yönelme")
    with pytest.raises(ValueError, match="iyelik"):
        ek("Ankara", "yonelme", iyelik=True)


def test_readme_ornekleri(capsys):
    metin = (Path(__file__).parent.parent / "README.md").read_text(encoding="utf-8")
    kod = "\n".join(re.findall(r"```python\n(.*?)```", metin, re.S))
    beklenen = re.findall(r"^print\(.*\)\s+# (.*)$", kod, re.M)
    exec(kod, {})
    assert beklenen and capsys.readouterr().out.splitlines() == beklenen
