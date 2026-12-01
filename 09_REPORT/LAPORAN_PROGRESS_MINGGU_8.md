# Laporan Progress Minggu 8 — DF04 Kelompok 4

**Topik Riset**: Windows Registry Forensics Menggunakan Reference Dataset (NIST CFReDS `cfreds-2017-winreg` - UGRD)  
**Operator Peneliti**: Bintang Fajar Putra Pamungkas (2405073) & Shidqi Rasyad Firjatulah (2408156)  
**Fokus Minggu 8**: Analisis Metrik F1, Disagreement Matrix Antar-Parser, Analisis Kualitatif Kasus Kegagalan, dan Bounded Conclusions (Modul Langkah 8.1 – 8.4)  
**Tools yang Diuji**: `regipy` (v6.5.0) vs `python-registry` (v1.3.1), Python 3.13 (`.venv`)  
**Status Evaluasi**: 62 Titik Uji Artefak Ground Truth NIST, 4 Kategori Hive (Normal, Deleted, Corrupted, Manipulated)

---

## 1. Ringkasan Eksekutif

Minggu 8 menandai tahap akhir analisis data dan sintesis hasil eksperimen sebelum finalisasi naskah *mini-paper* forensik digital. Seluruh ketentuan **Langkah 8** serta ketentuan penulisan ilmiah modul telah diselesaikan secara komprehensif:

| Komponen Analisis | Ketentuan Modul | Realisasi Minggu 8 | Status |
| :--- | :--- | :--- | :---: |
| **Metrik Precision, Recall, F1** | Per parser keseluruhan & per 4 kategori (8.1) | Dihitung lengkap di `07_ANALYSIS/f1_per_category.csv` | **Selesai (100%)** |
| **Tabel Komparasi & Error Count** | F1 per kategori + parser error count (8.2) | Tersedia metrik lengkap dengan rata-rata runtime | **Selesai (100%)** |
| **Disagreement Matrix** | Matriks persilangan `regipy` vs `python-registry` (8.2) | Matriks 4×4 di `07_ANALYSIS/disagreement_matrix.csv` (88.7% sepakat, 11.3% beda) | **Selesai (100%)** |
| **Qualitative Error Analysis** | Minimal 10 kasus kegagalan mendalam (8.3) | **12 Kasus Terpilih** mencakup 7 modalitas kegagalan di `qualitative_failure_cases.csv` | **Selesai (100%)** |
| **Perumusan Kesimpulan Ilmiah** | Bounded conclusions, larangan overclaim (8.4) | Dirumuskan terikat pada dataset NIST UGRD di `QUALITATIVE_FAILURE_ANALYSIS.md` | **Selesai (100%)** |
| **Dokumentasi Chain of Custody** | Pencatatan rantai bukti analisis data | Tercatat di `02_GROUND_TRUTH/chain_of_custody.csv` (baris 23) dengan hash lengkap | **Selesai (100%)** |

---

## 2. Hasil Evaluasi Metrik & F1 per Kategori (Langkah 8.1 – 8.2)

Evaluasi kuantitatif terhadap 62 titik uji artefak ground truth (tersimpan di [`07_ANALYSIS/f1_per_category.csv`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/07_ANALYSIS/f1_per_category.csv)):

