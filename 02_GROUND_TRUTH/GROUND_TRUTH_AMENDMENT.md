# Amandemen Ground Truth AMD-01

**Kelompok:** DF04 Kelompok 4
**Tanggal:** 2026-12-01
**File lama (v1, tidak diubah):** `02_GROUND_TRUTH/registry_expected.csv` (GT-01)
**File baru (v2):** `02_GROUND_TRUTH/registry_expected_v2.csv` (GT-02), dibuat oleh `02_GROUND_TRUTH/build_registry_expected_v2.py`

## 1. Alasan

Audit pada 2026-12-01 menemukan bahwa sebagian isi v1 tidak berasal dari dokumentasi NIST, padahal entri CoC 2026-10-28 12:18 menyebut "cataloged 62 expected test points from NIST GT PDF".

- **`expected_value`.** 11 dari 12 nilai `[nr]-01-1` sama persis dengan `repr()` dari `value()` python-registry 1.3.1, termasuk nilai yang salah. Dokumen NIST (hlm. 12) menulis `"VALUE 0x05 (DWORD-BE)" = hex(5):00,00,00,04`, yaitu 4 dalam big-endian. Byte inline di vk cell hive juga `00 00 00 04`. python-registry membaca 4 byte field *data type* (`05 00 00 00`) sehingga menghasilkan 83886080, dan nilai inilah yang tertulis di v1.
- **`expected_timestamp`.** Dokumen NIST tidak memuat timestamp last-written key. Nilai di v1 sama dengan output python-registry. Untuk 4 dari 9 hive (`[nrd]-01-1`, `[nrd]-14-1`, `[mr]-01.(1)`, `[mr]-06.(1)`), nilainya tidak ada di hive itu sendiri: disalin dari hive lain atau tidak cocok dengan key mana pun.
- **REG-M-006.** v1 menunjuk `VALUE 0x01 (SZ)` dan "data offset". File NIST `[mr]-06.(1)_v15.hive.txt` menunjuk `VALUE 0x03 (BINARY)` dengan data size 0x0B → 0x00. Masalah ini sudah dicatat di laporan Minggu 5 tetapi belum diputuskan.

Modul Langkah 2.3 menyatakan: *"Isi NA jika ground truth tidak memberikan field tertentu; jangan mengisi berdasarkan output parser."*

## 2. Aturan amandemen

1. v1 tidak diedit. v1 tetap menjadi ground truth hasil preregistration dan hasilnya tetap dilaporkan.
2. v2 disusun dari nol hanya dari dokumen NIST (E005) dan file `.hive.txt` NIST, tanpa menyalin v1 lalu menambalnya.
3. Field yang tidak didokumentasikan NIST diisi `NA`.
4. `artifact_id`, `category`, `hive_file`, `key_path`, dan `expected_status` dipertahankan sama dengan v1 agar v1 dan v2 bisa dibandingkan per baris. Semuanya sudah diperiksa terhadap dokumen NIST dan tidak bertentangan.
5. Tidak ada field yang diubah berdasarkan output parser. Logika evaluasi (`evaluate_artifacts.py`, `compute_confusion.py`) tidak diubah.
6. Pemeriksaan silang dokumen NIST terhadap byte file hive NIST dilakukan dengan pencarian byte, bukan dengan parser (`registry_expected_v2_crosscheck.csv`). Hasilnya 47/47 expected value ditemukan di byte hive.

## 3. Daftar perubahan

