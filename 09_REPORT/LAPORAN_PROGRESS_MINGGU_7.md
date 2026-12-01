# Laporan Progress Minggu 7 — DF04 Kelompok 4

**Topik Riset**: Windows Registry Forensics Menggunakan Reference Dataset (NIST CFReDS `cfreds-2017-winreg` - UGRD)  
**Operator Peneliti**: Bintang Fajar Putra Pamungkas (2405073) & Shidqi Rasyad Firjatulah (2408156)  
**Fokus Minggu 7**: Replikasi Ekstraksi, Pengujian Stabilitas Deterministik, Runtime Benchmark, dan Validasi Hash Kanonik (Modul Langkah 7.1 – 7.4)  
**Tools yang Diuji**: `regipy` (v6.5.0) vs `python-registry` (v1.3.1), Python 3.13 Virtual Environment (`.venv`)  
**Lingkungan Eksekusi**: macOS Darwin arm64 (Apple Silicon)

---

## 1. Ringkasan Eksekutif

Pada Minggu 7, eksperimen berfokus penuh pada pemenuhan **Langkah 7 (Pengujian Stabilitas & Replikasi)** dan **Quality Gate Validasi & Reproducibility (Bobot 15% pada Rubrik Penilaian Modul)**.

| Komponen Pengujian | Target Modul | Realisasi Minggu 7 | Status |
| :--- | :--- | :--- | :---: |
| **Cakupan Skenario Kasus** | Minimal 10 hive/kasus representative | Seluruh 11 hive (Normal, Deleted, Corrupted, Manipulated) | **Terpenuhi (100%)** |
| **Jumlah Replikasi** | Minimal 3x replikasi identik | 3 Run (R1, R2, R3) × 11 hive × 2 parser = **66 Total Run** | **Terpenuhi (100%)** |
| **Verifikasi Integritas Input** | Input hash identik dengan baseline | Hash SHA-256 working copy stabil sebelum & sesudah run (66/66 cocok) | **Terpenuhi (100%)** |
| **Struktur Folder Replikasi** | Folder R1, R2, R3 terpisah | `04_REGIPY_OUTPUT/{R1,R2,R3}/`, `05_PYREG_OUTPUT/{R1,R2,R3}/`, `06_RAW_RESULTS/{R1,R2,R3}/` | **Terpenuhi (100%)** |
| **Dokumentasi Hash Output** | File `output_json_sha256.txt` | 72 file JSON dihitung SHA-256 secara komprehensif | **Terpenuhi (100%)** |
| **Analisis Reproducibility** | Hash teks & Canonical JSON comparison | 100% output deterministik pada run sukses; konsistensi error pada run gagal | **Terpenuhi (100%)** |
| **Pencatatan Run Log & CoC** | Runtime, return code, error log, CoC | Tersimpan di `06_RAW_RESULTS/replication_run_log.csv` & CoC Ground Truth | **Terpenuhi (100%)** |

---

## 2. Metodologi Pelaksanaan (Langkah 7.1 – 7.4)

Pengujian replikasi diotomatisasi melalui script [`07_ANALYSIS/run_replications.py`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/07_ANALYSIS/run_replications.py) dan dianalisis melalui [`07_ANALYSIS/analyze_reproducibility.py`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/07_ANALYSIS/analyze_reproducibility.py) dengan prosedur forensik berikut:

1. **Jaminan Integritas Input (Forensic Soundness)**:
   - Sebelum proses parsing dimulai pada setiap run, hash SHA-256 dari file hive di `03_WORKING_COPY/` dihitung (`sha256_before`).
   - Hash tersebut dicocokkan dengan master baseline di `01_BASELINE/` (`baseline_sha256.txt`).
   - Setelah proses parsing selesai, hash SHA-256 working copy dihitung kembali (`sha256_after`) untuk memastikan tools parser beroperasi secara murni *read-only* tanpa memodifikasi bukti kerja sedikit pun.
2. **Isolasi Folder Output**:
   - Dibuat struktur subdirektori independen: `04_REGIPY_OUTPUT/R{1..3}/` dan `05_PYREG_OUTPUT/R{1..3}/`.
   - File log output CLI, stdout, dan stderr (termasuk full failure traceback) disimpan per-run di `06_RAW_RESULTS/R{1..3}/`.
3. **Pengukuran Waktu Eksekusi (High-Resolution Wall-Clock Runtime)**:
   - Waktu proses diukur menggunakan `time.perf_counter()` dari inisiasi pemanggilan proses biner parser hingga penutupan file deskriptor output.