| Parser | Kategori Hive | N Artifact | TP | FP | FN | TN | Precision | Recall | F1-Score | Parser Crash | Median Runtime |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **python-registry** | Normal (`[nr]`) | 22 | 22 | 0 | 0 | 0 | **1.0000** | **1.0000** | **1.0000** | 0 | 0.0325 s |
| **python-registry** | Deleted (`[nrd]`) | 20 | 17 | 0 | 0 | 3 | **1.0000** | **1.0000** | **1.0000** | 0 | 14.3041 s |
| **python-registry** | Corrupted (`[cr]`) | 10 | 0 | 0 | 1 | 9 | - | 0.0000 | - | 10 | 0.0480 s |
| **python-registry** | Manipulated (`[mr]`) | 10 | 6 | 1 | 0 | 3 | **0.8571** | **1.0000** | **0.9231** | 0 | 7.2124 s |
| **python-registry** | **KESELURUHAN (ALL)** | **62** | **45** | **1** | **1** | **15** | **0.9783** | **0.9783** | **0.9783** | **10** | **0.0624 s** |
| **regipy** | Normal (`[nr]`) | 22 | 20 | 1 | 1 | 0 | 0.9524 | 0.9524 | 0.9524 | 0 | 0.1116 s |
| **regipy** | Deleted (`[nrd]`) | 20 | 15 | 1 | 1 | 3 | 0.9375 | 0.9375 | 0.9375 | 0 | 1.7723 s |
| **regipy** | Corrupted (`[cr]`) | 10 | 0 | 0 | 1 | 9 | - | 0.0000 | - | 10 | 0.1084 s |
| **regipy** | Manipulated (`[mr]`) | 10 | 6 | 4 | 0 | 0 | 0.6000 | **1.0000** | 0.7500 | 0 | 1.7559 s |
| **regipy** | **KESELURUHAN (ALL)** | **62** | **41** | **6** | **3** | **12** | **0.8723** | **0.9318** | **0.9011** | **10** | **1.7396 s** |

---

## 3. Disagreement Matrix: `regipy` vs `python-registry` (Langkah 8.2)

Matriks persilangan klasifikasi (tersimpan di [`07_ANALYSIS/disagreement_matrix.csv`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/07_ANALYSIS/disagreement_matrix.csv)):

```text
python-registry     FN    FP    TN    TP   Total
regipy                                          
FN                   1     0     0     2       3
FP                   0     1     3     2       6
TN                   0     0    12     0      12
TP                   0     0     0    41      41
Total                1     1    15    45      62
```

- **Tingkat Kesepakatan (Agreement Rate)**: **55 dari 62 artefak (88.71%)** memiliki klasifikasi identik pada kedua parser (41 TP + 12 TN + 1 FN + 1 FP).
- **Diskrepansi Klasifikasi (Disagreement Rate)**: **7 dari 62 artefak (11.29%)** memicu perbedaan interpretasi:
  1. **2 Kasus `regipy` FN vs `python-registry` TP**:
     - `REG-N-019` (`[nr]-07-1`) dan `REG-D-015` (`[nrd]-08-1`): Nama key `¡Hola!` mengandung karakter Latin-1 non-ASCII (U+00A1). `regipy` mengganti karakter tersebut dengan `U+FFFD` (`Hola!`), sehingga pencarian path berbasis string gagal (FN). Sebaliknya, `python-registry` mendecode karakter ini secara tepat (TP).
  2. **2 Kasus `regipy` FP vs `python-registry` TP**:
     - `REG-N-006` (`[nr]-01-1`) dan `REG-D-014` (`[nrd]-08-1`): Pengujian value `REG_DWORD_BIG_ENDIAN` bernilai 83886080 (`0x05000000`). `regipy` memiliki bug internal yang mengembalikan string kosong `""` (FP), sedangkan `python-registry` mengonversi nilai numerik big-endian secara sempurna (TP).
  3. **3 Kasus `regipy` FP vs `python-registry` TN**:
     - `REG-M-001`, `REG-M-004`, `REG-M-005` (`[mr]-01.(1)`): Manipulasi *anti-forensics* berupa pengalihan pointer root key di header `regf` ke subkey pertama. `python-registry` patuh secara buta pada hierarki root resmi sehingga menganggap subkey lain tidak ada (TN). `regipy` menelusuri alokasi sel di seluruh blok hive bin, sehingga mengekstrak cabang yang sengaja disembunyikan (dilaporkan aktif -> FP).

---

## 4. Analisis Kualitatif 12 Kasus Kegagalan Terpilih (Langkah 8.3)

