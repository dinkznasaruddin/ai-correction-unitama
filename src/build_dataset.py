"""Pembangunan dataset sintetis koreksi bahasa artikel ilmiah mahasiswa (Bahasa Indonesia).
Metode: (1) menyusun kalimat BENAR bergaya artikel ilmiah dari templat + slot,
        (2) menyuntikkan kesalahan (error injection) dengan anotasi tipe kesalahan,
        (3) pembagian 80/10/10 per kalimat unik (tanpa duplikasi & tanpa kebocoran).
Jalankan: python build_dataset.py --n 1500 --seed 42 --out ../data
"""
import random, re, json, csv, argparse, os

# ---------- 1. Slot ----------
S = ["Penelitian ini", "Studi ini", "Kajian ini", "Artikel ini", "Penelitian tersebut"]
G = ["bertujuan untuk menganalisis", "bertujuan untuk mengevaluasi", "bertujuan untuk mengidentifikasi",
     "bertujuan untuk mengukur", "bertujuan untuk mendeskripsikan", "bertujuan untuk mengkaji"]
TOP = ["pengaruh motivasi belajar terhadap prestasi akademik mahasiswa",
 "efektivitas model pembelajaran daring pada mahasiswa semester awal",
 "penerapan sistem informasi akademik di perguruan tinggi",
 "kualitas layanan perpustakaan digital bagi mahasiswa",
 "risiko keamanan data pada aplikasi perbankan seluler",
 "aktivitas fisik terhadap tingkat kebugaran remaja",
 "persepsi mahasiswa terhadap kurikulum merdeka belajar",
 "kinerja algoritma klasifikasi pada data teks berbahasa Indonesia",
 "penggunaan media sosial terhadap kebiasaan membaca mahasiswa",
 "dampak kebijakan zonasi terhadap pemerataan pendidikan di Indonesia",
 "praktik manajemen waktu pada mahasiswa tingkat akhir",
 "produktivitas kerja pegawai pada instansi pemerintah daerah",
 "kualitas air sumur warga di wilayah pesisir Makassar",
 "teknik pengolahan citra untuk deteksi penyakit daun padi",
 "kepuasan pengguna terhadap sistem layanan administrasi kampus",
 "hubungan antara kecemasan dan hasil belajar matematika",
 "efektivitas pelatihan literasi digital bagi guru sekolah dasar",
 "risiko kesehatan akibat paparan layar pada anak usia sekolah",
 "frekuensi penggunaan aplikasi pembelajaran oleh siswa sekolah menengah",
 "kesiapan perguruan tinggi dalam menerapkan sistem pembelajaran hibrida",
 "objek wisata bahari dalam peningkatan pendapatan asli daerah",
 "strategi pemasaran digital pada usaha mikro, kecil, dan menengah",
 "kemampuan berpikir kritis mahasiswa dalam menulis karya ilmiah",
 "akurasi model prediksi curah hujan di Sulawesi Selatan",
 "manajemen risiko proyek pembangunan infrastruktur desa",
 "efisiensi penggunaan energi pada gedung perkuliahan",
 "kompetensi lulusan program studi ilmu komputer di dunia kerja",
 "praktik penjaminan mutu internal pada program pascasarjana",
 "pola konsumsi pangan lokal pada keluarga petani",
 "pemanfaatan kecerdasan buatan dalam layanan konsultasi akademik"]
METH = ["metode kuantitatif dengan pendekatan survei", "metode kualitatif dengan teknik wawancara mendalam",
 "metode eksperimen dengan desain kuasi", "metode studi pustaka secara sistematis",
 "pendekatan campuran secara sekuensial", "teknik observasi partisipatif", "metode deskriptif kuantitatif",
 "pendekatan studi kasus kualitatif"]
INSTR = ["kuesioner tertutup", "wawancara terstruktur", "lembar observasi", "tes prestasi belajar", "dokumentasi arsip",
 "kuesioner daring", "catatan lapangan"]
STAT = ["analisis regresi linear berganda", "uji t dua sampel independen", "analisis deskriptif persentase",
 "analisis varians satu arah", "analisis tematik", "uji korelasi Pearson", "analisis faktor konfirmatori"]
V = ["motivasi belajar", "kualitas pelayanan", "aktivitas fisik", "penggunaan teknologi", "kemampuan literasi",
 "manajemen waktu", "lingkungan belajar", "dukungan keluarga", "efektivitas pembelajaran", "frekuensi interaksi daring"]
