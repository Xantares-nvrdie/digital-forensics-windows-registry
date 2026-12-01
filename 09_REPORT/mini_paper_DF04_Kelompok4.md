# Ground-Truth Evaluation of Two Windows Registry Parsers on the NIST cfreds-2017-winreg Reference Dataset

Bintang Fajar Putra Pamungkas1, Shidqi Rasyad Firjatulah2  
Computer Science, Indonesia University of Education, Indonesia  
---

## **Abstract**

---

Hasil parser Windows Registry sering dipakai sebagai bukti tanpa dibandingkan dengan kondisi hive yang sebenarnya. Penelitian ini mengukur ketepatan dua parser open-source, regipy 6.5.0 dan python-registry 1.3.1, terhadap 11 hive User-Generated Reference Data (UGRD) dari NIST cfreds-2017-winreg yang mencakup kondisi normal, deleted, corrupted, dan manipulated, dengan 62 artifact test point. Setiap hive diekstrak tiga kali oleh kedua parser (66 run), lalu setiap parser dinilai terhadap ground truth secara terpisah sebelum keduanya dibandingkan.

Audit di tengah penelitian menemukan bahwa sebagian ground truth awal tersalin dari output python-registry. Ground truth kemudian disusun ulang hanya dari dokumentasi NIST, dan hasil terhadap kedua versi dilaporkan. Terhadap ground truth hasil amandemen, F1 python-registry **0,966** dan regipy **0,911**, dengan kesepakatan klasifikasi **57/62** artifact. Kedua parser salah membaca REG_DWORD_BIG_ENDIAN dan crash pada kedua hive corrupted. regipy merusak nama key non-ASCII, tetapi tetap menampilkan tree asli pada hive yang root pointer-nya dialihkan. Semua run yang berhasil deterministik. Ground truth awal menaikkan F1 python-registry dan menyembunyikan bug yang dimiliki kedua parser. Temuan ini terbatas pada hive, artifact, dan versi tool yang diuji.  
---

**Kata kunci:** *Windows Registry, digital forensics, tool testing, ground truth, NIST CFReDS*  
---

## **Introduction**

### **1.1 Background**

Windows Registry adalah basis data hierarkis yang menyimpan konfigurasi sistem operasi, aplikasi, dan pengguna. Registry disimpan di disk sebagai file hive, misalnya NTUSER.DAT, SYSTEM, dan SOFTWARE. Di dalam setiap hive, data tersusun dalam blok `hbin` yang berisi sel key (`nk`), sel value (`vk`), dan sel data (Suhanov, 2018). Karena isinya mencerminkan konfigurasi dan aktivitas pengguna, Registry sejak lama dipakai sebagai sumber bukti forensik (Carvey, 2005; Mee et al., 2006).

Pemeriksa tidak membaca struktur biner hive secara langsung. Mereka memakai parser yang menerjemahkan sel-sel tersebut menjadi key path, value, dan timestamp last-written. Akibatnya, kesimpulan pemeriksa bergantung pada benar atau tidaknya parser itu.

### **1.2 Problem Statements**

Parser yang menghasilkan output tanpa error belum tentu mengekstrak nilai yang benar. Kesalahan parser juga bisa bersifat deterministik, sehingga tidak terlihat dari pengulangan run. Masalah ini paling berat pada tiga kondisi: tipe data yang jarang dipakai, nama berkarakter non-ASCII, dan hive yang rusak atau sengaja dimanipulasi.

Untuk mengukur ketepatan parser, output perlu dibandingkan dengan ground truth yang independen, yaitu kondisi data yang sudah diketahui sebelum tool dijalankan (Horsman, 2019). Kalau ground truth itu sendiri disusun dengan bantuan tool yang diuji, evaluasinya menjadi circular: tool dinilai dengan output-nya sendiri.

### **1.3 Forensic Context**

Kegagalan parser memiliki implikasi yang berbeda bagi investigator:

- **Crash yang terlihat:** pemeriksa tahu ada masalah, tetapi tidak mendapat data.
- **Nilai salah atau objek hilang tanpa peringatan:** output tampak normal, sehingga kesalahan tidak memicu kecurigaan.
- **Data tersembunyi yang terungkap:** parser yang tidak mengikuti pointer yang dimanipulasi justru menampilkan data yang ingin disembunyikan.

Spesifikasi NIST CFTT untuk tool Registry mensyaratkan tool memberi tahu pengguna tentang informasi abnormal pada hive corrupted atau manipulated tanpa crash (NIST, 2018b, WRT-CR-02). Karena itu, perilaku parser pada kondisi-kondisi tersebut relevan langsung dengan reliabilitas bukti.

### **1.4 Research Gap**

NIST menyediakan dataset cfreds-2017-winreg beserta dokumentasi pembuatannya untuk pengujian tool Registry (NIST, 2018a). AutoDFBench 1.0 memasukkan pengujian Windows registry recovery dari program CFTT ke dalam kerangka benchmark otomatis (Wickramasekara et al., 2026). Namun, kami tidak menemukan evaluasi item-level yang membandingkan regipy dan python-registry terhadap dataset ini pada keempat kategori sekaligus, yang juga menelusuri penyebab perbedaan sampai ke implementasi parser. Kedua library ini open-source dan dapat langsung dipakai dalam skrip forensik berbasis Python, sehingga perilakunya relevan bagi praktisi yang membangun alur kerja sendiri.

### **1.5 Research Questions**

Penelitian ini menjawab tiga research question yang ditetapkan sebelum eksperimen utama:

- **RQ1:** Seberapa tepat dua parser mengekstrak key, value, dan timestamp dari reference Registry hive?
- **RQ2:** Jenis artifact apa yang paling sering tidak konsisten?
- **RQ3:** Bagaimana hive yang corrupted atau manipulated memengaruhi hasil parsing?

### **1.6 Contribution**

Kontribusi penelitian ini:

1. **Katalog ground truth** berisi 62 artifact test point untuk empat kondisi hive, disusun dari dokumentasi NIST dengan sumber halaman per baris.
2. **Evaluasi item-level** kedua parser, termasuk perbandingan berpasangan dan analisis 12 failure case.
3. **Penelusuran penyebab** setiap perbedaan sampai ke baris source code parser.
4. **Temuan metodologis** bahwa ground truth yang tersalin dari output salah satu parser menaikkan skor parser itu dan menyembunyikan bug yang dimiliki kedua parser.
5. **Reproducibility artifact** berupa hash baseline, chain of custody, log 66 run, output JSON asli, serta script evaluasi dan figure.

