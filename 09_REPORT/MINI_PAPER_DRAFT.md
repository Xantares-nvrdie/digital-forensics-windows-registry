# Evaluasi Ketepatan Dua Parser Windows Registry terhadap Dataset Referensi NIST cfreds-2017-winreg

**Kelompok DF04**: Bintang Fajar Putra Pamungkas (2405073), Shidqi Rasyad Firjatulah (2408156)
Program Studi Ilmu Komputer, FPMIPA, Universitas Pendidikan Indonesia

> Draft v0.2. Angka utama memakai ground truth hasil amandemen (v2, AMD-01). Hasil terhadap ground truth awal (v1) tetap dilaporkan. Bagian bertanda [TODO] perlu dicek kelompok sebelum dikumpulkan.

## Abstrak

Hasil parser Windows Registry sering dipakai sebagai bukti tanpa dibandingkan dengan kondisi yang sebenarnya. Penelitian ini mengukur ketepatan regipy 6.5.0 dan python-registry 1.3.1 pada 11 hive User-Generated Reference Data (UGRD) NIST cfreds-2017-winreg yang mencakup kondisi normal, deleted, corrupted, dan manipulated, dengan 62 artifact test point. Setiap hive diekstrak tiga kali oleh kedua parser (66 run). Audit di tengah penelitian menemukan bahwa sebagian ground truth awal tersalin dari output python-registry. Ground truth lalu disusun ulang hanya dari dokumentasi NIST, dan kedua versi dilaporkan. Terhadap ground truth hasil amandemen, F1 python-registry 0,966 dan regipy 0,911. Kedua parser sepakat pada 57 dari 62 artifact. Keduanya salah membaca REG_DWORD_BIG_ENDIAN. regipy juga merusak nama key non-ASCII, tetapi tetap menampilkan tree asli pada hive yang root pointer-nya dialihkan, sedangkan python-registry hanya menampilkan satu key. Kedua parser crash pada kedua hive corrupted tanpa ekstraksi parsial. Semua run yang berhasil deterministik. Ground truth awal menaikkan F1 python-registry dan menyembunyikan bug yang dimiliki kedua parser, sehingga ground truth harus independen dari tool yang diuji. Temuan ini hanya berlaku untuk hive dan artifact yang diuji.

**Kata kunci:** Windows Registry, digital forensics, tool validation, ground truth, NIST CFReDS, regipy, python-registry

## 1. Pendahuluan

Windows Registry menyimpan konfigurasi sistem, aplikasi, dan aktivitas pengguna. Isinya sering dipakai untuk merekonstruksi kejadian pada sebuah komputer (Carvey, 2005; Mee et al., 2006). Pemeriksa tidak membaca Registry secara langsung. Mereka memakai parser yang menerjemahkan struktur biner hive (`regf`, `hbin`, sel `nk` dan `vk`) menjadi key, value, dan timestamp. Akibatnya, kesimpulan forensik bergantung pada benar atau tidaknya parser tersebut.

Pengujian tool forensik mensyaratkan ground truth, yaitu kondisi data yang sudah diketahui sebelum tool dijalankan (Horsman, 2019; NIST, n.d.-a). Parser yang menghasilkan output tanpa error belum tentu mengekstrak nilai yang benar. Kesalahan yang konsisten juga tidak terlihat dari pengulangan run. Karena itu, penelitian ini membandingkan output parser dengan dataset referensi yang cara pembuatannya terdokumentasi, yaitu NIST cfreds-2017-winreg (NIST, 2018).

Penelitian ini menjawab tiga pertanyaan:

- **RQ1.** Seberapa tepat dua parser mengekstrak key, value, dan timestamp dari reference Registry hive?
- **RQ2.** Jenis artifact apa yang paling sering tidak konsisten?
- **RQ3.** Bagaimana hive yang corrupted atau manipulated memengaruhi hasil parsing?

Kontribusi penelitian ini:

1. Katalog 62 artifact test point untuk empat kondisi hive, disusun dari dokumentasi NIST dan dilengkapi sumber halaman per baris (`registry_expected_v2.csv`).
2. Evaluasi item-level kedua parser, perbandingan berpasangan antar-parser, dan 12 failure case yang penyebabnya ditelusuri sampai ke source code parser.
3. Temuan metodologis: ground truth yang tersalin dari output salah satu parser menaikkan skor parser itu dan menyembunyikan bug yang dimiliki kedua parser.
4. Paket eksperimen yang bisa direplikasi: hash baseline dan working copy, log 66 run, output JSON asli, chain of custody, serta script evaluasi dan figure.

## 2. Related Work

**Registry sebagai sumber bukti.** Carvey (2005) membahas Registry sebagai sumber informasi forensik tentang konfigurasi sistem dan aktivitas pengguna. Mee et al. (2006) menunjukkan cara mengumpulkan bukti penggunaan internet dari Registry. Morgan (2008) menunjukkan bahwa key dan value yang sudah dihapus dapat tertinggal di sel yang tidak teralokasi dan masih bisa dipulihkan. Temuan ini menjadi dasar kategori deleted pada dataset NIST. Pada penelitian ini kedua parser hanya menelusuri struktur yang teralokasi, sehingga pemulihan record terhapus tidak diuji.