O = ["prestasi akademik", "kepuasan pengguna", "tingkat kebugaran", "produktivitas kerja", "kesehatan mental",
 "kemampuan berpikir kritis", "efisiensi kerja", "hasil belajar"]
PLACE = ["Makassar", "Sulawesi Selatan", "Universitas Tadulako", "Kota Parepare", "Kabupaten Gowa", "Indonesia",
 "Kota Bandung", "Provinsi Jawa Timur", "Universitas Negeri Makassar", "Kabupaten Maros"]
SAMPLING = ["purposive sampling", "simple random sampling", "stratified random sampling", "cluster sampling", "snowball sampling"]
THEORY = ["belajar konstruktivistik", "perilaku terencana", "penerimaan teknologi", "kognitif sosial", "motivasi berprestasi", "difusi inovasi"]
TECH = ["aplikasi pembelajaran daring", "media sosial", "perpustakaan digital", "sistem informasi akademik", "perangkat lunak statistik"]
INST = ["skala kecemasan", "kuesioner motivasi", "instrumen literasi digital", "skala kepuasan", "angket efikasi diri"]
LIM = ["jumlah responden terbatas", "data tidak dapat dikumpulkan secara langsung", "cakupan wilayah penelitian menjadi sempit", "waktu pengolahan data menjadi singkat"]
def sample(r):
    return f"{r.choice([30,45,60,85,100,120,150,200,250,300,400])} {r.choice(['mahasiswa program studi teknik informatika','responden dari tiga perguruan tinggi negeri','siswa sekolah menengah atas','dosen dan tenaga kependidikan','pengguna aplikasi seluler','pasien rawat jalan di rumah sakit daerah','guru sekolah dasar','alumni program magister'])}"

TEMPLATES = [
 lambda r: f"{r.choice(S)} {r.choice(G)} {r.choice(TOP)}.",
 lambda r: f"{r.choice(S)} {r.choice(G)} {r.choice(TOP)} dengan menggunakan {r.choice(METH)}.",
 lambda r: f"Data penelitian dikumpulkan melalui {r.choice(INSTR)} dari {sample(r)}.",
 lambda r: f"Data yang diperoleh kemudian dianalisis menggunakan {r.choice(STAT)}.",
 lambda r: f"Hasil penelitian menunjukkan bahwa {r.choice(V)} berpengaruh positif terhadap {r.choice(O)}.",
 lambda r: f"Hasil penelitian menunjukkan bahwa {r.choice(V)} memengaruhi {r.choice(O)} secara signifikan.",
 lambda r: f"Berdasarkan hasil analisis, {r.choice(V)} memengaruhi {r.choice(O)} sebesar {r.randint(12,88)} persen.",
 lambda r: f"Selain itu, {r.choice(V)} juga dapat meningkatkan {r.choice(O)} apabila diterapkan secara konsisten.",
 lambda r: f"Oleh karena itu, perlu dilakukan penelitian lanjutan yang melibatkan {sample(r)}.",
 lambda r: f"Variabel {r.choice(V)} diukur dengan menggunakan skala Likert lima poin.",
 lambda r: f"Di antara berbagai faktor yang diteliti, {r.choice(V)} menjadi faktor yang paling dominan terhadap {r.choice(O)}.",
 lambda r: f"Penelitian ini dilaksanakan di {r.choice(PLACE)} pada tahun {r.randint(2019,2025)}.",
 lambda r: f"Teori {r.choice(THEORY)} digunakan sebagai landasan untuk menjelaskan {r.choice(O)}.",
 lambda r: f"Pengambilan sampel dilakukan dengan teknik {r.choice(SAMPLING)} di {r.choice(PLACE)}.",
 lambda r: f"Penelitian terdahulu menunjukkan bahwa {r.choice(V)} merupakan salah satu penentu {r.choice(O)}.",
 lambda r: f"Perubahan kebijakan di {r.choice(PLACE)} mengubah cara dosen dalam mengelola {r.choice(TOP)}.",
 lambda r: f"Instrumen {r.choice(INST)} diterjemahkan ke dalam bahasa Indonesia oleh {r.choice(['dua','tiga'])} penerjemah bersertifikat.",
 lambda r: f"Hasil uji validitas menunjukkan bahwa seluruh butir pernyataan dinyatakan valid dengan koefisien {r.uniform(0.31,0.95):.2f}.",
 lambda r: f"Simpulan penelitian ini adalah bahwa {r.choice(V)} merupakan faktor penting bagi {r.choice(O)}.",
 lambda r: f"Peneliti memberikan izin kepada {sample(r)} untuk mengundurkan diri kapan saja selama pengambilan data.",
 lambda r: f"Frekuensi penggunaan {r.choice(TECH)} oleh {sample(r)} tergolong tinggi.",
 lambda r: f"Kendala utama dalam penelitian ini adalah keterbatasan waktu sehingga {r.choice(LIM)}.",
 lambda r: f"Hipotesis penelitian menyatakan bahwa {r.choice(V)} berhubungan dengan {r.choice(O)}.",
 lambda r: f"Peneliti menggunakan {r.choice(TECH)} agar proses pengumpulan data berjalan lebih efektif.",
 lambda r: f"Objek penelitian ini adalah {sample(r)} yang dipilih berdasarkan kriteria tertentu.",
 lambda r: f"Hasil analisis menunjukkan persentase {r.choice(O)} meningkat sebesar {r.randint(5,60)} persen setelah perlakuan diberikan.",
 lambda r: f"Kuesioner disebarkan secara daring kepada {sample(r)} selama {r.randint(2,8)} minggu.",
 lambda r: f"Seluruh responden mengisi instrumen {r.choice(['penelitian','survei'])} di dalam ruang kelas yang telah disiapkan oleh peneliti.",
 lambda r: f"Di samping itu, {r.choice(V)} turut menentukan {r.choice(O)} pada {sample(r)}.",
 lambda r: f"Pembahasan hasil penelitian diarahkan ke dalam tiga aspek utama, yaitu {r.choice(V)}, {r.choice(O)}, dan {r.choice(TECH)}.",
 lambda r: f"Sistem {r.choice(TECH)} dikembangkan untuk mendukung {r.choice(O)} di {r.choice(PLACE)}.",
]