## **Related Work**

### **2.1 Windows Registry sebagai Bukti Forensik**

Carvey (2005) membahas Registry sebagai sumber informasi forensik tentang konfigurasi sistem dan aktivitas pengguna. Mee et al. (2006) menunjukkan pengumpulan bukti penggunaan internet dari Registry. Morgan (2008) menjelaskan cara Windows menghapus struktur data Registry dan mengusulkan algoritma untuk memulihkan key dan value terhapus dari sel yang tidak teralokasi. Temuan Morgan menjadi dasar kategori deleted dalam dataset NIST. Pada penelitian ini, kedua parser hanya menelusuri struktur yang teralokasi, sehingga pemulihan record terhapus tidak diuji.

### **2.2 Struktur Format Hive**

Penelitian ini memakai spesifikasi format file hive yang disusun Suhanov (2018) sebagai acuan struktur. Dua detail dari spesifikasi itu penting untuk penelitian ini:

- Jika bit tertinggi field *data size* pada sel `vk` bernilai 1, data berukuran 4 byte atau kurang disimpan langsung di field *data offset*, bukan di sel terpisah.
- Jika flag `KEY_COMP_NAME` aktif, nama key disimpan sebagai string 8-bit, yang dapat berupa extended ASCII. Jika tidak, nama disimpan sebagai UTF-16LE.

Microsoft mendefinisikan REG_DWORD_BIG_ENDIAN sebagai bilangan 32-bit dalam urutan byte big-endian (Microsoft, n.d.).

### **2.3 Validasi Tool Forensik dan Ground Truth**

Craiger et al. (2006) menjelaskan bahwa tool forensik harus divalidasi agar hasilnya dapat diterima di pengadilan, dan mengusulkan validasi just-in-time bagi praktisi yang sumber dayanya terbatas. Horsman (2019) membahas kesulitan pengujian tool forensik dan konsensus industri tentang reliabilitas. Horsman dan Lyle (2021) menekankan bahwa dataset uji harus mendokumentasikan output yang diharapkan untuk setiap test case, karena ketidakpastian dalam dataset melemahkan seluruh hasil pengujian.

Stoykova dan Franke (2023) mengusulkan Reliability Validation Enabling Framework (RVEF), yang mendokumentasikan informasi reliabilitas pada tingkat teknologi, metode, dan aplikasi. Hargreaves et al. (2024) memodelkan proses internal tool analisis forensik dan menunjukkan bahwa error dapat muncul dan menjalar di setiap tahap pemrosesan. Model ini sejalan dengan pendekatan penelitian ini, yang menelusuri error sampai ke tahap decoding tertentu di dalam parser.

### **2.4 NIST CFTT, CFReDS, dan Benchmark Tool**

Program Computer Forensics Tool Testing (CFTT) NIST menyusun spesifikasi dan metode uji tool forensik (NIST, n.d.-b). Portal CFReDS menyediakan dataset dengan ground truth (NIST, n.d.-a). Spesifikasi tool Registry NIST menetapkan tiga core requirement: mendukung hive dan disk image, memberi tahu pengguna tentang informasi abnormal tanpa crash, dan menginterpretasikan objek Registry (NIST, 2018b). Dataset cfreds-2017-winreg menyediakan hive buatan pengguna (UGRD) dalam empat kategori, yaitu NR, NRD, CR, dan MR, beserta script pembuatnya (NIST, 2018a). Wickramasekara et al. (2026) mengintegrasikan lima test suite CFTT, termasuk Windows registry recovery, ke dalam AutoDFBench 1.0 dengan metrik precision, recall, dan F1.

### **2.5 Desain Eksperimen dan Reproducibility**

Casey (2013) membahas tantangan desain eksperimen dalam penelitian forensik digital. OliveiraJr (2026) membahas tantangan metodologis, prinsip, dan agenda riset untuk eksperimen forensik digital yang terkontrol. Penelitian ini menerapkan prinsip tersebut melalui preregistration, baseline read-only dengan hash SHA-256, chain of custody, replikasi, dan pelaporan run yang gagal.

## **Method**

### **3.1 Research Design**

Penelitian ini menggunakan desain **controlled experimental study**. Variabel independen adalah parser (regipy dan python-registry) dan kategori hive (normal, deleted, corrupted, dan manipulated). Variabel dependen adalah kelas setiap artifact (TP/FP/FN/TN), metrik yang diturunkan darinya, konsistensi timestamp antar-parser, dan runtime. Kontrol yang diterapkan adalah dataset referensi yang terdokumentasi, preregistration aturan klasifikasi, baseline read-only dengan hash SHA-256, versi tool yang dikunci, dan replikasi tiga kali.

### **3.2 Experimental Environment**

| Komponen | Versi/Detail |
| ----- | ----- |
| OS | macOS (Darwin arm64) |
| Python | 3.13.7 (virtual environment) |
| regipy | 6.5.0 (construct 2.10.70) |
| python-registry | 1.3.1 |
| pandas | 3.1.0 |
| matplotlib | 3.11.2 |

Uji instalasi Minggu 1 memakai regipy 6.4.0 dan pandas 3.0.6. Versi dinaikkan pada 28 Oktober 2026, sebelum pilot, dan tidak berubah setelahnya (`00_README/tool_versions.txt`).

### **3.3 Dataset**

Keempat arsip UGRD dan dokumen teknis NIST v1.10 diunduh dari portal resmi NIST CFReDS. Dari dataset tersebut kami memilih 11 hive format v15 dengan mempertimbangkan keragaman struktur dan keseimbangan jumlah artifact per kategori.