Sesuai ketentuan Langkah 8.3 (minimal 10 kasus), telah dipilih dan didokumentasikan **12 kasus kegagalan mendalam** pada [`07_ANALYSIS/qualitative_failure_cases.csv`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/07_ANALYSIS/qualitative_failure_cases.csv) dan [`07_ANALYSIS/QUALITATIVE_FAILURE_ANALYSIS.md`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/07_ANALYSIS/QUALITATIVE_FAILURE_ANALYSIS.md) yang mewakili 7 modalitas:

1. **Kasus 1 (`REG-N-006`) & Kasus 2 (`REG-D-014`) — Value Data Misread**:
   - *Penyebab*: Bug pustaka `regipy` saat membaca tipe `REG_DWORD_BIG_ENDIAN`.
   - *Implikasi*: Bukti registry berupa konfigurasi jaringan atau port big-endian dapat hilang saat dianalisis dengan `regipy`.
2. **Kasus 3 (`REG-N-019`) & Kasus 4 (`REG-D-015`) — Name Encoding Mangling**:
   - *Penyebab*: `regipy` secara agresif mengganti karakter Latin-1/non-ASCII menjadi `U+FFFD`.
   - *Implikasi*: Path pengguna, file eksekusi, atau artifak malware dengan nama non-Inggris menjadi tidak terindeks (*false negative*).
3. **Kasus 5 (`REG-C-001`) — Corrupted HBIN Block Fatal Crash**:
   - *Penyebab*: Kerusakan fisik biner pada blok HBIN root key. Kedua parser crash fatal (`Invalid HBIN ID` dan `ConstError`).
   - *Implikasi*: Tidak adanya fungsi *graceful recovery/carving* parsial melumpuhkan investigasi otomatis.
4. **Kasus 6 (`REG-C-005`) — Inaccessible Valid Structure (Early Process Abort)**:
   - *Penyebab*: Header `regf` sebenarnya utuh dan valid, namun kedua parser menghentikan proses secara menyeluruh sebelum sempat mengekstrak metadata header akibat rusaknya bin root key.
5. **Kasus 7 (`REG-C-006`) — Invalid REGF Magic Signature Rejection**:
   - *Penyebab*: Magic bytes `regf` sengaja dirusak. Kedua parser menerapkan penolakan instan (*fail-fast*).
6. **Kasus 8 (`REG-M-001`), Kasus 9 (`REG-M-004`), Kasus 10 (`REG-M-005`) — Anti-Forensics Root Redirection**:
   - *Penyebab*: Manipulasi pointer root key di header `regf`.
   - *Temuan*: Mengungkap perbedaan fundamental arsitektur kedua parser: `python-registry` bersifat *pointer-driven strict hierarchy*, sedangkan `regipy` bersifat *cell-allocation driven*.
7. **Kasus 11 (`REG-M-006`) — Silent Extraction of Tampered Data**:
   - *Penyebab*: Manipulasi ukuran data biner (`data size = 0`).
   - *Implikasi*: Kedua parser secara diam-diam mengekstrak data kosong tanpa memberikan peringatan integritas/slack space kepada analis.
8. **Kasus 12 (`REG-N-013`) — Microsecond Precision Truncation**:
   - *Penyebab*: Pembulatan floating-point saat konversi Windows FILETIME 100-ns ke Unix timestamp pada `regipy` menghasilkan selisih 1 µs.

---

## 5. Kesimpulan Terikat & Terbatas (*Bounded Conclusions* - Langkah 8.4)

Sesuai ketentuan **Langkah 8.4**, kesimpulan eksperimen ini **dibatasi secara ketat pada dataset referensi NIST CFReDS `cfreds-2017-winreg` (UGRD) dan 62 titik uji artefak**:

1. **Larangan Overclaiming**:
   - Eksperimen ini **TIDAK membuktikan** bahwa salah satu parser "aman atau akurat untuk seluruh Windows Registry di dunia nyata". Registry sistem produksi Windows 10/11 memiliki kompleksitas ribuan kali lebih besar, transaksi active logging (`.LOG1`/`.LOG2`), serta fitur *registry virtualisation* yang berada di luar cakupan dataset ini.
