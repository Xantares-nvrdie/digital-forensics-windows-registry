# 00_README · Lingkungan, Tools, dan Desain Eksperimen

Ringkasan proyek, hasil, dan cara replikasi ada di [README utama](../README.md).

## Isi folder

| File | Isi |
|---|---|
| [`EXPERIMENTAL_DESIGN.md`](EXPERIMENTAL_DESIGN.md) | Research question, matriks eksperimen, data dictionary, dan preregistration (Minggu 2) |
| [`tool_versions.txt`](tool_versions.txt) | Versi Python dan library yang dicatat pada 28 Oktober 2026 |
| [`dump_pyregistry.py`](dump_pyregistry.py) | Traversal rekursif python-registry ke JSON (modul Langkah 4.1) |

## Lingkungan

- **OS:** macOS (Darwin arm64)
- **Python:** 3.13.7, virtual environment `.venv`

| Tool | Versi | Peran |
|---|---|---|
| regipy | 6.5.0 | Parser A (CLI `regipy-dump`, `regipy-parse-header`) |
| python-registry | 1.3.1 | Parser B, dijalankan lewat `dump_pyregistry.py` |
| pandas | 3.1.0 | Evaluasi dan perhitungan metrik |
| click, tabulate | 8.5.0, 0.10.0 | Dependensi CLI regipy |
| matplotlib | 3.11.2 | Figure |
| reportlab | 5.1.2 | PDF laporan amandemen |

Daftar lengkap dependensi ada di [`requirements.txt`](../requirements.txt). Uji instalasi Minggu 1 memakai regipy 6.4.0 dan pandas 3.0.6. Versi dinaikkan sebelum pilot dan tidak berubah selama eksperimen.

## Smoke test (28 Oktober 2026, `[nr]-02-1_v15.hive`)

| Perintah | Hasil |
|---|---|
| `regipy-parse-header` | Signature `regf` terbaca |
| `regipy-dump` | Dump subkey berhasil |
| `python dump_pyregistry.py <hive> <out.json>` | 16 key record ditulis ke JSON |