| Kategori | Hive | Skenario NIST | Artifact |
| ----- | ----- | ----- | :---: |
| Normal | `[nr]-01-1_v15` | Semua tipe data Registry (§2.2.1) | 12 |
| Normal | `[nr]-02-1_v15` | Struktur tree sederhana (§2.2.2) | 5 |
| Normal | `[nr]-07-1_v15` | Nama key/value non-ASCII (§2.2.7) | 5 |
| Deleted | `[nrd]-01-1_v15` | Hapus key yang memiliki value, tanpa subkey (§2.3.1) | 7 |
| Deleted | `[nrd]-04-1_v15` | Hapus value dengan data normal (§2.3.4) | 5 |
| Deleted | `[nrd]-08-1_v15` | Data diubah ke ukuran lebih kecil (§2.3.8) | 5 |
| Deleted | `[nrd]-14-1_v15` | Nama value diubah, ukuran tetap (§2.3.14) | 3 |
| Corrupted | `[cr]-01_v15` | hbin yang memuat root key dirusak (§2.4.1) | 5 |
| Corrupted | `[cr]-05_v15` | Hive header dirusak (§2.4.5) | 5 |
| Manipulated | `[mr]-01.(1)_v15` | Root cell offset dialihkan ke subkey pertama (§2.5.1.1) | 5 |
| Manipulated | `[mr]-06.(1)_v15` | Data size value BINARY dibuat 0 (§2.5.1.6) | 5 |
| **Total** | **11 hive** | | **62** |

Hive NRD dan MR dibuat NIST dari base hive yang berisi semua tipe NR (NIST, 2018a, Fig. 2 dan Fig. 6). Karena itu, artifact yang tidak diubah oleh skenario NRD/MR memakai nilai dari script NR.

### **3.4 Ground Truth Design**

**Versi awal (v1).** Ground truth `registry_expected.csv` disusun pada 28 Oktober 2026 dan dikunci bersama preregistration. Setiap baris berisi `artifact_id`, `category`, `hive_file`, `key_path`, `value_name`, `expected_value`, `expected_timestamp`, dan `expected_status` (ACTIVE, MODIFIED, DELETED, CORRUPTED, atau MANIPULATED).

**Amandemen (v2, AMD-01).** Audit pada 1 Desember 2026 menemukan bahwa sebagian `expected_value` dan seluruh `expected_timestamp` di v1 berasal dari output python-registry (bukti di 5.4). Ground truth lalu disusun ulang sebagai `registry_expected_v2.csv` dengan aturan berikut:

1. v1 tidak diedit, dan hasil terhadap v1 tetap dilaporkan.
2. v2 disusun dari nol hanya dari dokumen NIST dan file catatan `.hive.txt` NIST. Setiap baris mencantumkan bagian, halaman, dan nilai heks sumbernya.
3. Field yang tidak didokumentasikan NIST diisi NA. NIST tidak mendokumentasikan timestamp last-written key, sehingga seluruh `expected_timestamp` di v2 bernilai NA.
4. Pemilihan artifact, key path, dan status sama dengan v1, agar kedua versi bisa dibandingkan per baris.
5. Konsistensi dokumen NIST dengan file hive NIST diperiksa melalui pencarian byte tanpa parser. Hasilnya, **47/47** expected value ditemukan di byte hive.

Tabel berikut merangkum semua perbedaan isi antara v1 dan v2.

| Artifact | Field | v1 | v2 | Sumber NIST |
| ----- | ----- | ----- | ----- | ----- |
| REG-N-006, REG-D-014 | expected_value | 83886080 | 4 | §2.2.1 hlm. 12, `hex(5):00,00,00,04` |
| REG-M-006 | value_name | VALUE 0x01 (SZ) | VALUE 0x03 (BINARY) | §2.1.4 hlm. 10; `[mr]-06.(1)_v15.hive.txt` |
| REG-D-006 | value_name | placeholder 42 karakter | nama lengkap 16.383 karakter | §2.2.5 hlm. 18 |
| REG-N-008 | expected_value | list dengan `''` di akhir | 3 string | §2.2.1 hlm. 12 |
| 45 artifact | expected_timestamp | dari output parser | NA | tidak didokumentasikan |

### **3.5 Evidence Integrity and Chain of Custody**

Hash SHA-256 seluruh file baseline dihitung segera setelah ekstraksi arsip (`02_GROUND_TRUTH/baseline_sha256.txt`). Evidence manifest mencatat empat arsip UGRD dan dokumen NIST (E001–E005), working copy (E001-W1–E004-W1), serta ground truth v1 dan v2 (GT-01 dan GT-02). Semua pemrosesan dilakukan pada working copy. Pada setiap run, hash input dihitung sebelum dan sesudah parsing lalu dibandingkan dengan baseline. Setiap tahap, termasuk amandemen ground truth, dicatat di `chain_of_custody.csv` sebagai entri baru tanpa mengubah entri lama.

### **3.6 Experimental Matrix**

| Kategori | Hive | Artifact | Run (2 parser × 3 replikasi) | Observasi |
| ----- | :---: | :---: | :---: | :---: |
| Normal | 3 | 22 | 18 | 132 |
| Deleted | 4 | 20 | 24 | 120 |
| Corrupted | 2 | 10 | 12 | 60 |
| Manipulated | 2 | 10 | 12 | 60 |
| **Total** | **11** | **62** | **66** | **372** |

Tahapan penelitian: pilot tiga hive dengan pencocokan manual (Minggu 3), ekstraksi penuh (Minggu 4), evaluasi otomatis (Minggu 5–6), replikasi R1–R3 (Minggu 7), analisis (Minggu 8), dan evaluasi ulang terhadap ground truth v2. Klasifikasi dihitung dari output R1. Hasilnya berlaku juga untuk R2 dan R3, karena output ketiga replikasi identik byte per byte (4.7).

### **3.7 Registry Extraction**

regipy dijalankan melalui CLI `regipy-dump <hive> -o <output.json>` (output di `04_REGIPY_OUTPUT/`). Karena python-registry tidak memiliki CLI, dipakai script traversal rekursif `00_README/dump_pyregistry.py` yang mencatat path, timestamp, dan semua value setiap key (output di `05_PYREG_OUTPUT/`). Error per value atau subkey dicatat di JSON tanpa menghentikan traversal. stdout, stderr, dan traceback setiap run disimpan di `06_RAW_RESULTS/`, dan run yang gagal tidak dihapus.

### **3.8 Classification Rules**

`evaluate_artifacts.py` membandingkan output setiap parser dengan ground truth secara terpisah. Path dibandingkan setelah normalisasi Unicode NFC tanpa membedakan huruf besar-kecil, dan value dicocokkan lintas representasi (bytes, hex, integer, string UTF-16, dan list MULTI_SZ).

