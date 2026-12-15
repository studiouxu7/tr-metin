import re
import unicodedata

# q, w, x Türk alfabesinde yoktur; Latin sırasındaki yerlerine konur.
ALFABE = "abcçdefgğhıijklmnoöpqrsştuüvwxyz"
SIRA = {harf: i for i, harf in enumerate(ALFABE)}

UNLULER = "aıoueiöü"
SERT = "fstkçşhpqx"  # fıstıkçı şahap; q = k, x = ks
DAR = {"a": "ı", "ı": "ı", "o": "u", "u": "u", "e": "i", "i": "i", "ö": "ü", "ü": "ü"}
INCE = str.maketrans("aıou", "eiöü")
DURUMLAR = ("belirtme", "yonelme", "bulunma", "ayrilma", "tamlayan", "vasita")


def _nfc(s):
    # "İ".lower() gibi işlemlerden kalan i + U+0307 çiftini de düzeltir.
    return unicodedata.normalize("NFC", s).replace("i̇", "i")


def _taban(harf):
    """Alfabede olmayan aksanlı harfi yalın hâline indirir: â -> a, é -> e."""
    return harf if harf in SIRA else unicodedata.normalize("NFD", harf)[0]


def kucuk(s: str) -> str:
    """Küçük harfe çevirir: I -> ı, İ -> i."""
    return _nfc(s).replace("I", "ı").replace("İ", "i").lower()


def buyuk(s: str) -> str:
    """Büyük harfe çevirir: i -> İ, ı -> I."""
    return _nfc(s).replace("i", "İ").upper()


def baslik(s: str) -> str:
    """Her kelimenin ilk harfini büyütür, kalanını küçültür; kesmeden sonrası küçük kalır."""
    return re.sub(
        r"\w[\w'’̀-ͯ]*",
        lambda m: buyuk(m[0][0]) + kucuk(m[0][1:]),
        _nfc(s),
    )


def siralama_anahtari(s: str) -> tuple:
    """sorted(key=...) için anahtar.

    Boşluk < noktalama < rakam < harf < diğer alfabeler. Eşitlikte önce
    aksansız (hala < hâlâ), sonra küçük harfli yazım gelir.
    """
    metin = kucuk(s)
    birincil = []
    for harf in metin:
        taban = _taban(harf)
        if harf.isspace():
            birincil.append((0, 0))
        elif taban in SIRA:
            birincil.append((3, SIRA[taban]))
        elif harf.isdecimal():
            birincil.append((2, int(harf)))
        elif harf.isalpha():
            birincil.append((4, ord(harf)))
        elif not unicodedata.combining(harf):
            birincil.append((1, ord(harf)))
    return birincil, metin, [harf.isupper() for harf in _nfc(s)]


def sirala(iterable, anahtar=None, ters: bool = False) -> list:
    """Türk alfabesine göre sıralı yeni liste. anahtar, öğeden metin döndüren işlevdir."""
    return sorted(
        iterable,
        key=lambda oge: siralama_anahtari(anahtar(oge) if anahtar else oge),
        reverse=ters,
    )


def slug(s: str) -> str:
    """ASCII URL parçası. Kesme işareti silinir, harf ve rakam dışındakiler tire olur."""
    metin = re.sub("['’]", "", kucuk(s)).replace("ı", "i")
    metin = unicodedata.normalize("NFKD", metin).lower()
    metin = "".join(harf for harf in metin if not unicodedata.combining(harf))
    return re.sub("[^a-z0-9]+", "-", metin).strip("-")


def ek(isim: str, durum: str, *, ince: bool = False, iyelik: bool = False) -> str:
    """Özel ada kesme işaretiyle durum eki getirir: Konya -> Konya'da.

    durum: belirtme (-ı), yonelme (-a), bulunma (-da), ayrilma (-dan),
           tamlayan (-ın), vasita (-la).
    ince: son ünlüsü kalın olduğu hâlde ince ek alan adlar (Kemal'e, İclal'e).
    iyelik: üçüncü kişi iyelik ekiyle biten adlar (Kapalıçarşı'na, Van Gölü'nde).

    İki istisna da tahmin edilmez, çağıran belirtir. Okunuşu yazıdan
    çıkarılamayan girdilerde (ünlüsüz ad, rakam veya noktalamayla biten ad)
    ValueError verir.
    """
    if durum not in DURUMLAR:
        raise ValueError(f"bilinmeyen durum: {durum!r}; seçenekler: {', '.join(DURUMLAR)}")
    isim = _nfc(isim).strip()
    if not isim:
        raise ValueError("isim boş")
    son_kelime = re.search(r"[^\W\d_]+$", isim)
    if not son_kelime:
        raise ValueError(f"isim harfle bitmeli: {isim!r}")
    harfler = [_taban(harf) for harf in kucuk(son_kelime[0])]
    son = harfler[-1]
    if son not in SIRA:
        raise ValueError(f"isim Latin harfiyle bitmeli: {isim!r}")
    unluler = [harf for harf in harfler if harf in UNLULER]
    if not unluler:
        raise ValueError(f"son kelimede ünlü yok, okunuşu bilinemez: {isim!r}")
    if iyelik and son not in "ıiuü":
        raise ValueError(f"iyelik ekli ad ı, i, u, ü ile biter: {isim!r}")

    unlu = unluler[-1].translate(INCE) if ince else unluler[-1]
    genis = "a" if unlu in "aıou" else "e"
    dar = DAR[unlu]
    unluyle = son in UNLULER
    y = "y" if unluyle else ""
    n = "n" if iyelik else ""
    d = "t" if son in SERT else "d"
    return isim + "'" + {
        "belirtme": (n or y) + dar,
        "yonelme": (n or y) + genis,
        "bulunma": n + d + genis,
        "ayrilma": n + d + genis + "n",
        "tamlayan": ("n" if unluyle else "") + dar + "n",
        "vasita": y + "l" + genis,
    }[durum]
