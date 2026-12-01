# Laporan Progress Minggu 6 — DF04 Kelompok 4

**Topik Riset**: Windows Registry Forensics Menggunakan Reference Dataset (NIST CFReDS `cfreds-2017-winreg` - UGRD)  
**Operator Peneliti**: Bintang Fajar Putra Pamungkas (2405073) & Shidqi Rasyad Firjatulah (2408156)  
**Fokus Minggu 6**: Klasifikasi TP/FP/FN/TN per Artefak dan Kategori, Penghitungan Matriks Kebingungan (*Confusion Matrix*), dan Identifikasi Kasus Unsupported/Error (Modul Langkah 6.1 – 6.3)  
**Tools yang Digunakan**: Python 3.13 (`.venv`), script [`07_ANALYSIS/compute_confusion.py`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/07_ANALYSIS/compute_confusion.py)  
**Input Evaluasi**: [`07_ANALYSIS/registry_item_results.csv`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/07_ANALYSIS/registry_item_results.csv) (124 baris hasil Langkah 5)

---

## 1. Ringkasan Eksekutif

Pada Minggu 6, tahapan berfokus pada **Langkah 6 (Klasifikasi Metrik & Error Cases)**:
1. **Definisi Operasional "Ditemukan Benar" (Langkah 6.1)**: Telah dikunci mengikuti aturan *pre-registration* tanpa bias post-hoc. Timestamp diisolasi sebagai metrik terpisah agar deviasi mikrodetik tidak memicu *false negative* secara masal.
2. **Penghitungan Matriks Confusion (Langkah 6.2)**: Menghasilkan tabel teragregasi pada [`07_ANALYSIS/confusion_counts.csv`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/07_ANALYSIS/confusion_counts.csv) yang memuat rincian TP, FP, FN, TN, Precision, Recall, dan F1 per tool serta per kategori dataset.
3. **Penyusunan Daftar Unsupported/Error Cases (Langkah 6.3)**: Mengidentifikasi **29 baris kasus anomali** pada [`07_ANALYSIS/unsupported_error_cases.csv`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/07_ANALYSIS/unsupported_error_cases.csv) tanpa mengubah status FP menjadi "error" untuk memanipulasi skor.
4. **Dokumentasi Chain of Custody**: Dicatat resmi pada [`02_GROUND_TRUTH/chain_of_custody.csv`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/02_GROUND_TRUTH/chain_of_custody.csv) (baris ke-21) lengkap dengan hash SHA-256 masukan dan keluaran.

---

## 2. Metodologi & Definisi "Ditemukan Benar" (Langkah 6.1)

Sesuai ketentuan Langkah 6.1 dan aturan *pre-registration* Bab 4.1 di `00_README/EXPERIMENTAL_DESIGN.md`:

### A. Kriteria Klasifikasi
- **True Positive (TP)**: Berlaku untuk target berstatus `ACTIVE` atau `MODIFIED`. Key path harus cocok persis (setelah normalisasi case-insensitive dan separator `\`). Jika `expected_value` ditentukan, value data harus cocok secara semantik (mendukung representasi bytes, hex, integer, dan string UTF-16).
- **False Negative (FN)**: Target berstatus `ACTIVE` / `MODIFIED`, tetapi:
  1. Key path atau value tidak ditemukan pada output JSON parser, ATAU
  2. Parser melempar *unhandled exception* (crash) sebelum mencapai objek tersebut.
- **False Positive (FP)**:
  1. Parser mengekstrak objek `ACTIVE`, tetapi nilai datanya salah / terkorupsi / gagal didecode (misal: integer big-endian terbaca string kosong `""`), ATAU
  2. Objek berstatus `DELETED`, `CORRUPTED`, atau `MANIPULATED` dilaporkan oleh parser sebagai *active record*.
- **True Negative (TN)**: Objek yang berstatus `DELETED` / `CORRUPTED` / `MANIPULATED` memang **tidak dilaporkan** sebagai active record oleh parser, atau parser berhenti secara aman dengan eksepsi.

### B. Isolasi Metrik Timestamp (Langkah 6.1)
- Timestamp last-written dievaluasi sebagai metrik terpisah (`ts_match / ts_total`).
- Perbedaan timestamp (seperti pemotongan 1 mikrodetik pada `regipy`) **tidak mengubah klasifikasi objek menjadi FN**, sehingga validasi keberadaan entitas kunci tetap independen terhadap presisi clock.

---

## 3. Hasil Matriks Kebingungan (Confusion Counts - Langkah 6.2)

Hasil eksekusi `compute_confusion.py` (tersimpan di [`07_ANALYSIS/confusion_counts.csv`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/07_ANALYSIS/confusion_counts.csv)):

| Parser | Kategori Hive | N Artifact | TP | FP | FN | TN | Precision | Recall | F1-Score | Parser Crash | Match TS | Total TS Diuji |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **python-registry** | normal | 22 | 22 | 0 | 0 | 0 | **1.0000** | **1.0000** | **1.0000** | 0 | 22 | 22 (100%) |
| **python-registry** | deleted | 20 | 17 | 0 | 0 | 3 | **1.0000** | **1.0000** | **1.0000** | 0 | 7 | 17 (41.2%) |
| **python-registry** | corrupted | 10 | 0 | 0 | 1 | 9 | - | 0.0000 | - | 10 | 0 | 0 |
| **python-registry** | manipulated | 10 | 6 | 1 | 0 | 3 | **0.8571** | **1.0000** | **0.9231** | 0 | 0 | 6 (0.0%) |
| **python-registry** | **ALL** | **62** | **45** | **1** | **1** | **15** | **0.9783** | **0.9783** | **0.9783** | **10** | **29** | **45 (64.4%)** |
| **regipy** | normal | 22 | 20 | 1 | 1 | 0 | 0.9524 | 0.9524 | 0.9524 | 0 | 12 | 22 (54.5%) |
| **regipy** | deleted | 20 | 15 | 1 | 1 | 3 | 0.9375 | 0.9375 | 0.9375 | 0 | 7 | 17 (41.2%) |
| **regipy** | corrupted | 10 | 0 | 0 | 1 | 9 | - | 0.0000 | - | 10 | 0 | 0 |
| **regipy** | manipulated | 10 | 6 | 4 | 0 | 0 | 0.6000 | **1.0000** | 0.7500 | 0 | 0 | 6 (0.0%) |
| **regipy** | **ALL** | **62** | **41** | **6** | **3** | **12** | **0.8723** | **0.9318** | **0.9011** | **10** | **19** | **45 (42.2%)** |

---

## 4. Analisis Kasus Unsupported / Error (Langkah 6.3)

Sesuai aturan Langkah 6.3: *"Jangan mengubah FP menjadi error hanya untuk memperbaiki skor; status harus mengikuti preregistered rule."*

Sebanyak **29 baris kasus kegagalan/anomali** diklasifikasikan ke dalam 5 tipe masalah teknis pada [`07_ANALYSIS/unsupported_error_cases.csv`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/07_ANALYSIS/unsupported_error_cases.csv):

| Parser | Tipe Masalah Teknis (`issue_type`) | Klasifikasi | Jumlah Kasus | Keterangan & Dampak |
| :--- | :--- | :---: | :---: | :--- |
| **python-registry** | `parser_crash` | 1 FN, 9 TN | 10 | Crash fatal pada `[cr]-01` (`Invalid HBIN ID`) dan `[cr]-05` (`Invalid REGF ID`). 9 objek terkorupsi berstatus TN (tidak dilaporkan aktif), 1 header intak menjadi FN. |
| **python-registry** | `tampered_object_reported_active` | FP | 1 | Pada `REG-M-006` (`[mr]-06.(1)`), data biner yang diset ukuran 0 diekstrak kosong tanpa peringatan. |
| **regipy** | `parser_crash` | 1 FN, 9 TN | 10 | Crash fatal pada `[cr]-01` dan `[cr]-05` dengan eksepsi `construct.core.ConstError`. |
| **regipy** | `tampered_object_reported_active` | FP | 4 | Pada `[mr]-01.(1)` (`REG-M-001`, `REG-M-004`, `REG-M-005`) dan `[mr]-06.(1)` (`REG-M-006`), subkey tersembunyi dilaporkan aktif akibat traversal alokasi sel mentah. |
| **regipy** | `value_misread` | FP | 2 | Gagal mendecode tipe `REG_DWORD_BIG_ENDIAN` pada `REG-N-006` dan `REG-D-014` (menghasilkan string kosong `""`). Tetap dicatat sebagai FP, bukan diubah ke "error". |
| **regipy** | `name_encoding_mangled` | FN | 2 | Karakter non-ASCII `¡Hola!` termangle menjadi `Hola!` (karakter pengganti Unicode `U+FFFD`) pada `REG-N-019` dan `REG-D-015`. |

---

## 5. Dokumentasi Chain of Custody (CoC) Minggu 6

Aktivitas klasifikasi matriks kebingungan telah dicatat secara permanen pada [`02_GROUND_TRUTH/chain_of_custody.csv`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/02_GROUND_TRUTH/chain_of_custody.csv) (baris ke-21) dan [`02_GROUND_TRUTH/CHAIN_OF_CUSTODY.md`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/02_GROUND_TRUTH/CHAIN_OF_CUSTODY.md):
- **Timestamp**: `2026-11-11 22:05`
- **Action**: `confusion_classification`
- **Input File**: `07_ANALYSIS/registry_item_results.csv` (`sha256=4829e1164d5feb342c5ae76368df3de071f850265f31dab597a5b1dcb34696b9`)
- **Output Files**:
  * `confusion_counts.csv`: `sha256=2467c2d74416fe817b5e65fa68b9ad0f55ba79d03eae7e63e8c3b99044cb6ebe`
  * `unsupported_error_cases.csv`: `sha256=76c7a52b579270bbc512b2c781500bdfa2c4f8bd0a94e767dd436c3c93a6efa5`
- **Operator**: Bintang Fajar Putra Pamungkas
- **Notes**: Menghitung TP/FP/FN/TN per parser dan kategori sesuai preregistered rules; mendokumentasikan 29 kasus unsupported/error cases tanpa pemutihan status FP.