| Status ground truth | Hasil parser | Kelas |
| ----- | ----- | :---: |
| ACTIVE / MODIFIED | Key cocok, dan value cocok jika diuji | **TP** |
| ACTIVE / MODIFIED | Key ada, value berbeda | **FP** |
| ACTIVE / MODIFIED | Key atau value tidak ada, atau parser crash | **FN** |
| DELETED / CORRUPTED / MANIPULATED | Dilaporkan sebagai record aktif | **FP** |
| DELETED / CORRUPTED / MANIPULATED | Tidak dilaporkan, atau parser berhenti dengan exception | **TN** |

Timestamp tidak ikut menentukan kelas. Preregistration hanya mendefinisikan TN untuk objek DELETED dan CORRUPTED. Saat evaluasi otomatis pertama kali dijalankan, aturan diperjelas: status MANIPULATED dimasukkan ke aturan TN/FP, dan parser yang berhenti dengan exception dihitung TN untuk objek non-aktif. Aturan yang sama dipakai untuk v1 dan v2.

### **3.9 Metrics**

| Metrik | Formula/Definisi |
| ----- | ----- |
| Precision | $\frac{TP}{TP + FP}$ |
| Recall | $\frac{TP}{TP + FN}$ |
| F1-score | $\frac{2 \times P \times R}{P + R}$ |
| Agreement rate | artifact dengan kelas sama di kedua parser / 62 |
| Konsistensi timestamp | $\lvert ts_{regipy} - ts_{python\text{-}registry} \rvert$ per key |
| Reproducibility rate | run dengan output identik / total run |
| Runtime | detik dari start proses sampai output selesai (median, min, maks) |

Jika TP + FP = 0, Precision dan F1 tidak terdefinisi dan ditulis "–". Akurasi timestamp tidak dapat dihitung karena NIST tidak menyediakan timestamp acuan, sehingga diganti dengan konsistensi antar-parser.

### **3.10 Reproducibility Design**

Reproducibility dijaga melalui verifikasi hash input pada setiap run, version pinning di `requirements.txt`, folder output terpisah untuk R1–R3, hash SHA-256 setiap output JSON (`output_json_sha256.txt`), dan perbandingan kanonik JSON dengan key terurut untuk memastikan perbedaan hash (jika ada) bukan sekadar akibat urutan atau format.

## **Results**

### **4.1 Extraction Outcome**

| Kategori | Hive | Run | Berhasil | Gagal | Error |
| ----- | :---: | :---: | :---: | :---: | ----- |
| Normal | 3 | 18 | 18 | 0 | — |
| Deleted | 4 | 24 | 24 | 0 | — |
| Corrupted | 2 | 12 | 0 | 12 | regipy: `construct.core.ConstError`; python-registry: `Invalid HBIN ID` (`[cr]-01`), `Invalid REGF ID` (`[cr]-05`) |
| Manipulated | 2 | 12 | 12 | 0 | — |
| **Total** | **11** | **66** | **54** | **12** | |

Semua 66 run memverifikasi bahwa hash input sama dengan baseline, sebelum maupun sesudah parsing. Jumlah key yang diekstrak sama untuk kedua parser pada semua hive yang berhasil, kecuali pada `[mr]-01.(1)`: python-registry menghasilkan **1 key**, sedangkan regipy menghasilkan **543 key**.

### **4.2 Overall Accuracy (RQ1)**

| Parser | GT | TP | FP | FN | TN | Precision | Recall | F1 |
| ----- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| python-registry 1.3.1 | v2 | 43 | 2 | 1 | 16 | 0,956 | 0,977 | **0,966** |
| regipy 6.5.0 | v2 | 41 | 5 | 3 | 13 | 0,891 | 0,932 | **0,911** |
| python-registry 1.3.1 | v1 | 45 | 1 | 1 | 15 | 0,978 | 0,978 | 0,978 |
| regipy 6.5.0 | v1 | 41 | 6 | 3 | 12 | 0,872 | 0,932 | 0,901 |

Baris v2 adalah hasil utama. Baris v1 adalah hasil terhadap ground truth hasil preregistration.

> **[Gambar 1]** Precision, Recall, dan F1 per parser terhadap ground truth v2. File: `07_ANALYSIS/figures_v2/fig1_rq1_overall_metrics.png`

### **4.3 Per-Category Analysis (RQ1, RQ3)**

| Kategori (n) | Parser | TP | FP | FN | TN | Precision | Recall | F1 |
| ----- | ----- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Normal (22) | python-registry | 21 | 1 | 0 | 0 | 0,955 | 1,000 | 0,977 |
| Normal (22) | regipy | 20 | 1 | 1 | 0 | 0,952 | 0,952 | 0,952 |
| Deleted (20) | python-registry | 16 | 1 | 0 | 3 | 0,941 | 1,000 | 0,970 |
| Deleted (20) | regipy | 15 | 1 | 1 | 3 | 0,938 | 0,938 | 0,938 |
| Corrupted (10) | python-registry | 0 | 0 | 1 | 9 | – | 0,000 | – |
| Corrupted (10) | regipy | 0 | 0 | 1 | 9 | – | 0,000 | – |
| Manipulated (10) | python-registry | 6 | 0 | 0 | 4 | 1,000 | 1,000 | 1,000 |
| Manipulated (10) | regipy | 6 | 3 | 0 | 1 | 0,667 | 1,000 | 0,800 |

Pada kategori deleted, ketiga objek DELETED (REG-D-001, REG-D-002, REG-D-006) tidak dilaporkan oleh kedua parser. Pada kategori corrupted, sembilan objek CORRUPTED menjadi TN karena parser crash, dan header `regf` yang masih utuh pada `[cr]-01` (REG-C-005) menjadi FN untuk kedua parser.

> **[Gambar 2]** F1-score per kategori hive. Pada kategori corrupted, F1 tidak terdefinisi karena TP = FP = 0. File: `07_ANALYSIS/figures_v2/fig2_f1_per_category.png`

### **4.4 Paired Comparison (RQ2)**

Kedua parser memberi kelas yang sama pada **57 dari 62 artifact (91,9%)**: 41 TP, 13 TN, 2 FP, dan 1 FN. Kedua FP yang sama adalah nilai REG_DWORD_BIG_ENDIAN (REG-N-006 dan REG-D-014). Pada kedua artifact itu, kedua parser salah dengan nilai yang berbeda: regipy menghasilkan `""` dan python-registry menghasilkan `83886080`, padahal nilai yang benar adalah `4`. Lima artifact lainnya diklasifikasikan berbeda:

| Artifact | Hive | regipy | python-registry | Gejala |
| ----- | ----- | :---: | :---: | ----- |
| REG-N-019 | `[nr]-07-1` | FN | TP | Key `¡Hola!` muncul sebagai `�Hola!` (U+FFFD) di regipy |
| REG-D-015 | `[nrd]-08-1` | FN | TP | Sama dengan REG-N-019 |
| REG-M-001 | `[mr]-01.(1)` | FP | TN | regipy melaporkan root key asli |
| REG-M-004 | `[mr]-01.(1)` | FP | TN | regipy melaporkan subtree yang disembunyikan |
| REG-M-005 | `[mr]-01.(1)` | FP | TN | Sama dengan REG-M-004 |

> **[Gambar 3]** Kelas setiap artifact untuk kedua parser. Kotak hitam menandai artifact dengan kelas berbeda (5/62). File: `07_ANALYSIS/figures_v2/fig4_artifact_paired_comparison.png`

### **4.5 Error and Unsupported Cases**

Sebanyak 29 baris error/unsupported tercatat di `unsupported_error_cases_v2.csv`: 17 dari regipy dan 12 dari python-registry.

| Jenis masalah | regipy | python-registry |
| ----- | :---: | :---: |
| Parser crash pada hive corrupted | 10 (9 TN, 1 FN) | 10 (9 TN, 1 FN) |
| Value salah baca (REG_DWORD_BIG_ENDIAN) | 2 FP | 2 FP |
| Objek manipulated dilaporkan aktif | 3 FP | 0 |
| Nama key non-ASCII rusak (U+FFFD) | 2 FN | 0 |
| **Total** | **17** | **12** |

### **4.6 Timestamp Consistency**

Pada 9 hive yang tidak membuat parser crash, ada 2.735 key yang ditemukan oleh kedua parser.

| Kategori | Key yang dibandingkan | Selisih 0 µs | Selisih 1 µs | Selisih > 1 µs |
| ----- | :---: | :---: | :---: | :---: |
| Normal | 26 | 2 | 24 | 0 |
| Deleted | 2.166 | 712 | 1.454 | 0 |
| Manipulated | 543 | 180 | 363 | 0 |
| **Total** | **2.735** | **894 (32,7%)** | **1.841 (67,3%)** | **0** |

Kedua parser selalu sepakat sampai 1 µs. Metrik akurasi timestamp pada laporan progres sebelumnya (64,4% untuk python-registry dan 42,2% untuk regipy) dicabut, karena nilai acuannya berasal dari output python-registry.

### **4.7 Reproducibility and Runtime**

Untuk setiap pasangan parser dan hive yang berhasil, ketiga output JSON memiliki hash SHA-256 identik dan cocok secara kanonik dengan output awal. Ke-12 run yang gagal menghasilkan exception yang sama di setiap replikasi. **Reproducibility rate: 100% (54/54 run berhasil identik)**, dan semua kegagalan konsisten.

| Kategori | regipy median (min–maks) s | python-registry median (min–maks) s |
| ----- | ----- | ----- |
| Normal | 0,112 (0,105–0,258) | 0,033 (0,032–0,036) |
| Deleted | 1,772 (1,710–1,832) | 14,304 (14,127–15,609) |
| Corrupted (gagal) | 0,108 (0,104–0,112) | 0,048 (0,036–0,072) |
| Manipulated | 1,756 (1,740–1,775) | 7,212 (0,034–14,574) |

Pada hive deleted yang berisi sekitar 543 key, median runtime python-registry **8,1 kali** median regipy. Pada hive normal yang kecil (2–16 key), python-registry lebih cepat. Rentang lebar python-registry pada kategori manipulated berasal dari `[mr]-01.(1)`, karena di hive itu python-registry hanya menelusuri 1 key.

> **[Gambar 4]** Runtime per hive untuk setiap replikasi. Garis hitam menandai median, tanda silang menandai run gagal. File: `07_ANALYSIS/figures_v2/fig7_runtime.png`

### **4.8 Effect of the Ground Truth Amendment**

Dari 124 baris (62 artifact × 2 parser), **4 baris** berubah kelas antara v1 dan v2. REG-N-006 dan REG-D-014 untuk python-registry berubah dari TP menjadi FP, dan REG-M-006 untuk kedua parser berubah dari FP menjadi TN. Akibatnya F1 python-registry turun dari 0,978 menjadi 0,966, F1 regipy naik dari 0,901 menjadi 0,911, dan agreement rate naik dari 55/62 menjadi 57/62. Kelima disagreement pada 4.4 tidak terpengaruh amandemen.

## **Discussion**

### **5.1 Seberapa Tepat Kedua Parser? (RQ1)**

**Jawaban:** Pada 62 artifact yang diuji, python-registry lebih tepat daripada regipy (F1 0,966 dan 0,911), dan timestamp keduanya berbeda paling banyak 1 µs.

Selisih F1 hanya berasal dari lima artifact. Pada 57 artifact lainnya, kedua parser memberi kelas yang sama. Dengan sampel sekecil ini, satu artifact dapat menggeser F1 kategori sekitar 0,05. Karena itu, hasil ini lebih tepat dibaca sebagai perbedaan pada beberapa struktur tertentu, bukan sebagai peringkat umum kedua parser. Akurasi timestamp terhadap kondisi sebenarnya tidak dapat diukur, karena NIST tidak menyediakan acuannya.

### **5.2 Artifact Mana yang Paling Sering Tidak Konsisten? (RQ2)**

**Jawaban:** Kesalahan terkumpul pada tipe data REG_DWORD_BIG_ENDIAN, nama key non-ASCII, dan presisi timestamp. Penyebab ketiganya kami telusuri di source code kedua parser.

1. **REG_DWORD_BIG_ENDIAN.** Data 4 byte disimpan inline di field *data offset* sel `vk`, ditandai bit tertinggi *data size* (Suhanov, 2018). Byte di hive adalah `00 00 00 04`, sesuai script NIST `hex(5):00,00,00,04`.
   - regipy tidak memiliki cabang decoder untuk tipe ini. Nilainya jatuh ke fungsi `try_decode_binary` dan menghasilkan string kosong.
   - python-registry memperlakukan lokasi data inline sebagai sebuah sel, lalu melewati 4 byte yang dianggap header ukuran sel (`RegistryParse.py`, baris 1099–1102). Akibatnya yang terbaca adalah field *data type* (`05 00 00 00`), sehingga keluar angka 83886080.
   - Kesalahan kedua parser muncul identik di dua hive, jadi sifatnya sistematis.