4. **Analisis Komparasi Ganda (Textual Hash vs. Canonical JSON)**:
   - Sesuai ketentuan Langkah 7.3: untuk mengantisipasi perbedaan hash akibat urutan penulisan *key-value pair* (formatting jitter), dilakukan **Canonical Comparison** dengan meng-serialize ulang struktur JSON menggunakan kunci terurut alfabetis (`json.dumps(obj, sort_keys=True, ensure_ascii=False)`).

---

## 3. Hasil Pengujian Stabilitas & Reproducibility (Langkah 7.2 – 7.3)

Hasil evaluasi ringkas terhadap 66 run replikasi (tersimpan di [`07_ANALYSIS/reproducibility_summary.csv`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/07_ANALYSIS/reproducibility_summary.csv)):

| Tool | Hive File | Kategori | Total Run | Status Hasil | Text Hash Identik? | Canonical Match? | Status Reproducibility |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| `regipy` | `[nr]-01-1_v15.hive` | normal | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |
| `regipy` | `[nr]-02-1_v15.hive` | normal | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |
| `regipy` | `[nr]-07-1_v15.hive` | normal | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |
| `regipy` | `[nrd]-01-1_v15.hive` | deleted | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |
| `regipy` | `[nrd]-04-1_v15.hive` | deleted | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |
| `regipy` | `[nrd]-08-1_v15.hive` | deleted | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |
| `regipy` | `[nrd]-14-1_v15.hive` | deleted | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |
| `regipy` | `[cr]-01_v15.hive` | corrupted | 3 | **3 FAILED** | NA | NA | **consistent_failure** |
| `regipy` | `[cr]-05_v15.hive` | corrupted | 3 | **3 FAILED** | NA | NA | **consistent_failure** |
| `regipy` | `[mr]-01.(1)_v15.hive` | manipulated | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |
| `regipy` | `[mr]-06.(1)_v15.hive` | manipulated | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |
| `python-registry` | `[nr]-01-1_v15.hive` | normal | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |
| `python-registry` | `[nr]-02-1_v15.hive` | normal | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |
| `python-registry` | `[nr]-07-1_v15.hive` | normal | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |
| `python-registry` | `[nrd]-01-1_v15.hive` | deleted | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |
| `python-registry` | `[nrd]-04-1_v15.hive` | deleted | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |
| `python-registry` | `[nrd]-08-1_v15.hive` | deleted | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |
| `python-registry` | `[nrd]-14-1_v15.hive` | deleted | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |
| `python-registry` | `[cr]-01_v15.hive` | corrupted | 3 | **3 FAILED** | NA | NA | **consistent_failure** |
| `python-registry` | `[cr]-05_v15.hive` | corrupted | 3 | **3 FAILED** | NA | NA | **consistent_failure** |
| `python-registry` | `[mr]-01.(1)_v15.hive` | manipulated | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |
| `python-registry` | `[mr]-06.(1)_v15.hive` | manipulated | 3 | 3 OK | YES (1) | YES (1) | **reproducible** |

### Temuan Utama Stabilitas:
1. **Reproducibility Rate 100%**:
   - Seluruh run yang sukses (27 run `regipy` dan 27 run `python-registry`) menghasilkan file JSON dengan nilai hash SHA-256 yang **persis identik** antar replikasi R1, R2, dan R3, serta cocok 100% secara kanonik dengan output pilot awal (R0).
   - Ini membuktikan bahwa kedua parser bersifat **sepenuhnya deterministik** (tidak dipengaruhi oleh state memory acak atau urutan proses sistem operasi).
2. **Konsistensi Kegagalan (Consistent Failures)**:
   - Sesuai prinsip Langkah 4.3 dan 7.4, kasus kegagalan pada `[cr]-01` dan `[cr]-05` **tidak dihapus**.
   - Kedua parser secara konsisten gagal 3 dari 3 kali dengan pesan eksepsi identik:
     * `regipy`: Melempar `construct.core.ConstError` (kegagalan pembacaan struktur header/bin tetap).
     * `python-registry`: Melempar `RegistryParse.ParseException` (`Invalid HBIN ID` pada `[cr]-01` dan `Invalid REGF ID` pada `[cr]-05`).
   - Tidak ada anomali fluktuatif (*intermittent bugs* atau *heisenbugs*).

---

## 4. Benchmark Efisiensi Runtime & Analisis Kinerja (Langkah 7.4)