**Validasi tool forensik.** Craiger et al. (2006) membahas perlunya validasi tool forensik dengan pengujian yang terdokumentasi. Program Computer Forensics Tool Testing (CFTT) NIST menyusun metodologi pengujian tool berbasis spesifikasi dan data uji (NIST, n.d.-b). Portal CFReDS menyediakan dataset dengan ground truth untuk keperluan itu (NIST, n.d.-a). Horsman (2019) membahas masalah reliabilitas dan pengujian tool dalam praktik forensik digital. Stoykova dan Franke (2023) mengusulkan Reliability Validation Enabling Framework (RVEF) untuk validasi reliabilitas dalam investigasi pidana. Hargreaves et al. (2024) mengusulkan model abstrak tool analisis forensik sebagai dasar analisis mitigasi error yang sistematis. [TODO: cek ringkasan dua paper berikut terhadap isi artikelnya.] Oliveira Jr. (2026) membahas tantangan metodologis eksperimen forensik yang terkontrol. Wickramasekara et al. (2026) memperkenalkan AutoDFBench, kerangka benchmark untuk pengujian tool forensik.

**Dataset cfreds-2017-winreg.** NIST (2018) menyediakan hive buatan pengguna (UGRD) dan hive buatan sistem. UGRD dibuat dari script `.REG`, PowerShell, dan Python yang dicantumkan lengkap di dokumen teknis, untuk empat kategori: normal (NR), deleted (NRD), corrupted (CR), dan manipulated (MR). Hive CR dan MR disertai file catatan yang menyebut offset yang dirusak atau diubah. Dokumen ini menjadi satu-satunya sumber ground truth yang dipakai pada versi akhir penelitian ini.

**Celah yang diisi.** [TODO: pastikan setelah penelusuran literatur final.] Kami tidak menemukan evaluasi item-level yang membandingkan regipy dan python-registry terhadap cfreds-2017-winreg pada keempat kategori sekaligus, dan yang menelusuri penyebab perbedaan sampai ke implementasi parser.

## 3. Metode

### 3.1 Dataset dan preservasi bukti

Keempat arsip UGRD (`cfreds-2017-winreg_ugrd-{nr,nrd,cr,mr}.7z`) dan dokumen teknis NIST v1.10 diunduh pada 28 Oktober 2026 dan dicatat sebagai bukti E001–E005 di `02_GROUND_TRUTH/evidence_manifest.csv`. Hash SHA-256 seluruh file baseline dicatat di `baseline_sha256.txt` segera setelah ekstraksi. Semua pemrosesan dilakukan pada salinan di `03_WORKING_COPY/`. Pada setiap run replikasi, hash input dihitung sebelum dan sesudah parsing dan dibandingkan dengan baseline. Hasilnya cocok pada 66 dari 66 run. Setiap tahap dicatat di `chain_of_custody.csv`.

Dari dataset UGRD, kami memilih 11 hive format v15 (Tabel 1) dengan mempertimbangkan keragaman struktur dan jumlah artifact per kategori.

**Tabel 1.** Hive dan jumlah artifact yang diuji.

| Kategori | Hive | Skenario NIST | Artifact |
|---|---|---|---|
| Normal | `[nr]-01-1_v15` | Semua tipe data Registry (§2.2.1) | 12 |
| | `[nr]-02-1_v15` | Struktur tree sederhana (§2.2.2) | 5 |
| | `[nr]-07-1_v15` | Nama key/value non-ASCII (§2.2.7) | 5 |
| Deleted | `[nrd]-01-1_v15` | Hapus key yang punya value, tanpa subkey (§2.3.1) | 7 |
| | `[nrd]-04-1_v15` | Hapus value data normal (§2.3.4) | 5 |
| | `[nrd]-08-1_v15` | Data diubah ke ukuran lebih kecil (§2.3.8) | 5 |
| | `[nrd]-14-1_v15` | Nama value diubah, ukuran tetap (§2.3.14) | 3 |
| Corrupted | `[cr]-01_v15` | hbin yang memuat root key rusak (§2.4.1) | 5 |
| | `[cr]-05_v15` | Hive header rusak (§2.4.5) | 5 |
| Manipulated | `[mr]-01.(1)_v15` | Root cell offset dialihkan (§2.5.1.1) | 5 |
| | `[mr]-06.(1)_v15` | Data size value BINARY dibuat 0 (§2.5.1.6) | 5 |
| **Total** | **11 hive** | | **62** |

### 3.2 Ground truth

Ground truth awal (v1, `registry_expected.csv`) disusun pada 28 Oktober 2026, sebelum eksperimen utama, dan dikunci bersama preregistration di `00_README/EXPERIMENTAL_DESIGN.md`. Setiap baris berisi `artifact_id`, kategori, hive, `key_path`, `value_name`, `expected_value`, `expected_timestamp`, dan `expected_status` (ACTIVE, MODIFIED, DELETED, CORRUPTED, atau MANIPULATED).

Laporan Minggu 5 mencatat dua kejanggalan pada v1, dan audit pada 1 Desember 2026 memastikannya. Sebagian `expected_value` dan seluruh `expected_timestamp` di v1 ternyata berasal dari output python-registry, bukan dari dokumen NIST. Rinciannya ada di bagian 5.4. Modul penelitian (Langkah 2.3) melarang pengisian ground truth dari output parser. Karena itu ground truth disusun ulang sebagai v2 (`registry_expected_v2.csv`, amandemen AMD-01) dengan aturan berikut:

- v1 tidak diedit, dan hasil terhadap v1 tetap dilaporkan.
- v2 disusun dari nol hanya dari dokumen NIST dan file catatan `.hive.txt` NIST. Setiap baris mencantumkan bagian, halaman, dan nilai heks sumbernya.
- Field yang tidak didokumentasikan NIST diisi NA. NIST tidak mendokumentasikan timestamp last-written key, sehingga seluruh `expected_timestamp` di v2 bernilai NA.
- Pemilihan artifact, kategori, hive, key path, dan status sama dengan v1, sehingga kedua versi bisa dibandingkan per baris.
- Konsistensi dokumen NIST dengan file hive NIST diperiksa lewat pencarian byte tanpa parser. Hasilnya, 47 dari 47 expected value ditemukan di byte hive.

Amandemen dicatat di chain of custody dan didokumentasikan di `GROUND_TRUTH_AMENDMENT.md` serta laporan `DF04_Laporan_Amandemen_Ground_Truth_AMD-01.pdf`.

### 3.3 Tools dan lingkungan

Eksperimen dijalankan di macOS (Darwin arm64) dengan Python 3.13.7 dalam virtual environment.

- **regipy 6.5.0** (Korman, n.d.) dijalankan lewat CLI `regipy-dump <hive> -o <json>`.
- **python-registry 1.3.1** (Ballenthin, n.d.) dijalankan lewat `00_README/dump_pyregistry.py`, script traversal rekursif sesuai modul Langkah 4.1. Script ini mencatat path, timestamp, dan semua value setiap key. Error per value atau subkey dicatat di JSON tanpa menghentikan traversal.
- **pandas 3.1.0** untuk evaluasi, **matplotlib 3.11.2** untuk figure.

Uji instalasi Minggu 1 memakai regipy 6.4.0 dan pandas 3.0.6. Versi ini dinaikkan ke regipy 6.5.0 dan pandas 3.1.0 pada 28 Oktober 2026 (`tool_versions.txt`), sebelum pilot dan eksperimen utama. Setelah itu versi tidak berubah.

### 3.4 Prosedur

1. **Pilot (Minggu 3).** Tiga hive (`[nr]-01-1`, `[nrd]-01-1`, `[cr]-01`) dan 22 artifact diekstrak, lalu dicocokkan secara manual.
2. **Ekstraksi penuh (Minggu 4).** Kedua parser dijalankan pada 11 hive. stdout, stderr, dan traceback disimpan di `06_RAW_RESULTS/`, dan run yang gagal tidak dihapus.
3. **Evaluasi otomatis (Minggu 5–6).** `evaluate_artifacts.py` membandingkan output setiap parser dengan ground truth secara terpisah. Kedua parser baru dibandingkan satu sama lain setelah itu. Normalisasi yang dipakai: path dibandingkan setelah normalisasi Unicode NFC tanpa membedakan huruf besar-kecil, value dicocokkan lintas representasi (bytes, hex, integer, string UTF-16, dan list MULTI_SZ), dan timestamp dikonversi ke UTC. `compute_confusion.py` lalu menghitung metrik.
4. **Replikasi (Minggu 7).** R1–R3 dijalankan untuk 11 hive dan kedua parser (`run_replications.py`). Runtime diukur dengan `time.perf_counter()` di sekitar pemanggilan proses parser. Output dibandingkan dengan hash SHA-256 dan dengan perbandingan kanonik JSON (`analyze_reproducibility.py`).
5. **Analisis (Minggu 8).** F1 per kategori, disagreement matrix, dan analisis kualitatif failure case (`generate_step8_analysis.py`).
6. **Evaluasi ulang terhadap v2.** Langkah 3 dan 5 diulang terhadap ground truth v2 dengan script dan output parser yang sama (`run_v2_pipeline.py`). File hasil v1 tidak ditimpa.

### 3.5 Aturan klasifikasi

**Tabel 2.** Aturan klasifikasi per artifact.

| Status ground truth | Hasil parser | Kelas |
|---|---|---|
| ACTIVE / MODIFIED | Key cocok, dan value cocok jika diuji | TP |
| ACTIVE / MODIFIED | Key ada, value berbeda | FP |
| ACTIVE / MODIFIED | Key atau value tidak ada, atau parser crash | FN |
| DELETED / CORRUPTED / MANIPULATED | Dilaporkan sebagai record aktif | FP |
| DELETED / CORRUPTED / MANIPULATED | Tidak dilaporkan, atau parser berhenti dengan exception | TN |

Timestamp tidak ikut menentukan kelas. Preregistration hanya mendefinisikan TN untuk objek DELETED dan CORRUPTED. Saat evaluasi otomatis pertama kali dijalankan (Minggu 5), aturan diperjelas: status MANIPULATED dimasukkan ke aturan TN/FP, dan parser yang berhenti dengan exception dihitung TN untuk objek non-aktif. Klarifikasi ini mengubah 13 dari 44 baris pilot, kebanyakan dari FN menjadi TN. Aturan yang sama dipakai untuk v1 dan v2.

### 3.6 Metrik

- Precision = TP/(TP+FP), Recall = TP/(TP+FN), F1 = 2PR/(P+R), dihitung per parser dan per kategori. Jika TP+FP = 0, Precision dan F1 tidak terdefinisi dan ditulis "–".
- Agreement rate: jumlah artifact dengan kelas sama pada kedua parser, dibagi 62.
- Konsistensi timestamp antar-parser: selisih absolut timestamp untuk key yang ditemukan kedua parser. Metrik ini menggantikan akurasi timestamp, karena NIST tidak menyediakan timestamp acuan.
- Reproducibility rate: jumlah run dengan output identik dibagi jumlah run.
- Runtime dalam detik: median, minimum, dan maksimum per kategori.

