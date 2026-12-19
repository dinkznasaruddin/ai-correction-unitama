# Koreksi Bahasa Artikel Ilmiah (Rule-Based vs LLM)

Proyek tugas mata kuliah **AI Language Autocorrection** (Magister Ilmu Komputer UNITAMA, Topik 5): membandingkan pendekatan **Rule-Based** dan **LLM (Gemini)** untuk koreksi bahasa pada kalimat artikel ilmiah mahasiswa berbahasa Indonesia.

## Ringkasan
- **Masalah:** kesalahan ejaan/tata bahasa pada kalimat artikel ilmiah (kata tidak baku, imbuhan *di-* terpisah, tanda baca/spasi, kapitalisasi, kata mubazir, salah ketik).
- **Dataset:** 1.500 pasangan kalimat salah–benar (sintetis terkontrol, 7 tipe kesalahan + 5% kalimat benar), split 80/10/10.
- **Baseline:** Rule-Based (kamus PUEBI/KBBI + regex).
- **LLM:** Gemini `gemini-flash-lite-latest` (0-shot & 5-shot, temperature 0) via Gemini API.
- **Metrik:** Accuracy, Precision, Recall, F1, F0.5, CER, WER, waktu eksekusi.

## Hasil (data uji, n=150)
| Sistem | Acc | P | R | F1 | F0.5 | CER | WER | ms/kal |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Tanpa koreksi | 0.047 | 0.000 | 0.000 | 0.000 | 0.000 | 0.0204 | 0.1332 | ~0 |
| Rule-Based | 0.453 | 0.935 | 0.598 | 0.729 | 0.840 | 0.0073 | 0.0476 | 0.07 |
| Gemini 0-shot | 0.780 | 0.899 | 0.851 | 0.874 | 0.889 | 0.0071 | 0.0285 | 10387 |
| Gemini 5-shot | 0.747 | 0.905 | 0.826 | 0.863 | 0.888 | 0.0146 | 0.0386 | 11231 |

## Struktur
```text
.
├── src/
│   ├── build_dataset.py   # generator dataset (seed 42)
│   ├── rulebased.py       # baseline rule-based
│   ├── llm_corrector.py   # koreksi LLM (Gemini/OpenAI)
│   ├── metrics.py         # metrik evaluasi
│   ├── run_experiment.py  # runner eksperimen
│   └── prototype.py       # prototipe CLI
├── data/                  # dataset (CSV/JSON) - di-ignore dari git
├── results/               # hasil eksperimen & grafik
└── Koreksi_Artikel_Ilmiah_RuleBased_vs_Gemini.ipynb
```

## Menjalankan
```bash
# 1) (opsional) bangun ulang dataset
python3 src/build_dataset.py --n 1500 --seed 42 --out data

# 2) baseline rule-based
cd src
python3 run_experiment.py --data ../data/dataset_koreksi_artikel_ilmiah.csv --split test --out ../results

# 3) LLM Gemini (set GEMINI_KEY di .env atau environment)
python3 run_experiment.py --data ../data/dataset_koreksi_artikel_ilmiah.csv --split test --out ../results --gpt --model gemini-flash-lite-latest --shots 0 5

# 4) prototipe
python3 prototype.py "hasil analisa menunjukkan bahwa resiko di lakukan dengan prosentase tinggi ." --engine rule
```

## Catatan
- File `.env`, dataset CSV, PDF/DOCX/MD draf (selain README ini) di-ignore sesuai kebutuhan pengumpulan.
- Eksperimen LLM memakai Gemini free tier; kode juga mendukung OpenAI (`OPENAI_API_KEY` + model `gpt-4o-mini`).