2. **Nama key non-ASCII.** Untuk nama dengan flag `KEY_COMP_NAME`, regipy memakai `decode("ascii", errors="replace")` (kelas `NKRecord`). Padahal nama tersebut dapat berupa extended ASCII (Suhanov, 2018), dan NIST mencatat `¡Hola!` dienkode ISO-8859-15. Karakter `¡` (0xA1) berubah menjadi U+FFFD, sehingga pencarian berdasarkan nama gagal tanpa error.
3. **Timestamp.** regipy mengonversi FILETIME dengan `wintime / 10` (fungsi `convert_wintime`), yaitu pembagian floating-point. Untuk tahun 2017, jumlah mikrodetik sejak 1601 sekitar 1,3 × 10^16, melebihi 2^53 (sekitar 9,0 × 10^15), batas bilangan bulat yang masih tepat pada float64. Resolusinya pun turun menjadi 2 µs. python-registry memakai aritmetika `Decimal`, sehingga tidak kehilangan presisi.

### **5.3 Pengaruh Hive Corrupted dan Manipulated (RQ3)**

**Jawaban:** Kedua parser gagal total pada hive corrupted. Pada hive manipulated, perilaku kedua parser berbeda karena cara mereka menentukan root key.

**Corrupted.** Kedua parser menolak hive dengan hbin root atau header yang rusak dan berhenti sebelum menghasilkan output. Tidak ada ekstraksi parsial dari hbin lain yang masih utuh. Header `regf` yang valid pada `[cr]-01` pun tidak terbaca (REG-C-005). Ini tidak memenuhi WRT-CR-02, yang meminta tool melaporkan informasi abnormal tanpa crash (NIST, 2018b). Sembilan TN di kategori ini berasal dari parser yang crash, bukan dari parser yang membedakan record rusak dari record sehat. Karena itu Recall 0 adalah ukuran yang lebih jujur untuk kategori ini.

**Manipulated `[mr]-01.(1)`.** Catatan NIST menyebutkan root cell offset di header diubah dari 0x20 menjadi 0x120, yaitu ke subkey pertama root asli.

- python-registry mengikuti pointer header, sehingga hanya menghasilkan 1 key.
- regipy tidak membaca root cell offset sama sekali. Ia selalu mengambil sel pertama hbin pertama sebagai root (konstruktor `RegistryHive`). Karena manipulasi hanya mengubah pointer, sel root asli tetap ditemukan dan seluruh tree tampil (543 key).

Menurut aturan klasifikasi, regipy mendapat FP dan python-registry mendapat TN. Padahal dari sudut pandang investigator, regipy justru menampilkan data yang ingin disembunyikan, sedangkan python-registry tertipu. Jadi kelas di kategori ini mengukur kepatuhan pada struktur yang dimanipulasi, bukan kemampuan menemukan data tersembunyi. Kedua parser juga tidak memberi peringatan bahwa pointer root tidak menunjuk ke sel pertama hbin.

**Manipulated `[mr]-06.(1)`.** Data size value BINARY diubah menjadi 0. Kedua parser mengembalikan data kosong tanpa error atau peringatan (REG-M-006, TN untuk keduanya). Data aslinya masih ada di sel data, tetapi tidak terbaca oleh traversal biasa.

### **5.4 Ground Truth yang Tidak Independen**

Ground truth v1 disusun dengan bantuan output python-registry. Ada tiga bukti:

- **Nilai DWORD-BE.** v1 menulis 83886080, sedangkan dokumen NIST menulis 4. Angka 83886080 hanya dapat muncul dari bug python-registry di 5.2.
- **Format nilai.** 11 dari 12 expected value `[nr]-01-1` sama persis dengan `repr()` dari value python-registry, termasuk format khas Python seperti `b'none'`.
- **Timestamp.** Seluruh `expected_timestamp` v1 sama dengan output python-registry, padahal NIST tidak mendokumentasikan timestamp. Untuk 4 dari 9 hive, nilainya bahkan tersalin dari hive lain.

Ground truth yang tercemar ini berdampak dalam tiga hal. Pertama, F1 python-registry terdongkrak dari 0,966 menjadi 0,978. Kedua, bug DWORD-BE yang dimiliki kedua parser terlihat sebagai bug regipy saja. Ketiga, akurasi timestamp hive normal terlihat sempurna (22/22) untuk python-registry. Selain itu, pilot Minggu 3 mencatat regipy TP untuk REG-N-006, padahal output-nya kosong. Kesalahan pencocokan manual ini baru tertangkap oleh evaluasi otomatis.

Temuan ini sejalan dengan Horsman dan Lyle (2021): setiap expected output dalam dataset uji harus terdokumentasi dan berasal dari sumber yang dapat ditelusuri.

### **5.5 Forensic Implications**

1. **"Tidak ada error" ≠ hasil benar.** Dari semua kegagalan yang diamati, hanya kegagalan pada hive corrupted yang muncul sebagai error. Value salah, nama rusak, tree terpotong, dan data kosong muncul tanpa peringatan apa pun.
2. **Deterministik ≠ akurat.** Bug DWORD-BE kedua parser muncul identik di setiap replikasi. Reproducibility membuktikan konsistensi, bukan ketepatan.
3. **Dua parser lebih baik dari satu, tetapi tidak cukup.** Perbedaan output kedua parser menandai lima artifact bermasalah, termasuk manipulasi root key yang tidak terlihat jika hanya memakai python-registry. Namun kesalahan yang dialami kedua parser (DWORD-BE, REG-C-005, REG-M-006) tidak terlihat dari perbandingan itu.
4. **Artifact non-ASCII perlu diverifikasi.** Pencarian key berdasarkan nama pada sistem berbahasa non-Inggris berisiko false negative jika memakai regipy.
5. **Ground truth harus independen.** Expected value harus berasal dari dokumentasi atau byte data mentah, bukan dari salah satu tool yang diuji.

## **Threats to Validity**

### **6.1 Internal Validity**