## 4. Hasil

### 4.1 Ketepatan keseluruhan (RQ1)

**Tabel 3.** Hasil keseluruhan 62 artifact. Baris v2 adalah hasil utama.

| Parser | GT | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|
| python-registry 1.3.1 | v2 | 43 | 2 | 1 | 16 | 0,956 | 0,977 | 0,966 |
| regipy 6.5.0 | v2 | 41 | 5 | 3 | 13 | 0,891 | 0,932 | 0,911 |
| python-registry 1.3.1 | v1 | 45 | 1 | 1 | 15 | 0,978 | 0,978 | 0,978 |
| regipy 6.5.0 | v1 | 41 | 6 | 3 | 12 | 0,872 | 0,932 | 0,901 |

![Gambar 1](../07_ANALYSIS/figures_v2/fig1_rq1_overall_metrics.png)

**Gambar 1.** Precision, Recall, dan F1 per parser terhadap ground truth v2.

### 4.2 Hasil per kategori (RQ1, RQ3)

**Tabel 4.** Hasil per kategori terhadap ground truth v2.

| Kategori (n) | Parser | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---|---|---|---|---|---|---|---|
| Normal (22) | python-registry | 21 | 1 | 0 | 0 | 0,955 | 1,000 | 0,977 |
| | regipy | 20 | 1 | 1 | 0 | 0,952 | 0,952 | 0,952 |
| Deleted (20) | python-registry | 16 | 1 | 0 | 3 | 0,941 | 1,000 | 0,970 |
| | regipy | 15 | 1 | 1 | 3 | 0,938 | 0,938 | 0,938 |
| Corrupted (10) | python-registry | 0 | 0 | 1 | 9 | – | 0,000 | – |
| | regipy | 0 | 0 | 1 | 9 | – | 0,000 | – |
| Manipulated (10) | python-registry | 6 | 0 | 0 | 4 | 1,000 | 1,000 | 1,000 |
| | regipy | 6 | 3 | 0 | 1 | 0,667 | 1,000 | 0,800 |

![Gambar 2](../07_ANALYSIS/figures_v2/fig2_f1_per_category.png)

**Gambar 2.** F1 per kategori. Pada kategori corrupted, F1 tidak terdefinisi karena TP = FP = 0.

![Gambar 3](../07_ANALYSIS/figures_v2/fig3_classification_per_category.png)

**Gambar 3.** Komposisi TP, TN, FP, dan FN per kategori untuk kedua parser.

Pada kategori deleted, ketiga objek DELETED (REG-D-001, REG-D-002, REG-D-006) tidak dilaporkan oleh kedua parser. Pada kategori corrupted, kedua parser crash pada kedua hive di setiap run. Sembilan objek CORRUPTED menjadi TN, dan header `regf` yang masih utuh pada `[cr]-01` (REG-C-005) menjadi FN.

### 4.3 Perbandingan berpasangan (RQ2)

Kedua parser memberi kelas yang sama pada 57 dari 62 artifact (91,9%): 41 TP, 13 TN, 2 FP, dan 1 FN. Kedua FP yang sama adalah nilai REG_DWORD_BIG_ENDIAN (REG-N-006 dan REG-D-014). Kedua parser salah, dengan nilai yang berbeda. Lima artifact lainnya diklasifikasikan berbeda (Tabel 5).

**Tabel 5.** Artifact dengan kelas berbeda antar-parser (ground truth v2).

| Artifact | Hive | regipy | python-registry | Gejala |
|---|---|---|---|---|
| REG-N-019 | `[nr]-07-1` | FN | TP | Key `¡Hola!` muncul sebagai `�Hola!` (U+FFFD) di regipy |
| REG-D-015 | `[nrd]-08-1` | FN | TP | Sama dengan REG-N-019 |
| REG-M-001 | `[mr]-01.(1)` | FP | TN | regipy melaporkan root key asli |
| REG-M-004 | `[mr]-01.(1)` | FP | TN | regipy melaporkan subtree yang disembunyikan |
| REG-M-005 | `[mr]-01.(1)` | FP | TN | Sama dengan REG-M-004 |

![Gambar 4](../07_ANALYSIS/figures_v2/fig4_artifact_paired_comparison.png)

**Gambar 4.** Kelas setiap artifact untuk kedua parser. Kotak hitam menandai artifact dengan kelas berbeda.

![Gambar 5](../07_ANALYSIS/figures_v2/fig5_disagreement_matrix.png)

**Gambar 5.** Disagreement matrix regipy (baris) terhadap python-registry (kolom).

### 4.4 Kasus error dan unsupported

Sebanyak 29 baris error/unsupported dicatat di `unsupported_error_cases_v2.csv`: 17 dari regipy dan 12 dari python-registry (Gambar 6). Masing-masing parser menyumbang 10 baris parser crash dari hive corrupted. regipy melempar `construct.core.ConstError` pada kedua hive. python-registry melempar `ParseException: Invalid HBIN ID` pada `[cr]-01` dan `Invalid REGF ID` pada `[cr]-05`.

![Gambar 6](../07_ANALYSIS/figures_v2/fig6_error_analysis.png)

**Gambar 6.** Jenis error/unsupported per parser, dipecah menurut kelas.

### 4.5 Konsistensi timestamp antar-parser