# ---------- 2. Kamus kesalahan (baku -> tidak baku) untuk injeksi ----------
LEX = {"analisis":"analisa","risiko":"resiko","aktivitas":"aktifitas","kualitas":"kwalitas","kualitatif":"kwalitatif",
 "kuantitatif":"kwantitatif","efektivitas":"efektifitas","produktivitas":"produktifitas","praktik":"praktek",
 "teknik":"tehnik","objek":"obyek","sistem":"sistim","sistematis":"sistimatis","persentase":"prosentase",
 "frekuensi":"frekwensi","izin":"ijin","manajemen":"managemen","variabel":"variable","instrumen":"instrument",
 "hipotesis":"hipotesa","efisiensi":"effisiensi","kuesioner":"quesioner","mengubah":"merubah","memengaruhi":"mempengaruhi",
 "diterjemahkan":"diterjemahkan","simpulan":"kesimpulan","efektif":"efektip","apotek":"apotik","standar":"standard","karier":"karir"}
LEX = {k:v for k,v in LEX.items() if k!=v and k!="simpulan"}   # simpulan->kesimpulan bukan kesalahan nyata
DI_VERB = ["dilakukan","dikumpulkan","diperoleh","dianalisis","dinyatakan","dipilih","dikembangkan","diukur","diberikan",
           "digunakan","diterapkan","disebarkan","dikelola","diteliti","dijelaskan","diterjemahkan"]
ATTACH = [("di dalam","didalam"),("Di antara","Diantara"),("Di samping","Disamping"),("ke dalam","kedalam")]
PROPER = ["Indonesia","Makassar","Sulawesi Selatan","Universitas Tadulako","Universitas Negeri Makassar","Gowa","Maros","Parepare","Bandung","Jawa Timur","Likert","Pearson"]

def typo(word, r):
    i = r.randrange(1, len(word)-1)
    k = r.choice(["del","dup","swap","sub"])
    if k=="del": return word[:i]+word[i+1:]
    if k=="dup": return word[:i]+word[i]+word[i:]
    if k=="swap" and word[i]!=word[i+1]: return word[:i]+word[i+1]+word[i]+word[i+2:]
    return word[:i]+r.choice("aiueonrstl")+word[i+1:]

def inj_lex(s, r):
    cands = [k for k in LEX if re.search(rf"\b{k}\b", s)]
    if not cands: return None
    k = r.choice(cands); return re.sub(rf"\b{k}\b", LEX[k], s, count=1), "leksikal_tidak_baku"
def inj_di(s, r):
    cands = [w for w in DI_VERB if re.search(rf"\b{w}\b", s)]
    if not cands: return None
    w = r.choice(cands); return re.sub(rf"\b{w}\b", "di "+w[2:], s, count=1), "imbuhan_di_dipisah"
