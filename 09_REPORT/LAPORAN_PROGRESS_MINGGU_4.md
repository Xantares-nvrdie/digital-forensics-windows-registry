# Laporan Progress Minggu 4 — DF04 Kelompok 4

**Topik Riset**: Windows Registry Forensics Menggunakan Reference Dataset (NIST CFReDS `cfreds-2017-winreg` - UGRD)  
**Operator Peneliti**: Bintang Fajar Putra Pamungkas (2405073) & Shidqi Rasyad Firjatulah (2408156)  
**Fokus Minggu 4**: Ekstraksi Hive Menggunakan Parser Kedua (`python-registry`) untuk Cross-Validation (Modul Langkah 4.1 – 4.3)  
**Tools yang Digunakan**: `regipy` (v6.5.0), `python-registry` (v1.3.1), Python 3.13 (`.venv`)  
**Status Ekstraksi**: 11 Target Hive (Normal, Deleted, Corrupted, Manipulated)

---

## 1. Ringkasan Eksekutif

Pada Minggu 4, kelompok DF04 menyelesaikan implementasi dan eksekusi **Langkah 4 (Ekstraksi Parser Kedua `python-registry`)**:
1. **Pembuatan Script Traversal (`00_README/dump_pyregistry.py`)**: Karena pustaka `python-registry` tidak memiliki antarmuka CLI bawaan seperti `regipy-dump`, dibuat script mandiri untuk melakukan recursive key traversal, ekstraksi timestamp ISO 8601 UTC, penanganan tipe data registry, dan ekspor ke JSON.
2. **Eksekusi 11 Hive Target Eksperimen**:
   - 9 hive berhasil terekstrak secara penuh (Normal, Deleted, dan Manipulated).
   - 2 hive corrupted (`[cr]-01` dan `[cr]-05`) gagal diproses; traceback error crash disimpan lengkap di `06_RAW_RESULTS/` sebagai data kegagalan forensik (tidak dihapus, sesuai modul 4.3).
3. **Ekstraksi Pasangan `regipy`**: Dijalankan pada 11 hive yang sama ke direktori `04_REGIPY_OUTPUT/` guna memastikan ketersediaan pasangan output untuk analisis komparatif (*paired comparison*).
4. **Dokumentasi Chain of Custody**: Dicatat pada [`02_GROUND_TRUTH/chain_of_custody.csv`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/02_GROUND_TRUTH/chain_of_custody.csv) (baris ke-19) untuk aksi `mass_cross_validation_extraction`.

---

## 2. Metodologi Script Traversal (`dump_pyregistry.py`)

Script traversal [`00_README/dump_pyregistry.py`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/00_README/dump_pyregistry.py) dirancang dengan prinsip forensic soundness:
- **Inisialisasi Hive**: Menggunakan `Registry.Registry(src)` yang memvalidasi header file `regf`.
- **Recursive Traversal (`walk`)**: Menelusuri seluruh hierarki subkey mulai dari root node (`reg.root()`).
- **Penanganan Tipe Data**: Nilai biner (`REG_BINARY`, dll.) dikonversi ke format string heksadesimal (`hex()`), sedangkan tipe numerik/string diserialisasi ke representasi string.
- **Error Isolation**: Error pada pembacaan value atau subkey tertentu ditangkap secara lokal (`__ERROR__` / `__SUBKEY_ERROR__`) sehingga proses parsing tidak terputus di tengah jalan.
- **Ekspor JSON**: Seluruh struktur tersimpan dalam format array JSON terstruktur di `05_PYREG_OUTPUT/`.

---

## 3. Hasil Ekstraksi per Hive (11 Hive Target)