Pada 9 hive yang tidak membuat parser crash, ada 2.735 key yang ditemukan oleh kedua parser. Timestamp last-written-nya sama persis pada 894 key (32,7%) dan berbeda tepat 1 µs pada 1.841 key (67,3%). Tidak ada selisih lebih dari 1 µs. Metrik akurasi timestamp di laporan Minggu 5–8 (64,4% untuk python-registry dan 42,2% untuk regipy) dicabut, karena nilai acuannya berasal dari output python-registry (bagian 5.4).

### 4.6 Reproducibility dan runtime

Dari 66 run, 54 berhasil dan 12 gagal. Semua kegagalan terjadi pada hive corrupted. Untuk setiap pasangan parser dan hive yang berhasil, ketiga output JSON memiliki hash SHA-256 identik dan cocok secara kanonik dengan output awal. Ke-12 run yang gagal menghasilkan exception yang sama di setiap replikasi. Reproducibility rate untuk run yang berhasil adalah 54/54.

**Tabel 6.** Runtime per kategori dalam detik (3 replikasi per hive).

| Kategori | regipy median (min–maks) | python-registry median (min–maks) |
|---|---|---|
| Normal | 0,112 (0,105–0,258) | 0,033 (0,032–0,036) |
| Deleted | 1,772 (1,710–1,832) | 14,304 (14,127–15,609) |
| Corrupted (gagal) | 0,108 (0,104–0,112) | 0,048 (0,036–0,072) |
| Manipulated | 1,756 (1,740–1,775) | 7,212 (0,034–14,574) |

![Gambar 7](../07_ANALYSIS/figures_v2/fig7_runtime.png)

**Gambar 7.** Runtime per hive untuk setiap replikasi. Garis hitam menandai median, tanda silang menandai run gagal.

Pada keempat hive deleted yang masing-masing berisi sekitar 543 key, median runtime python-registry 8,1 kali median regipy. Pada hive normal yang kecil (2–16 key), python-registry lebih cepat. Rentang lebar python-registry pada kategori manipulated berasal dari `[mr]-01.(1)`: di hive itu python-registry hanya menelusuri 1 key (0,034 detik), sedangkan di `[mr]-06.(1)` ia menelusuri tree penuh (14,57 detik).

### 4.7 Pengaruh amandemen ground truth

Dari 124 baris (62 artifact × 2 parser), 4 baris berubah kelas antara v1 dan v2. Rinciannya: REG-N-006 dan REG-D-014 untuk python-registry berubah dari TP menjadi FP, dan REG-M-006 untuk kedua parser berubah dari FP menjadi TN. F1 python-registry turun dari 0,978 menjadi 0,966, dan F1 regipy naik dari 0,901 menjadi 0,911. Agreement rate naik dari 55/62 menjadi 57/62. Kelima artifact pada Tabel 5 tidak terpengaruh.

## 5. Diskusi

### 5.1 RQ1: ketepatan ekstraksi

Pada 62 artifact yang diuji, python-registry lebih tepat daripada regipy (F1 0,966 dan 0,911). Selisih ini hanya berasal dari lima artifact (Tabel 5). Pada 57 artifact lainnya kedua parser memberi kelas yang sama. Dengan sampel sekecil ini, satu artifact dapat menggeser F1 kategori sekitar 0,05. Karena itu, hasil ini lebih tepat dibaca sebagai perbedaan pada beberapa struktur tertentu, bukan sebagai peringkat umum kedua parser. Untuk timestamp, kedua parser hanya berbeda paling banyak 1 µs. Akurasi timestamp terhadap kondisi sebenarnya tidak dapat diukur, karena NIST tidak menyediakan acuannya.

### 5.2 RQ2: jenis artifact yang paling sering tidak konsisten

Kesalahan terkumpul pada tiga jenis artifact. Penyebab masing-masing kami telusuri di source code kedua parser yang terpasang di environment eksperimen.

1. **REG_DWORD_BIG_ENDIAN (REG-N-006, REG-D-014).** Nilai yang benar adalah 4 (`hex(5):00,00,00,04`, NIST §2.2.1). Data 4 byte ini disimpan inline di field data offset pada vk cell (vk+0x08). regipy tidak punya cabang decoder untuk tipe ini. Nilainya jatuh ke `try_decode_binary` dan menghasilkan string kosong. python-registry memperlakukan lokasi data inline itu sebagai cell, lalu melewati 4 byte yang dianggap header ukuran cell (`RegistryParse.py` baris 1099–1102). Akibatnya ia membaca field data type (`05 00 00 00`) dan menghasilkan 83886080. Kesalahan kedua parser muncul identik di dua hive, jadi sifatnya sistematis.
2. **Nama key non-ASCII (REG-N-019, REG-D-015).** Jika flag `KEY_COMP_NAME` aktif, nama key disimpan dalam 8 bit (NIST hlm. 10 menyebut `¡Hola!` dienkode ISO-8859-15). regipy mendecode nama tersebut dengan `decode("ascii", errors="replace")` (kelas `NKRecord`), sehingga `¡` (0xA1) berubah menjadi U+FFFD dan pencarian path persis gagal. python-registry membaca nama yang sama dengan benar. Bagi investigator, key dengan nama non-Inggris bisa tidak ditemukan saat dicari berdasarkan nama.
3. **Timestamp (selisih 1 µs pada 1.841 key).** regipy mengonversi FILETIME dengan `wintime / 10` (`convert_wintime`), yaitu pembagian floating-point. Untuk tahun 2017, jumlah mikrodetik sejak 1601 sekitar 1,3 × 10^16. Angka ini melebihi 2^53 (sekitar 9,0 × 10^15), batas bilangan bulat yang masih tepat pada float64, sehingga resolusinya turun menjadi 2 µs. python-registry memakai aritmetika `Decimal` dan hasilnya tepat. Dari data ini tidak bisa dipastikan parser mana yang sama dengan nilai sebenarnya, tetapi perhitungan python-registry tidak kehilangan presisi.