- **Amandemen ground truth:** v2 disusun setelah hasil v1 diketahui.
- ***Mitigasi:*** v2 hanya memakai dokumen NIST, pemilihan artifact tidak diubah, setiap perubahan dicatat dengan sumber halaman, dan hasil kedua versi dilaporkan.
- **Klarifikasi aturan TN/FP:** aturan diperjelas setelah preregistration (3.8). Klarifikasi ini terutama memengaruhi kategori corrupted dan manipulated.
- **Pilot manual:** pencocokan manual pada pilot terbukti keliru pada satu artifact. Evaluasi utama memakai script otomatis.

### **6.2 External Validity**

- **Dataset buatan pengguna:** hive UGRD jauh lebih kecil dan sederhana dibandingkan hive sistem nyata (NTUSER.DAT, SYSTEM, SOFTWARE).
- **Satu lingkungan:** eksperimen dijalankan pada satu mesin macOS arm64. Runtime dapat berbeda pada sistem lain.

### **6.3 Construct Validity**

- **Definisi FP pada kategori manipulated** menghukum parser yang menampilkan data tersembunyi (5.3). Definisi lain dapat membalik kelas REG-M-001, REG-M-004, dan REG-M-005.
- **TN dari crash:** kategori corrupted menghasilkan TN karena parser berhenti, bukan karena parser mendeteksi kerusakan.
- **Timestamp:** tanpa acuan NIST, yang diukur adalah konsistensi antar-parser, bukan akurasi.

### **6.4 Reproducibility Threats**

- **Runtime:** angka runtime mencakup startup proses dan penulisan JSON, dan dipengaruhi kondisi I/O mesin.

## **Limitations**

### **7.1 Dataset Limitation**

Penelitian ini hanya menguji 62 artifact dari 11 hive UGRD. Tiga artifact `[nrd]-14-1` (REG-D-016 sampai REG-D-018) tidak menguji value yang di-rename oleh skenario itu. Kekurangan ini sudah ada sejak v1 dan sengaja tidak diubah agar pemilihan artifact tetap sama.

### **7.2 Ground Truth Limitation**

Dokumen NIST tidak memuat timestamp key. Pada REG-N-020, dokumen NIST menulis "Russia", sedangkan file hive berisi "Russian", dan ground truth memakai isi file hive. Hash ground truth v1 baru dicatat saat amandemen, tetapi isinya terbukti identik dengan commit 28 Oktober 2026.

### **7.3 Feature Limitation**

Transaction log (`.LOG1`, `.LOG2`) tidak diterapkan. Pemulihan record terhapus dan data di slack space tidak diuji.

### **7.4 Generalization Limitation**

Temuan ini tidak dapat digeneralisasi ke:

* Versi regipy atau python-registry yang lain.
* Parser lain, seperti Registry Explorer, RegRipper, atau Autopsy.
* Hive sistem nyata atau hive format v13.
* Kategori NIST yang tidak diuji, seperti big data, key loop, dan ambiguous encoding.

## **Conclusion**

Penelitian ini menjawab ketiga research question melalui eksperimen terkontrol pada 11 hive UGRD NIST cfreds-2017-winreg, 62 artifact test point, dua parser, dan 66 run.

- **RQ1:** Terhadap ground truth yang disusun dari dokumentasi NIST, python-registry 1.3.1 mencapai F1 **0,966** dan regipy 6.5.0 mencapai F1 **0,911**. Kedua parser sepakat pada 57 dari 62 artifact. Timestamp keduanya berbeda paling banyak 1 µs pada 2.735 key yang dibandingkan.
- **RQ2:** Inkonsistensi terkumpul pada tiga jenis artifact. Pertama, REG_DWORD_BIG_ENDIAN, yang salah dibaca oleh kedua parser. Kedua, nama key non-ASCII, yang dirusak oleh regipy. Ketiga, presisi timestamp, yang dibulatkan oleh regipy.
- **RQ3:** Kedua parser crash pada kedua hive corrupted tanpa ekstraksi parsial. Pada hive dengan root pointer yang dialihkan, regipy tetap menampilkan tree asli, sedangkan python-registry hanya menampilkan satu key. Kedua parser mengembalikan data value tersembunyi sebagai data kosong tanpa peringatan.

**Kesimpulan forensik:** Parser yang deterministik dan tidak mengeluarkan error belum tentu benar. Pada data yang diuji, sebagian besar kesalahan kedua parser muncul tanpa peringatan. Ground truth awal yang tersalin dari output python-registry juga menyembunyikan bug yang dimiliki kedua parser. Pengujian tool forensik memerlukan ground truth yang independen dari tool yang diuji, dan hasil parser untuk artifact penting perlu diverifikasi silang. Kesimpulan ini terbatas pada hive, artifact, dan versi tool yang diuji.

## **Reproducibility Package**

Penelitian ini dapat direplikasi menggunakan artifact di `DF04_Kelompok4/`:

---

Baseline + SHA-256          →  01_BASELINE/, 02_GROUND_TRUTH/baseline_sha256.txt  
                                        ↓  
Ekstraksi Parser A          →  regipy-dump (04_REGIPY_OUTPUT/)  
Ekstraksi Parser B          →  00_README/dump_pyregistry.py (05_PYREG_OUTPUT/)  
                                        ↓  
Replikasi R1–R3             →  07_ANALYSIS/run_replications.py  
                                        ↓  
Ground Truth v2             →  02_GROUND_TRUTH/build_registry_expected_v2.py  
                                        ↓  
Evaluasi v1                 →  07_ANALYSIS/evaluate_artifacts.py, compute_confusion.py  
Evaluasi v2 + Figure        →  07_ANALYSIS/run_v2_pipeline.py  
                                        ↓  
Reproducibility + Analisis  →  07_ANALYSIS/analyze_reproducibility.py, generate_step8_analysis.py  
---

**Perintah minimal untuk mereplikasi satu eksperimen representatif:**

---

\# Dari direktori DF04_Kelompok4/  
python3 -m venv .venv && source .venv/bin/activate  
pip install -r requirements.txt  
H="03_WORKING_COPY/ugrd-nr/[nr]-01-1_possible-data-types_v15/[nr]-01-1_v15.hive"  
regipy-dump "$H" -o /tmp/nr01_regipy.json                       \# parser A  
python 00_README/dump_pyregistry.py "$H" /tmp/nr01_pyregistry.json   \# parser B  
python 02_GROUND_TRUTH/build_registry_expected_v2.py              \# ground truth v2  
python 07_ANALYSIS/run_v2_pipeline.py                             \# evaluasi + figure  
---