2. **Karakteristik & Komparasi Kinerja Parser**:
   - **`python-registry` (Akurasi Tinggi, Throughput Rendah)**: Sangat presisi dalam mengekstrak nilai biner khusus (big-endian) dan karakter internasional (F1 = 0.9783). Namun, kecepatan pemrosesannya sangat lambat pada hive besar (median 14.3 detik) dan rentan disembunyikan datanya oleh teknik manipulasi pointer hierarki.
   - **`regipy` (Throughput Tinggi, Resiliensi Sel, Cacat Decoding)**: Sekitar **8.4 kali lebih cepat** pada hive besar (median 1.7 detik) dan memiliki kemampuan menemukan sel alokasi yang disembunyikan oleh manipulasi root key. Namun, memiliki cacat verifikasi pada decoding integer big-endian dan rentan terhadap *character mangling*.
3. **Rekomendasi Praktis bagi Praktisi Forensik**:
   - Gunakan pendekatan **Dual-Parser Validation**: `regipy` sangat cocok digunakan untuk triase cepat (*triage indexing*), namun hasil ekstraksi artefak kunci (khususnya path non-ASCII dan value heksadesimal) **wajib diverifikasi silang menggunakan `python-registry`**.
   - Perbedaan output antara kedua tool (seperti pada skenario `[mr]-01.(1)`) harus dijadikan indikator (*heuristic alert*) adanya potensi aktivitas manipulasi struktur (*anti-forensics*).

---

## 6. Dokumentasi Chain of Custody (CoC) Minggu 8

Aktivitas analisis data Minggu 8 telah diverifikasi dan dicatat pada baris ke-23 [`02_GROUND_TRUTH/chain_of_custody.csv`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/02_GROUND_TRUTH/chain_of_custody.csv) dan [`02_GROUND_TRUTH/CHAIN_OF_CUSTODY.md`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/02_GROUND_TRUTH/CHAIN_OF_CUSTODY.md):
- **Timestamp**: `2026-11-11 22:18`
- **Action**: `comparative_disagreement_failure_analysis`
- **Output Files Hashed**:
  * `f1_per_category.csv`: `sha256=54bac6ca866af1f459d30de45c4aa95f5ac7c864dbdf4d4928edfd1d9848ce41`
  * `disagreement_matrix.csv`: `sha256=eee1dd14b50ed6c3e214c7c394d7928d26913874102f69435c85afe733b95efc`
  * `qualitative_failure_cases.csv`: `sha256=283b15d4be51eb29fbe7adcaaa906d5729428b79ddeab198f998c5c8c4200f1b`
  * `QUALITATIVE_FAILURE_ANALYSIS.md`: `sha256=8aa7e26d355d1075d92f1cf5c239e6d3df64308d14fff08718e878b5c6d51d66`
- **Operator**: Bintang Fajar Putra Pamungkas

---

## 7. Kesiapan Finalisasi Mini-Paper Kelompok (Modul Bab 10)

Dengan tuntasnya Langkah 8, seluruh bahan utama untuk penulisan mini-paper kelompok (6–10 halaman) telah lengkap:
1. **Introduction & Related Work**: Desain eksperimen dan referensi NIST CFReDS di `00_README/EXPERIMENTAL_DESIGN.md`.
2. **Method**: Matriks skenario 11 hive, 62 titik uji, parameter tool, dan formula evaluasi di `00_README/` & `07_ANALYSIS/`.
3. **Results**: Angka presisi, recall, F1, runtime median, dan disagreement matrix di `07_ANALYSIS/f1_per_category.csv` & `disagreement_matrix.csv`.
4. **Discussion**: Pembahasan mendalam 12 kasus kegagalan dan keterbatasan dataset di `07_ANALYSIS/QUALITATIVE_FAILURE_ANALYSIS.md`.
5. **Conclusion**: Pernyataan terikat (*bounded conclusions*) yang siap disadur langsung ke Bab 6 mini-paper.