Pencatatan runtime dari 66 run menghasilkan sebaran kinerja pemrosesan sebagai berikut:

| Tool | Kategori Hive | Median Runtime (detik) | Minimum (detik) | Maksimum (detik) | Deviasi / Stabilitas |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **regipy** | Normal (`[nr]`) | **0.1116 s** | 0.1054 s | 0.2581 s | Sangat stabil |
| **regipy** | Deleted (`[nrd]`) | **1.7723 s** | 1.7104 s | 1.8324 s | Sangat konsisten (~1.7s) |
| **regipy** | Corrupted (`[cr]`) | **0.1084 s** | 0.1035 s | 0.1124 s | Fail-fast seketika |
| **regipy** | Manipulated (`[mr]`) | **1.7559 s** | 1.7396 s | 1.7748 s | Stabil |
| **python-registry** | Normal (`[nr]`) | **0.0325 s** | 0.0315 s | 0.0363 s | Ekstrem cepat (~30 ms) |
| **python-registry** | Deleted (`[nrd]`) | **14.3041 s** | 14.1266 s | 15.6085 s | Fluktuasi kecil (~14.3s) |
| **python-registry** | Corrupted (`[cr]`) | **0.0480 s** | 0.0362 s | 0.0719 s | Fail-fast seketika |
| **python-registry** | Manipulated (`[mr]`) | **7.2124 s** | 0.0336 s | 14.5742 s | Bergantung ukuran tree |

### Wawasan Analisis Kinerja:
- **Throughput Hive Besar (Deleted & Manipulated)**:
  `regipy` rata-rata menyelesaikan ekstraksi hive 543 subkeys dalam **~1.75 detik**, sedangkan `python-registry` membutuhkan waktu **~14.30 detik** (~8.2x hingga 8.4x lebih lambat). Hal ini disebabkan oleh overhead abstraksi rekursif Python murni pada `python-registry` dibandingkan parser biner teroptimasi pada library `construct` milik `regipy`.
- **Throughput Hive Kecil (Normal)**:
  Pada hive kecil (<20 key records), `python-registry` unggul tipis (**0.032 detik** vs **0.111 detik**) karena startup overhead CLI click/formatting pada `regipy`.

---

## 5. Dokumentasi Chain of Custody (CoC) Minggu 7

Pembaruan log rantai penanganan bukti telah dicatat secara formal pada [`02_GROUND_TRUTH/chain_of_custody.csv`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/02_GROUND_TRUTH/chain_of_custody.csv) dan [`02_GROUND_TRUTH/CHAIN_OF_CUSTODY.md`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/02_GROUND_TRUTH/CHAIN_OF_CUSTODY.md):

- **Timestamp**: `2026-11-11 22:14`
- **Evidence ID**: `E001-W1..E004-W1` (Working copy 11 hive)
- **Action**: `replication_stability_testing`
- **From / To**: `03_WORKING_COPY` -> `04_REGIPY_OUTPUT/{R1-R3}; 05_PYREG_OUTPUT/{R1-R3}; 06_RAW_RESULTS/replication_run_log.csv`
- **Hash / Verifikasi**:
  * Input: `66/66 matches baseline`
  * `replication_run_log.csv`: `sha256=e1d31f94d767c97cd39da817cec78ba8a46993f6a17c54ff9375dd59f0246565`
  * `output_json_sha256.txt`: `sha256=44589cd22cf65eef9e398a54914a402891f1b835bac524a5f52996d8dbfc2038`
  * `reproducibility_summary.csv`: `sha256=b5f9943e374e51c3b2c2a20d583bb1d9933764798fa4592b48bfc4ef0088a769`
- **Operator**: Bintang Fajar Putra Pamungkas
- **Notes**: Memvalidasi stabilitas replikasi 3x deterministik pada 66 run dan konsistensi crash log pada hive corrupted.

---

## 6. Keterbatasan Riset Minggu 7

1. Pengukuran runtime dilakukan pada lingkungan sistem operasi macOS (Darwin arm64) dalam satu arsitektur perangkat keras tunggal; variasi I/O disk SSD dapat sedikit memengaruhi waktu wall-clock jika diuji di sistem Windows atau Linux.
2. Pengujian replikasi membuktikan bahwa tool bersifat deterministik (menghasilkan output identik ketika diberi input identik), namun **reproducibility tidak menjamin akurasi kebenaran data** (sebagaimana bug DWORD-BE pada regipy yang secara konsisten dan reproducible selalu salah menghasilkan string kosong).