| Kategori | Nama Hive | Status `python-registry` | Record Key | Status `regipy` | Record Key | Keterangan & Log Error |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Normal** | `[nr]-01-1_v15.hive` | **SUCCESS** | 2 | **SUCCESS** | 2 | Multi-tipe data registry |
| **Normal** | `[nr]-02-1_v15.hive` | **SUCCESS** | 16 | **SUCCESS** | 16 | Hierarki tree berjenjang |
| **Normal** | `[nr]-07-1_v15.hive` | **SUCCESS** | 9 | **SUCCESS** | 9 | Karakter multilingual non-ASCII |
| **Deleted** | `[nrd]-01-1_v15.hive` | **SUCCESS** | 541 | **SUCCESS** | 541 | Subkey aktif tetap terekstrak |
| **Deleted** | `[nrd]-04-1_v15.hive` | **SUCCESS** | 543 | **SUCCESS** | 543 | Value 16KB deleted terisolasi |
| **Deleted** | `[nrd]-08-1_v15.hive` | **SUCCESS** | 543 | **SUCCESS** | 543 | Modified value data |
| **Deleted** | `[nrd]-14-1_v15.hive` | **SUCCESS** | 543 | **SUCCESS** | 543 | Renamed value data |
| **Corrupted** | `[cr]-01_v15.hive` | **FAILED (Recorded)** | 0 | **FAILED (Recorded)** | 0 | `ParseException: Invalid HBIN ID` / `ConstError` |
| **Corrupted** | `[cr]-05_v15.hive` | **FAILED (Recorded)** | 0 | **FAILED (Recorded)** | 0 | `ParseException: Invalid REGF ID` / `ConstError` |
| **Manipulated** | `[mr]-01.(1)_v15.hive` | **SUCCESS (Anomali)** | **1** | **SUCCESS** | **542** | Root key pointer redirect (anti-forensics) |
| **Manipulated** | `[mr]-06.(1)_v15.hive` | **SUCCESS** | 543 | **SUCCESS** | 543 | Value data offset tampering |

---

## 4. Temuan Penting & Bukti Kegagalan Forensik

1. **Hive Corrupted (`[cr]-01` & `[cr]-05`)**:
   - Sesuai aturan Langkah 4.3 modul: *"Jika parser crash pada corrupted hive, simpan traceback/log sebagai hasil failure; jangan menghapus kasus tersebut."*
   - Pada `[cr]-01`, blok hive bin tempat root key berada sengaja dirusak sehingga `python-registry` crash saat inisialisasi `reg.root()`.
   - Pada `[cr]-05`, 4-byte pertama file header `regf` dirusak sehingga parser langsung membatalkan proses pada konstruktor awal.
   - Seluruh traceback disimpan di `06_RAW_RESULTS/[cr]-01_v15_pyregistry_run.txt` dan `06_RAW_RESULTS/[cr]-05_v15_pyregistry_run.txt`.
2. **Temuan Anomali Struktural pada `[mr]-01.(1)`**:
   - Pada hive dengan manipulasi pointer root key, `python-registry` hanya membaca 1 key record (hanya subkey yang disamarkan sebagai root), sedangkan `regipy` membaca 542 subkey di bawahnya.
   - Temuan ini menjadi data empiris primer untuk menjawab **RQ3** pada dokumen desain eksperimen kelompok.

---

## 5. Dokumentasi Chain of Custody (CoC) Minggu 4

Tercatat pada baris ke-19 [`02_GROUND_TRUTH/chain_of_custody.csv`](file:///Users/Xantares/WORKZEN/Digital%20Forensics/DF04_Kelompok4/02_GROUND_TRUTH/chain_of_custody.csv):
- **Timestamp**: `2026-11-11 21:28`
- **Action**: `mass_cross_validation_extraction`
- **From / To**: `03_WORKING_COPY` -> `04_REGIPY_OUTPUT`, `05_PYREG_OUTPUT`, `06_RAW_RESULTS`
- **Operator**: Bintang Fajar Putra Pamungkas
- **Notes**: Ekstraksi massal 11 hive menggunakan python-registry & regipy; pencatatan traceback kegagalan corrupted hives.

