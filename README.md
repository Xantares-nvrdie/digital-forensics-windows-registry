# DF04 · Windows Registry Forensics Menggunakan Reference Dataset

Evaluasi ketepatan dua parser Windows Registry, **regipy 6.5.0** dan **python-registry 1.3.1**, terhadap ground truth dataset referensi **NIST CFReDS cfreds-2017-winreg** (User-Generated Reference Data). Penelitian ini adalah Tugas Kelompok 4, Riset Forensik Digital 26/27, Program Studi Ilmu Komputer, Universitas Pendidikan Indonesia.

**Kelompok:** Bintang Fajar Putra Pamungkas (2405073), Shidqi Rasyad Firjatulah (2408156)

## Research questions

1. **RQ1.** Seberapa tepat dua parser mengekstrak key, value, dan timestamp dari reference Registry hive?
2. **RQ2.** Jenis artifact apa yang paling sering tidak konsisten?
3. **RQ3.** Bagaimana hive yang corrupted atau manipulated memengaruhi hasil parsing?

## Hasil utama

Hasil terhadap 62 artifact test point dari 11 hive, dengan ground truth v2 (lihat [Ground truth](#ground-truth-v1-dan-v2)):

| Parser | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| python-registry 1.3.1 | 43 | 2 | 1 | 16 | 0,956 | 0,977 | 0,966 |
| regipy 6.5.0 | 41 | 5 | 3 | 13 | 0,891 | 0,932 | 0,911 |

- **Kesepakatan antar-parser:** kedua parser memberi kelas yang sama pada 57/62 artifact.
- **Timestamp:** pada 2.735 key yang ditemukan kedua parser, timestamp keduanya berbeda paling banyak 1 µs.
- **REG_DWORD_BIG_ENDIAN salah dibaca kedua parser:** regipy menghasilkan `""` dan python-registry menghasilkan `83886080`, padahal nilai yang benar `4`.
- **Nama key non-ASCII:** regipy mengubah karakter seperti `¡` menjadi U+FFFD, sehingga key tidak ditemukan saat dicari berdasarkan nama.
- **Hive corrupted:** kedua parser crash pada kedua hive dan tidak menghasilkan data parsial.
- **Root pointer dialihkan (`[mr]-01.(1)`):** regipy tetap menampilkan tree asli (543 key), sedangkan python-registry hanya menampilkan 1 key.
- **Reproducibility:** 54/54 run yang berhasil menghasilkan output identik byte per byte, dan 12 run yang gagal gagal dengan exception yang sama di setiap replikasi.

Hasil ini hanya berlaku untuk hive, artifact, dan versi tool yang diuji.

## Struktur repositori

```
DF04_Kelompok4/
├── 00_README/            Desain eksperimen, preregistration, versi tool, script parser B
├── 01_BASELINE/          Arsip & hive NIST asli (read-only; SHA-256 di 02_GROUND_TRUTH)
├── 02_GROUND_TRUTH/      Ground truth v1/v2, dokumen NIST, manifest, chain of custody
├── 03_WORKING_COPY/      Salinan kerja (tidak di-commit; dibuat ulang dari 01_BASELINE)
├── 04_REGIPY_OUTPUT/     Output JSON regipy: run awal (root) + replikasi R1, R2, R3
├── 05_PYREG_OUTPUT/      Output JSON python-registry: run awal (root) + R1, R2, R3
├── 06_RAW_RESULTS/       Log run, traceback, run log replikasi, hash output JSON
├── 07_ANALYSIS/          Script evaluasi, hasil CSV (v1 dan *_v2), figure
├── 08_SCREENSHOTS/       Screenshot parse-header, dump, crash, dan dataset
└── 09_REPORT/            Laporan amandemen ground truth (PDF) dan script pembuatnya
```

| File penting | Isi |
|---|---|
| `00_README/EXPERIMENTAL_DESIGN.md` | Matriks eksperimen, data dictionary, aturan klasifikasi (preregistration) |
| `00_README/dump_pyregistry.py` | Traversal rekursif python-registry ke JSON |
| `02_GROUND_TRUTH/registry_expected_v2.csv` | Ground truth yang dipakai untuk hasil utama |
| `02_GROUND_TRUTH/GROUND_TRUTH_AMENDMENT.md` | Alasan dan daftar perubahan ground truth v1 ke v2 |
| `02_GROUND_TRUTH/chain_of_custody.csv` | Log penanganan bukti (ada versi Markdown-nya) |
| `07_ANALYSIS/registry_item_results_v2.csv` | Hasil item-level: 62 artifact × 2 parser |
| `07_ANALYSIS/confusion_counts_v2.csv` | TP/FP/FN/TN, precision, recall, F1 per parser dan kategori |
| `07_ANALYSIS/figures_v2/` | Figure untuk hasil v2 |
| `06_RAW_RESULTS/replication_run_log.csv` | 66 run: hash input, runtime, status, error |

Output di root `04_REGIPY_OUTPUT/` dan `05_PYREG_OUTPUT/` adalah ekstraksi awal (Minggu 4) dan menjadi input `evaluate_artifacts.py`. Folder `R1`–`R3` berisi replikasi yang isinya identik dengan ekstraksi awal.

## Dataset dan etika

- **Sumber data:** [NIST CFReDS cfreds-2017-winreg](https://cfreds-archive.nist.gov/winreg/cfreds-2017-winreg/cfreds-2017-winreg.html), yaitu arsip `ugrd-nr`, `ugrd-nrd`, `ugrd-cr`, dan `ugrd-mr` beserta dokumen teknis v1.10. Dataset ini dibuat untuk pengujian tool dan tidak berisi data pribadi.
- **Baseline:** `01_BASELINE/` tidak pernah diubah. Semua pemrosesan dilakukan di `03_WORKING_COPY/`.
- **File yang tidak di-commit:** satu hive baseline (`[nr]-03-3_v13.hive`, 100 MB) melebihi batas GitHub. File ini tidak termasuk matriks eksperimen dan bisa diambil dari arsip `cfreds-2017-winreg_ugrd-nr.7z`.

## Setup

Kebutuhan: Python 3.13, macOS/Linux (atau WSL).

```bash
git clone https://github.com/Xantares-nvrdie/digital-forensics-windows-registry.git
cd digital-forensics-windows-registry
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# buat working copy dari baseline
mkdir -p 03_WORKING_COPY && cp -a 01_BASELINE/ugrd-* 03_WORKING_COPY/
```

Verifikasi hash working copy terhadap manifest baseline. Path di manifest dicatat sebagai `ugrd-xx/ugrd-xx/...`, sehingga perlu disesuaikan dengan sed:

```bash
sed -E 's#(ugrd-(nr|nrd|cr|mr))/ugrd-(nr|nrd|cr|mr)/#\1/#; s#  01_BASELINE/#  03_WORKING_COPY/#' \
  02_GROUND_TRUTH/baseline_sha256.txt | grep '03_WORKING_COPY/ugrd-' | shasum -a 256 -c --quiet
```

Jika file 100 MB `[nr]-03-3_v13.hive` tidak ada, perintah ini akan melaporkan satu file yang gagal dibaca. File itu tidak dipakai dalam eksperimen.

## Replikasi

**Satu eksperimen representatif** (satu hive, kedua parser):

```bash
H="03_WORKING_COPY/ugrd-nr/[nr]-01-1_possible-data-types_v15/[nr]-01-1_v15.hive"
regipy-dump "$H" -o /tmp/nr01_regipy.json
python 00_README/dump_pyregistry.py "$H" /tmp/nr01_pyregistry.json
```

**Evaluasi dan figure.** Perintah berikut memakai output parser yang sudah ada di repo:

```bash
python 02_GROUND_TRUTH/build_registry_expected_v2.py   # ground truth v2 dari dokumen NIST
python 07_ANALYSIS/run_v2_pipeline.py                  # evaluasi v2 + 07_ANALYSIS/figures_v2/
```

Output yang diharapkan: F1 python-registry `0.9663` dan regipy `0.9111` di `07_ANALYSIS/confusion_counts_v2.csv`.

**Pipeline lengkap**, sesuai urutan modul:

| Langkah | Perintah | Output |
|---|---|---|
| 5 · Evaluasi v1 | `python 07_ANALYSIS/evaluate_artifacts.py` | `registry_item_results.csv`, `tool_disagreement.csv` |
| 6 · Confusion v1 | `python 07_ANALYSIS/compute_confusion.py` | `confusion_counts.csv`, `unsupported_error_cases.csv` |
| 7 · Replikasi | `python 07_ANALYSIS/run_replications.py` | `R1`–`R3`, `replication_run_log.csv` |
| 7 · Reproducibility | `python 07_ANALYSIS/analyze_reproducibility.py` | `output_json_sha256.txt`, `reproducibility_summary.csv` |
| 8 · Analisis v1 | `python 07_ANALYSIS/generate_step8_analysis.py` | `f1_per_category.csv`, `disagreement_matrix.csv`, failure cases |
| Figure v1 | `python 07_ANALYSIS/generate_figures.py` | `07_ANALYSIS/figures/` |
| Amandemen | `python 02_GROUND_TRUTH/build_registry_expected_v2.py` | `registry_expected_v2.csv`, crosscheck |
| Evaluasi v2 | `python 07_ANALYSIS/run_v2_pipeline.py` | semua `*_v2.csv`, `figures_v2/` |
| Laporan AMD-01 | `python 09_REPORT/build_amendment_report.py` | PDF laporan amandemen |

`run_replications.py` menulis ulang isi folder `R1`–`R3` dan `replication_run_log.csv`. Jalankan script itu di salinan repositori jika output asli perlu dipertahankan.

## Ground truth v1 dan v2

- **v1** (`registry_expected.csv`) disusun pada 28 Oktober 2026 dan dikunci bersama preregistration. Audit menemukan sebagian `expected_value` dan seluruh `expected_timestamp` di v1 berasal dari output python-registry, bukan dari dokumen NIST. Contohnya, NIST menulis DWORD-BE `hex(5):00,00,00,04` (nilai 4), sedangkan v1 menulis `83886080`, yaitu nilai keliru dari python-registry.
- **v2** (`registry_expected_v2.csv`) disusun ulang hanya dari dokumen NIST dan file `.hive.txt` NIST, dengan sumber halaman per baris. Field yang tidak didokumentasikan NIST, termasuk semua timestamp, diisi `NA`. Pemeriksaan silang ke byte hive tanpa parser menemukan 47 dari 47 expected value.
- v1 tidak diedit, dan hasil terhadap v1 tetap tersedia (file CSV tanpa akhiran `_v2`). Perubahan dicatat di chain of custody dan dijelaskan di `02_GROUND_TRUTH/GROUND_TRUTH_AMENDMENT.md` serta `09_REPORT/DF04_Laporan_Amandemen_Ground_Truth_AMD-01.pdf`.

| Parser | F1 (GT v1) | F1 (GT v2) |
|---|---:|---:|
| python-registry | 0,978 | 0,966 |
| regipy | 0,901 | 0,911 |

## Aturan klasifikasi

| Status ground truth | Hasil parser | Kelas |
|---|---|---|
| ACTIVE / MODIFIED | Key cocok, dan value cocok jika diuji | TP |
| ACTIVE / MODIFIED | Key ada, value berbeda | FP |
| ACTIVE / MODIFIED | Key atau value tidak ada, atau parser crash | FN |
| DELETED / CORRUPTED / MANIPULATED | Dilaporkan sebagai record aktif | FP |
| DELETED / CORRUPTED / MANIPULATED | Tidak dilaporkan, atau parser berhenti dengan exception | TN |

Timestamp tidak ikut menentukan kelas. Detailnya ada di `00_README/EXPERIMENTAL_DESIGN.md`.

## Lingkungan

| Komponen | Versi |
|---|---|
| OS | macOS (Darwin arm64) |
| Python | 3.13.7 |
| regipy | 6.5.0 |
| python-registry | 1.3.1 |
| pandas | 3.1.0 |
| matplotlib | 3.11.2 |

Daftar lengkap dependensi ada di `requirements.txt`.

## Referensi utama

- National Institute of Standards and Technology. (2018). *NIST CFReDS: A Windows Registry dataset [cfreds-2017-winreg]* (v1.10).
- Korman, M. G. *regipy*. https://github.com/mkorman90/regipy
- Ballenthin, W. *python-registry*. https://github.com/williballenthin/python-registry
- Suhanov, M. (2018). *Windows registry file format specification*. https://github.com/msuhanov/regf