**Expected output:** F1 python-registry = 0,9663 dan regipy = 0,9111 (`confusion_counts_v2.csv`). Selain itu, 57/62 artifact sepakat, dan 7 figure dihasilkan di `07_ANALYSIS/figures_v2/`. `run_replications.py` menulis ulang folder R1–R3, jadi jalankan script itu pada salinan repositori.  
**Requirements:** Python 3.13.x, regipy 6.5.0, python-registry 1.3.1, pandas 3.1.0, matplotlib 3.11.2 (lengkapnya di `requirements.txt`).

## **References**

Ballenthin, W. (n.d.). ***python-registry*** (Version 1.3.1) [Computer software]. [https://github.com/williballenthin/python-registry](https://github.com/williballenthin/python-registry)  
Carvey, H. (2005). The Windows Registry as a forensic resource. ***Digital Investigation**, 2*(3), 201–205. [https://doi.org/10.1016/j.diin.2005.07.003](https://doi.org/10.1016/j.diin.2005.07.003)  
Casey, E. (2013). Experimental design challenges in digital forensics. ***Digital Investigation**, 9*(3–4), 167–169. [https://doi.org/10.1016/j.diin.2013.02.002](https://doi.org/10.1016/j.diin.2013.02.002)  
Craiger, P., Swauger, J., Marberry, C., & Hendricks, C. (2006). Validation of digital forensic tools. In P. Kanellis, E. Kiountouzis, N. Kolokotronis, & D. Martakos (Eds.), ***Digital Crime and Forensic Science in Cyberspace*** (pp. 91–105). IGI Global. [https://doi.org/10.4018/978-1-59140-872-7.ch005](https://doi.org/10.4018/978-1-59140-872-7.ch005)  
Hargreaves, C., Nelson, A., & Casey, E. (2024). An abstract model for digital forensic analysis tools – A foundation for systematic error mitigation analysis. ***Forensic Science International: Digital Investigation**, 48*, 301679. [https://doi.org/10.1016/j.fsidi.2023.301679](https://doi.org/10.1016/j.fsidi.2023.301679)  
Horsman, G. (2019). Tool testing and reliability issues in the field of digital forensics. ***Digital Investigation**, 28*, 163–175. [https://doi.org/10.1016/j.diin.2019.01.009](https://doi.org/10.1016/j.diin.2019.01.009)  
Horsman, G., & Lyle, J. R. (2021). Dataset construction challenges for digital forensics. ***Forensic Science International: Digital Investigation**, 38*, 301264. [https://doi.org/10.1016/j.fsidi.2021.301264](https://doi.org/10.1016/j.fsidi.2021.301264)  
Korman, M. G. (n.d.). ***regipy*** (Version 6.5.0) [Computer software]. [https://github.com/mkorman90/regipy](https://github.com/mkorman90/regipy)  
Mee, V., Tryfonas, T., & Sutherland, I. (2006). The Windows Registry as a forensic artefact: Illustrating evidence collection for Internet usage. ***Digital Investigation**, 3*(3), 166–173. [https://doi.org/10.1016/j.diin.2006.07.001](https://doi.org/10.1016/j.diin.2006.07.001)  
Microsoft. (n.d.). ***Registry value types***. Microsoft Learn. [https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-value-types](https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-value-types)  
Morgan, T. D. (2008). Recovering deleted data from the Windows registry. ***Digital Investigation**, 5*, S33–S41. [https://doi.org/10.1016/j.diin.2008.05.002](https://doi.org/10.1016/j.diin.2008.05.002)  
National Institute of Standards and Technology. (2018a). ***NIST CFReDS: A Windows Registry dataset [cfreds-2017-winreg]*** (Version 1.10). [https://cfreds-archive.nist.gov/winreg/cfreds-2017-winreg/cfreds-2017-winreg.html](https://cfreds-archive.nist.gov/winreg/cfreds-2017-winreg/cfreds-2017-winreg.html)  
National Institute of Standards and Technology. (2018b). ***Windows Registry Forensic Tool Specification*** (Draft 2 of Version 1.0). [https://www.nist.gov/system/files/documents/2018/06/28/wrt-spec-v1.0-public-draft-2.pdf](https://www.nist.gov/system/files/documents/2018/06/28/wrt-spec-v1.0-public-draft-2.pdf)  
National Institute of Standards and Technology. (n.d.-a). ***Computer Forensic Reference Data Sets (CFReDS)***. [https://cfreds.nist.gov/](https://cfreds.nist.gov/)  
National Institute of Standards and Technology. (n.d.-b). ***Computer Forensics Tool Testing Program (CFTT)***. [https://www.nist.gov/itl/csd/secure-systems-and-applications/computer-forensics-tool-testing-program-cftt](https://www.nist.gov/itl/csd/secure-systems-and-applications/computer-forensics-tool-testing-program-cftt)  
OliveiraJr, E. (2026). Towards controlled and forensic-ready experimentation in digital forensics: Methodological challenges, principles, and a research agenda. ***Forensic Science International: Digital Investigation**, 57*, 302113. [https://doi.org/10.1016/j.fsidi.2026.302113](https://doi.org/10.1016/j.fsidi.2026.302113)  
Stoykova, R., & Franke, K. (2023). Reliability validation enabling framework (RVEF) for digital forensics in criminal investigations. ***Forensic Science International: Digital Investigation**, 45*, 301554. [https://doi.org/10.1016/j.fsidi.2023.301554](https://doi.org/10.1016/j.fsidi.2023.301554)  
Suhanov, M. (2018). ***Windows registry file format specification***. GitHub. [https://github.com/msuhanov/regf](https://github.com/msuhanov/regf)  
Wickramasekara, A., Mihiranga, T., Withanage, A., Weerasinghe, B., Breitinger, F., Sheppard, J., & Scanlon, M. (2026). AutoDFBench 1.0: A benchmarking framework for digital forensic tool testing and generated code evaluation. ***Forensic Science International: Digital Investigation**, 56*, 302055. [https://doi.org/10.1016/j.fsidi.2026.302055](https://doi.org/10.1016/j.fsidi.2026.302055)