| No | Artifact | Field | v1 | v2 | Sumber NIST | Pengaruh ke klasifikasi |
|---|---|---|---|---|---|---|
| 1 | REG-N-006 | expected_value | `83886080` | `4` | §2.2.1 hlm. 12, `hex(5):00,00,00,04` | python-registry TP → FP |
| 2 | REG-D-014 | expected_value | `83886080` | `4` | §2.1.2 hlm. 5 (base hive) + §2.2.1 hlm. 12; §2.3.8 tidak mengubah value ini | python-registry TP → FP |
| 3 | REG-M-006 | value_name, notes | `VALUE 0x01 (SZ)`, "data offset modified" | `VALUE 0x03 (BINARY)`, "data size 0x0B → 0x00 (@0x12A8)" | §2.1.4 hlm. 10 "Hide data of a value (1)"; `[mr]-06.(1)_v15.hive.txt` | kedua parser FP → TN |
| 4 | REG-D-006 | value_name | `VVV…(30 V)...VV-16383` (placeholder) | nama lengkap 16.383 karakter (`V`×16377 + `-16383`) | §2.2.5 hlm. 18 (script Type 2); §2.3.4 hlm. 26 | tetap TN. Di v1 nama placeholder tidak mungkin cocok, sehingga TN terjamin. Di v2 artifact ini benar-benar diuji. |
| 5 | REG-N-008 | expected_value | list MULTI_SZ dengan `''` di akhir | tanpa `''` di akhir | §2.2.1 hlm. 12, `hex(7)` berisi 3 string | tidak berubah (evaluator mengabaikan `''` di akhir) |
| 6 | 45 artifact | expected_timestamp | timestamp dari output parser | `NA` | NIST tidak mendokumentasikan timestamp key | metrik timestamp tidak lagi dilaporkan sebagai akurasi |
| 7 | 62 artifact | source_reference, notes | "NIST CFReDS UGRD-xx" | bagian, halaman, dan nilai heks NIST per baris | — | tidak ada |

## 4. Inkonsistensi di dokumen NIST

REG-N-020: dokumen NIST hlm. 20 menulis `"Здравствуйте" = "Здравствуйте : Russia"` dan `@ = "Russia"`. File hive `[nr]-07-1_v15.hive` dari NIST berisi `Здравствуйте : Russian` + NULL (UTF-16LE), dan string `Russia` + NULL tidak ditemukan. v2 memakai nilai di file dataset NIST (`Russian`, sama dengan v1). Pemilihan ini adalah keputusan operator dan dicatat terbuka di sini.

## 5. Dampak ke hasil

| Parser | Versi GT | TP | FP | FN | TN | Precision | Recall | F1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| python-registry 1.3.1 | v1 | 45 | 1 | 1 | 15 | 0,9783 | 0,9783 | 0,9783 |
| python-registry 1.3.1 | v2 | 43 | 2 | 1 | 16 | 0,9556 | 0,9773 | 0,9663 |
| regipy 6.5.0 | v1 | 41 | 6 | 3 | 12 | 0,8723 | 0,9318 | 0,9011 |
| regipy 6.5.0 | v2 | 41 | 5 | 3 | 13 | 0,8913 | 0,9318 | 0,9111 |

- Kesepakatan klasifikasi antar-parser naik dari 55/62 (88,7%) menjadi 57/62 (91,9%).
- 4 dari 124 baris (artifact × tool) berubah klasifikasi (`07_ANALYSIS/gt_v1_v2_comparison.csv`).
- REG_DWORD_BIG_ENDIAN salah dibaca oleh **kedua** parser: regipy memberi `""` dan python-registry memberi 83886080. Nilai yang benar adalah 4. Klaim di laporan Minggu 5–8 bahwa python-registry membaca nilai ini dengan benar tidak berlaku lagi.
- Disagreement yang tersisa (REG-N-019, REG-D-015, REG-M-001, REG-M-004, REG-M-005) tidak terpengaruh amandemen.

## 6. Yang tidak berubah

- Baseline (E001–E005), working copy, semua output JSON parser, log run, dan replikasi R1–R3.
- `registry_expected.csv` (v1) dan seluruh file hasil v1 di `07_ANALYSIS/`.
- Aturan klasifikasi di `00_README/EXPERIMENTAL_DESIGN.md` dan logika script evaluasi.

## 7. Keterbatasan

- v2 disusun setelah hasil v1 diketahui. Risiko bias dikurangi dengan aturan di bagian 2: hanya dokumen NIST yang dipakai, dan pemilihan artifact tidak diubah.
- REG-D-016 sampai REG-D-018 di `[nrd]-14-1` tidak menguji value yang di-rename oleh skenario itu (`VEEEE 0x07 (MULTI_SZ)` dan `TEEE 2`). Kekurangan ini sudah ada sejak v1 dan sengaja tidak diubah supaya jumlah dan pemilihan artifact tetap sama.
- Hash v1 baru dicatat pada amandemen ini, bukan saat dibuat. Integritasnya dibuktikan lewat commit Git `d12257a` (2026-10-28 12:54) dan salinan Drive `Week 2/registry_expected.csv`, yang isinya identik.
