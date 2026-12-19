"""Baseline Rule-Based: koreksi ejaan/tata bahasa baku Bahasa Indonesia (acuan PUEBI/EYD V & KBBI).
Aturan ditulis dari pengetahuan umum kesalahan lazim, TIDAK dituning pada data uji.
Sengaja tidak mencakup seluruh bentuk tidak baku di dataset (mencerminkan keterbatasan kamus aturan)."""
import re

LEXICON = {  # tidak baku -> baku
 "analisa":"analisis","resiko":"risiko","aktifitas":"aktivitas","kwalitas":"kualitas","efektifitas":"efektivitas",
 "praktek":"praktik","tehnik":"teknik","obyek":"objek","sistim":"sistem","prosentase":"persentase","ijin":"izin",
 "nasehat":"nasihat","managemen":"manajemen","merubah":"mengubah","mempengaruhi":"memengaruhi",
 "menterjemahkan":"menerjemahkan","mengkonsumsi":"mengonsumsi","variable":"variabel","instrument":"instrumen",
 "hipotesa":"hipotesis","silahkan":"silakan","analisanya":"analisisnya","resikonya":"risikonya",
}
DI_STEMS = ("lakukan kumpulkan peroleh analisis nyatakan pilih kembangkan ukur berikan gunakan terapkan sebarkan kelola "
            "teliti jelaskan bandingkan uji laksanakan simpulkan sajikan tentukan olah tulis buat").split()
PREP = {"didalam":"di dalam","diantara":"di antara","disamping":"di samping","kedalam":"ke dalam","diatas":"di atas",
        "dibawah":"di bawah","disekitar":"di sekitar","dimana":"di mana"}
REDUND = [("adalah merupakan","merupakan"),("agar supaya","agar"),("berdasarkan pada","berdasarkan"),
          ("mengenai tentang","mengenai"),("demi untuk","untuk")]
PROPER = ["indonesia","makassar","sulawesi","inggris","jawa","universitas"]

def _case(src, dst):
    return dst.capitalize() if src[:1].isupper() else dst

def correct(text: str) -> str:
    s = text
    # 1. kamus kata tidak baku (urut terpanjang dulu)
    for k in sorted(LEXICON, key=len, reverse=True):
        s = re.sub(rf"\b{k}\b", lambda m: _case(m.group(0), LEXICON[k]), s, flags=re.I)
    # 2. awalan di- yang dipisah
    s = re.sub(rf"\bdi (?=({'|'.join(DI_STEMS)})\w*\b)", "di", s)
    # 3. preposisi yang digabung
    for k,v in PREP.items(): s = re.sub(rf"\b{k}\b", v, s)
    # 4. kata mubazir
    for a,b in REDUND: s = re.sub(rf"\b{a}\b", b, s)
    # 5. spasi & tanda baca
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    s = re.sub(r"([,;:])(?=[A-Za-z])", r"\1 ", s)
    s = re.sub(r" {2,}", " ", s).strip()
    # 6. kapitalisasi awal kalimat & nama diri
    s = re.sub(r"(^|[.!?]\s+)([a-z])", lambda m: m.group(1)+m.group(2).upper(), s)
    for p in PROPER: s = re.sub(rf"\b{p}\b", p.capitalize(), s)
    return s