### 5.3 RQ3: pengaruh hive corrupted dan manipulated

**Corrupted.** Kedua parser menolak hive dengan hbin root atau header yang rusak dan berhenti sebelum menghasilkan output. Tidak ada ekstraksi parsial dari hbin lain yang masih utuh, dan header `regf` yang valid pada `[cr]-01` pun tidak terbaca (REG-C-005). Perilaku fail-fast seperti ini aman karena parser tidak menghasilkan data palsu, tetapi pemeriksa tidak mendapat apa pun dari file itu. Sembilan TN di kategori ini berasal dari parser yang crash, bukan dari parser yang membedakan record rusak dari record sehat. Karena itu Recall 0 adalah ukuran yang lebih jujur untuk kategori ini.

**Manipulated `[mr]-01.(1)`.** Catatan NIST menyebutkan root cell offset di header diubah dari 0x20 menjadi 0x120, yaitu ke subkey pertama root asli. python-registry mengikuti pointer header, sehingga hanya menghasilkan 1 record. regipy menghasilkan tree lengkap (543 record), karena regipy tidak membaca root cell offset sama sekali. Ia selalu mengambil sel pertama hbin pertama sebagai root (konstruktor `RegistryHive` di `registry.py`). Manipulasi hanya mengubah pointer, sedangkan sel root asli tetap di tempatnya. Penjelasan ini mengoreksi laporan Minggu 8, yang menyebut regipy "menelusuri alokasi sel di seluruh blok hbin".

Hasil ini memperlihatkan ketegangan dalam aturan klasifikasi. regipy mendapat FP karena melaporkan objek berstatus MANIPULATED, padahal regipy justru menampilkan isi asli yang ingin disembunyikan. Sebaliknya, python-registry mendapat TN karena tertipu manipulasi. Kelas di kategori ini mengukur kepatuhan pada struktur yang dimanipulasi, bukan kemampuan menemukan data tersembunyi. Kedua parser juga tidak memberi peringatan bahwa pointer root tidak menunjuk ke sel pertama hbin. Perbedaan output dua parser pada hive yang sama dapat dipakai sebagai tanda manipulasi, asalkan kedua parser dijalankan.

**Manipulated `[mr]-06.(1)`.** Data size value BINARY diubah menjadi 0. Kedua parser mengembalikan data kosong tanpa error atau peringatan, sehingga REG-M-006 menjadi TN untuk keduanya. Data aslinya masih ada di sel data, tetapi tidak terbaca oleh traversal biasa.

### 5.4 Ground truth yang tidak independen

Ground truth v1 disusun dengan bantuan output python-registry. Ada tiga bukti:

- **Nilai DWORD-BE.** v1 menulis 83886080, sedangkan dokumen NIST menulis 4. Angka 83886080 hanya bisa dihasilkan oleh bug python-registry yang dijelaskan di bagian 5.2.
- **Format nilai.** 11 dari 12 expected value `[nr]-01-1` sama persis dengan `repr()` dari value python-registry, termasuk format khas Python seperti `b'none'` dan list MULTI_SZ yang berakhiran string kosong.
- **Timestamp.** Seluruh `expected_timestamp` v1 sama dengan output python-registry, padahal NIST tidak mendokumentasikan timestamp. Untuk 4 dari 9 hive, nilainya bahkan tersalin dari hive lain.

Selain itu, v1 menunjuk value yang salah untuk REG-M-006: `VALUE 0x01 (SZ)`, padahal catatan NIST menunjuk `VALUE 0x03 (BINARY)`.

Ground truth yang tercemar ini berdampak dalam tiga hal. Pertama, F1 python-registry naik dari 0,966 menjadi 0,978, karena parser itu dinilai dengan output-nya sendiri. Kedua, bug DWORD-BE yang dimiliki kedua parser tampak sebagai bug regipy saja. Laporan Minggu 5–8 menyimpulkan python-registry membaca nilai itu dengan benar. Ketiga, akurasi timestamp hive normal terlihat sempurna untuk python-registry (22/22), padahal itu hanya hasil membandingkan output dengan dirinya sendiri. Pilot Minggu 3 juga mencatat regipy TP untuk REG-N-006, padahal output regipy untuk value itu kosong. Kesalahan pencocokan manual ini baru tertangkap oleh evaluasi otomatis.

Pelajarannya: ground truth harus disusun dari sumber yang independen dari tool yang diuji, dan sumber itu harus dicatat per baris. Pemeriksaan silang ke byte data mentah tanpa parser dapat menangkap kesalahan seperti ini sebelum eksperimen dimulai.

### 5.5 Failure case

**Tabel 7.** Dua belas failure case yang dianalisis secara kualitatif (ground truth v2).