def inj_attach(s, r):
    cands = [p for p in ATTACH if p[0] in s]
    if not cands: return None
    a,b = r.choice(cands); return s.replace(a,b,1), "preposisi_digabung"
def inj_redund(s, r):
    opts=[]
    if " merupakan " in s: opts.append((" merupakan "," adalah merupakan "))
    if " agar " in s: opts.append((" agar "," agar supaya "))
    if " berdasarkan " in s: opts.append((" berdasarkan "," berdasarkan pada "))
    if not opts: return None
    a,b = r.choice(opts); return s.replace(a,b,1), "kata_mubazir"
def inj_punct(s, r):
    k = r.choice(["spasi_sebelum","tanpa_spasi","ganda"])
    if k=="spasi_sebelum" and s.endswith("."): return s[:-1]+" .", "tanda_baca_spasi"
    if k=="tanpa_spasi" and ", " in s: return s.replace(", ",",",1), "tanda_baca_spasi"
    if k=="ganda":
        w = s.split(" "); 
        if len(w)>3: i=r.randrange(1,len(w)-1); w[i]=w[i]+" "; return " ".join(w), "tanda_baca_spasi"
    return None
def inj_case(s, r):
    ps = [p for p in PROPER if p in s]
    if ps and r.random()<0.6:
        p = r.choice(ps); return s.replace(p, p.lower(),1), "kapitalisasi"
    return s[0].lower()+s[1:], "kapitalisasi"
def inj_typo(s, r, protected):
    ws = [w for w in re.findall(r"[A-Za-z]{7,}", s) if w in protected and w not in LEX and not w[0].isupper()]
    if not ws: return None
    w = r.choice(ws); t = typo(w, r)
    if t==w: return None
    return s.replace(w,t,1), "salah_ketik"
INJ = [inj_lex, inj_di, inj_attach, inj_redund, inj_punct, inj_case]

def corrupt(clean, r):
    protected = set(re.findall(r"[A-Za-z]+", clean))
    s, tags = clean, []
    k = r.choices([1,2,3],[0.45,0.40,0.15])[0]
    pool = INJ+[lambda s,r: inj_typo(s,r,protected)]*1
    for f in r.sample(pool, len(pool)):
        if len(tags)>=k: break
        out = f(s, r)
        if out and out[1] not in tags and out[0]!=s: s, t = out; tags.append(t)
    return (s, tags) if s!=clean else (None, [])

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--n",type=int,default=1500); ap.add_argument("--seed",type=int,default=42)
    ap.add_argument("--out",default="../data"); a = ap.parse_args()
    r = random.Random(a.seed); rows, seen_c, seen_s = [], set(), set()
    n_clean = int(a.n*0.05)
    while len(rows) < a.n:
        clean = r.choice(TEMPLATES)(r)
        if clean in seen_c: continue
        if len(rows) < n_clean:                       # kalimat sudah benar (uji over-correction)
            src, tags = clean, ["tanpa_kesalahan"]
        else:
            src, tags = corrupt(clean, r)
            if src is None or src in seen_s: continue
        seen_c.add(clean); seen_s.add(src); rows.append({"source":src,"target":clean,"error_types":"|".join(tags),"n_errors":0 if tags==["tanpa_kesalahan"] else len(tags)})
    r.shuffle(rows)
    n = len(rows); ntr, nva = int(.8*n), int(.1*n)
    for i,row in enumerate(rows):
        row["id"] = f"K{i+1:04d}"; row["split"] = "train" if i<ntr else "val" if i<ntr+nva else "test"
    os.makedirs(a.out, exist_ok=True)
    cols = ["id","source","target","error_types","n_errors","split"]
    with open(f"{a.out}/dataset_koreksi_artikel_ilmiah.csv","w",newline="",encoding="utf-8") as f:
        w = csv.DictWriter(f, cols); w.writeheader(); w.writerows([{c:x[c] for c in cols} for x in rows])
    json.dump([{c:x[c] for c in cols} for x in rows], open(f"{a.out}/dataset_koreksi_artikel_ilmiah.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
    # lembar validasi manual (100 sampel acak) untuk anotator manusia
    vs = r.sample(rows, 100)
    with open(f"{a.out}/lembar_validasi_manual.csv","w",newline="",encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["id","source","target","target_benar(Y/N)","catatan_anotator"])
        for x in vs: w.writerow([x["id"],x["source"],x["target"],"",""])
    print("OK", n, {s:sum(1 for x in rows if x['split']==s) for s in ('train','val','test')})
if __name__=="__main__": main()