| No | Artifact | Jenis kegagalan | regipy | python-registry | Penyebab |
|---|---|---|---|---|---|
| 1 | REG-N-006 | Value salah baca | FP (`""`) | FP (83886080) | Tidak ada decoder (regipy); data inline dibaca sebagai cell (python-registry) |
| 2 | REG-D-014 | Value salah baca | FP (`""`) | FP (83886080) | Sama dengan kasus 1, di hive lain |
| 3 | REG-N-019 | Nama key non-ASCII rusak | FN | TP | Nama compressed didecode sebagai ASCII |
| 4 | REG-D-015 | Nama key non-ASCII rusak | FN | TP | Sama dengan kasus 3 |
| 5 | REG-C-001 | hbin root rusak | TN (crash) | TN (crash) | Tidak ada pemulihan parsial |
| 6 | REG-C-005 | Header utuh tidak terbaca | FN | FN | Parser berhenti sebelum header dilaporkan |
| 7 | REG-C-006 | Signature `regf` rusak | TN (crash) | TN (crash) | Validasi header fail-fast |
| 8 | REG-M-001 | Root key dialihkan | FP | TN | regipy mengabaikan pointer root; python-registry mengikutinya |
| 9 | REG-M-004 | Subtree disembunyikan | FP | TN | Sama dengan kasus 8 |
| 10 | REG-M-005 | Subtree disembunyikan | FP | TN | Sama dengan kasus 8 |
| 11 | REG-M-006 | Data value disembunyikan | TN | TN | Data size 0 dipercaya tanpa peringatan |
| 12 | 1.841 key | Selisih timestamp 1 µs | selisih 1 µs | acuan | Pembagian float pada konversi FILETIME (regipy) |

Hanya kegagalan pada hive corrupted yang muncul sebagai error. Kegagalan lain tidak memberi tanda apa pun kepada pengguna: value kosong atau salah, nama berubah, tree terpotong, dan data kosong, semuanya tanpa peringatan. Jadi "tidak ada error" tidak bisa dipakai sebagai tanda bahwa hasilnya benar.

### 5.6 Keterbatasan

- **Ukuran sampel.** Penelitian ini hanya memakai 62 artifact dari 11 hive buatan pengguna dalam format v15. Hive sistem nyata (NTUSER.DAT, SYSTEM, SOFTWARE) jauh lebih besar dan beragam.
- **Ground truth v2 disusun setelah hasil v1 diketahui.** Risiko bias dikurangi dengan hanya memakai dokumen NIST dan tidak mengubah pemilihan artifact. Kedua versi dilaporkan.
- **Tiga artifact `[nrd]-14-1`** (REG-D-016 sampai REG-D-018) tidak menguji value yang di-rename oleh skenario itu.
- **Satu inkonsistensi di dokumen NIST.** Dokumen menulis "Russia", sedangkan file hive berisi "Russian" (REG-N-020). Ground truth memakai isi file hive.
- **Transaction log** (`.LOG1`, `.LOG2`) tidak diterapkan, dan fitur pemulihan record terhapus tidak diuji.
- **Aturan klasifikasi** diperjelas setelah preregistration (3.5), dan kelas di kategori manipulated bergantung pada cara aturan memandang objek tersembunyi (5.3).
- **Runtime** diukur pada satu mesin dan mencakup startup proses serta penulisan JSON.
- **Chain of custody.** Timestamp Minggu 1–3 direkonstruksi dari metadata filesystem dan Git. Hash ground truth v1 baru dicatat saat amandemen, tetapi isinya terbukti identik dengan commit 28 Oktober 2026.
- **Versi tool.** Hasil hanya berlaku untuk regipy 6.5.0 dan python-registry 1.3.1.

## 6. Kesimpulan

Pada 11 hive UGRD dan 62 artifact NIST cfreds-2017-winreg yang diuji, python-registry 1.3.1 mencapai F1 0,966 dan regipy 6.5.0 mencapai F1 0,911 terhadap ground truth yang disusun dari dokumentasi NIST. Kedua parser sepakat pada 57 dari 62 artifact, dan timestamp keduanya berbeda paling banyak 1 µs. Kedua parser salah membaca REG_DWORD_BIG_ENDIAN, gagal total pada kedua hive corrupted, dan tidak memberi peringatan pada data value yang disembunyikan. regipy merusak nama key non-ASCII, tetapi tetap menampilkan tree asli pada hive yang root pointer-nya dialihkan, sedangkan python-registry hanya menampilkan satu key. Semua run yang berhasil deterministik, termasuk run yang hasilnya salah, sehingga reproducibility tidak dapat dipakai sebagai bukti ketepatan. Ground truth awal yang tersalin dari output python-registry menaikkan skor parser itu dan menyembunyikan bug yang dimiliki kedua parser. Ground truth untuk pengujian tool harus independen dari tool yang diuji. Kesimpulan ini hanya berlaku untuk hive, artifact, dan versi tool yang diuji.

## Referensi

Ballenthin, W. (n.d.). *python-registry* [Computer software]. GitHub. https://github.com/williballenthin/python-registry

Carvey, H. (2005). The Windows registry as a forensic resource. *Digital Investigation, 2*(3), 201–205. https://doi.org/10.1016/j.diin.2005.07.003

Craiger, P., Swauger, J., Marberry, C., & Hendricks, C. (2006). Validation of digital forensic tools. In P. Kanellis, E. Kiountouzis, N. Kolokotronis, & D. Martakos (Eds.), *Digital crime and forensic science in cyberspace* (pp. 91–105). IGI Global. https://doi.org/10.4018/978-1-59140-872-7.ch005

Hargreaves, C., Nelson, A., & Casey, E. (2024). An abstract model for digital forensic analysis tools—A foundation for systematic error mitigation analysis. *Forensic Science International: Digital Investigation, 48*, 301679.

Horsman, G. (2019). Tool testing and reliability issues in the field of digital forensics. *Digital Investigation, 28*, 163–175. https://doi.org/10.1016/j.diin.2019.01.009

Korman, M. (n.d.). *regipy: An OS-independent Python library for parsing offline registry hives* [Computer software]. GitHub. https://github.com/mkorman90/regipy

Mee, V., Tryfonas, T., & Sutherland, I. (2006). The Windows Registry as a forensic artefact: Illustrating evidence collection for Internet usage. *Digital Investigation, 3*(3), 166–173. https://doi.org/10.1016/j.diin.2006.07.001

Morgan, T. D. (2008). Recovering deleted data from the Windows registry. *Digital Investigation, 5*, S33–S41. https://doi.org/10.1016/j.diin.2008.05.002

National Institute of Standards and Technology. (2018). *NIST CFReDS: A Windows Registry dataset [cfreds-2017-winreg]* (Version 1.10). https://cfreds-archive.nist.gov/winreg/cfreds-2017-winreg/cfreds-2017-winreg.html

National Institute of Standards and Technology. (n.d.-a). *Computer forensics reference data sets (CFReDS)*. https://cfreds.nist.gov/

National Institute of Standards and Technology. (n.d.-b). *Computer forensics tool testing (CFTT) program*. https://www.nist.gov/itl/csd/secure-systems-and-applications/computer-forensics-tool-testing-program-cftt

Oliveira Jr., E. A. (2026). Towards controlled and forensic-ready experimentation in digital forensics: Methodological challenges, principles, and a research agenda. *Forensic Science International: Digital Investigation, 57*, 302113. https://doi.org/10.1016/j.fsidi.2026.302113

Stoykova, R., & Franke, K. (2023). Reliability validation enabling framework (RVEF) for digital forensics in criminal investigations. *Forensic Science International: Digital Investigation, 45*, 301554. https://doi.org/10.1016/j.fsidi.2023.301554

Wickramasekara, A., Mihiranga, T., Withanage, A., Weerasinghe, B. S., Breitinger, F., Sheppard, J., & Scanlon, M. (2026). AutoDFBench 1.0: A benchmarking framework for digital forensic tool testing and generated code evaluation. *Forensic Science International: Digital Investigation, 56*, 302055. https://doi.org/10.1016/j.fsidi.2026.302055

## Lampiran A. Replikasi

Jalankan dari folder `DF04_Kelompok4/` setelah `03_WORKING_COPY/` dibuat dari `01_BASELINE/` dan hash-nya diverifikasi terhadap `baseline_sha256.txt`.

```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# satu eksperimen representatif: satu hive, kedua parser
H="03_WORKING_COPY/ugrd-nr/[nr]-01-1_possible-data-types_v15/[nr]-01-1_v15.hive"
regipy-dump "$H" -o /tmp/nr01_regipy.json
python 00_README/dump_pyregistry.py "$H" /tmp/nr01_pyregistry.json

# ground truth v2 dan evaluasi
python 02_GROUND_TRUTH/build_registry_expected_v2.py
python 07_ANALYSIS/evaluate_artifacts.py          # hasil v1
python 07_ANALYSIS/compute_confusion.py
python 07_ANALYSIS/generate_step8_analysis.py
python 07_ANALYSIS/run_v2_pipeline.py             # hasil v2 dan figures_v2/
python 07_ANALYSIS/generate_figures.py            # figure v1
```

`07_ANALYSIS/run_replications.py` menjalankan ulang R1–R3 dan menulis ke folder R1–R3 yang sudah ada. Jalankan script ini pada salinan repositori jika output asli perlu dipertahankan.

## Lampiran B. Riwayat pekerjaan per minggu

| Minggu | Pekerjaan | Bukti | Status klaim setelah AMD-01 |
|---|---|---|---|
| 1 | Proposal, RQ, referensi, uji instalasi | Proposal PDF, screenshot versi | Versi tool dinaikkan sebelum eksperimen (3.3) |
| 2 | Desain eksperimen, preregistration, ground truth v1 | `EXPERIMENTAL_DESIGN.md`, `registry_expected.csv` | v1 sebagian berasal dari output parser (5.4) |
| 3 | Pilot 3 hive, 22 artifact, pencocokan manual | `registry_item_results.csv` pilot | REG-N-006 regipy keliru dicatat TP |
| 4 | Ekstraksi 11 hive dengan kedua parser, CoC | JSON output, log crash | Tetap berlaku |
| 5 | Evaluasi otomatis 62 × 2 | `registry_item_results.csv` | Klaim DWORD-BE dan metrik timestamp dicabut |
| 6 | Confusion count, 29 kasus error | `confusion_counts.csv` | Diganti angka v2 |
| 7 | Replikasi R1–R3 (66 run), runtime | `replication_run_log.csv` | Tetap berlaku |
| 8 | F1 per kategori, disagreement, 12 failure case | `f1_per_category.csv`, `disagreement_matrix.csv` | Mekanisme `[mr]-01.(1)` dan DWORD-BE dikoreksi (5.2, 5.3) |
| AMD-01 | Ground truth v2 dari dokumen NIST, evaluasi ulang | `registry_expected_v2.csv`, file `*_v2.csv`, laporan AMD-01 | Hasil utama paper |
