"""Menyusun ground truth amandemen (v2) HANYA dari dokumentasi resmi NIST.

Jalankan dari folder DF04_Kelompok4:
    .venv/bin/python 02_GROUND_TRUTH/build_registry_expected_v2.py

Sumber yang dipakai:
  * 02_GROUND_TRUTH/cfreds-2017-winreg.pdf (E005, NIST CFReDS, dokumen v1.10). Halaman ditulis
    sebagai nomor halaman cetak ("hlm.") pada footer dokumen.
  * File catatan NIST per hive: 01_BASELINE/ugrd-cr/*/[cr]-0X_v15.hive.txt dan
    01_BASELINE/ugrd-mr/*/[mr]-0X.(1)_v15.hive.txt (bagian dari arsip baseline E003/E004).

Aturan penyusunan (modul Langkah 2.3):
  * Nilai TIDAK diambil dari output parser mana pun.
  * Field yang tidak didokumentasikan NIST diisi NA. NIST tidak mendokumentasikan
    timestamp last-written key, sehingga seluruh expected_timestamp = NA.
  * artifact_id, category, hive_file, dan pemilihan artifact sama dengan v1 agar v1 dan v2
    dapat dibandingkan baris per baris. Hanya isi field yang dikoreksi.
  * Format expected_value mengikuti format yang dibaca evaluate_artifacts.py:
    b'..' = byte data (hex dari NIST ditulis sebagai literal bytes), [..] = REG_MULTI_SZ,
    selain itu string/angka desimal.

Output:
  02_GROUND_TRUTH/registry_expected_v2.csv
  02_GROUND_TRUTH/registry_expected_v2_crosscheck.csv  (pemeriksaan silang dokumen NIST vs byte hive)
"""
import csv
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "02_GROUND_TRUTH", "registry_expected_v2.csv")
OUT_CHECK = os.path.join(BASE, "02_GROUND_TRUTH", "registry_expected_v2_crosscheck.csv")
FIELDS = ["artifact_id", "category", "hive_file", "key_path", "value_name", "expected_value",
          "expected_timestamp", "expected_status", "source_reference", "notes"]

DOC = "NIST cfreds-2017-winreg v1.10"
S_NR01 = f"{DOC} §2.2.1 hlm.12 ([nr]-01-1 .REG)"
S_NR02 = f"{DOC} §2.2.2 hlm.13 ([nr]-02-1 .REG)"
S_NR04 = f"{DOC} §2.2.4 hlm.16 ([nr]-04-1 .REG)"
S_NR05 = f"{DOC} §2.2.5 hlm.17-18 ([nr]-05-1 .REG; nama value: [nr]-05-2 hlm.18)"
S_NR07 = f"{DOC} §2.2.7 hlm.20 ([nr]-07-1 .REG)"
S_NRD_BASE = f"{DOC} §2.1.2 Fig.2 hlm.5 (base hive = semua tipe NR)"
S_NRD01 = f"{DOC} §2.3.1 hlm.25 ([nrd]-01-1 .REG)"
S_NRD04 = f"{DOC} §2.3.4 hlm.26-27 ([nrd]-04-1 .REG)"
S_NRD08 = f"{DOC} §2.3.8 hlm.28 ([nrd]-08-1 .REG)"
S_NRD14 = f"{DOC} §2.3.14 hlm.31 ([nrd]-14-1 .ps1)"
S_CR = f"{DOC} §2.1.3 hlm.6-7"
S_CR01 = f"{S_CR}, §2.4.1 hlm.33; [cr]-01_v15.hive.txt"
S_CR05 = f"{S_CR}, §2.4.5 hlm.33; [cr]-05_v15.hive.txt"
S_MR_BASE = f"{DOC} §2.1.4 Fig.6 hlm.8 (base hive = semua tipe NR)"
S_MR01 = f"{DOC} §2.1.4 hlm.9 'Hide a root key (1)', §2.5.1.1 hlm.34; [mr]-01.(1)_v15.hive.txt"
S_MR06 = f"{DOC} §2.1.4 hlm.10 'Hide data of a value (1)', §2.5.1.6 hlm.34; [mr]-06.(1)_v15.hive.txt"

NA = "NA"
DT = "ROOT\\0x01_TYPE1_DATA-TYPES"
TREE = "ROOT\\0x02_TYPE1_TREE"
NONASCII = "ROOT\\0x07_TYPE1_NON-ASCII"
# §2.2.5 Type (2): nama value = 'V' x 16377 + '-16383' (16.383 karakter). Type (1) .REG hanya menulis
# "VVVVV…(skip)…VVVVV-16383"; konstruksi lengkapnya diambil dari script Type (2) pada halaman yang sama.
V_NAME = "V" * 16377 + "-16383"

# Nilai dari [nr]-01-1 .REG (hlm.12), dipakai ulang oleh hive NRD/MR karena base hive-nya berisi semua tipe NR.
NR01 = {
    "VALUE 0x00 (NONE)": ("b'none'", "hex(0):6E,6F,6E,65"),
    "VALUE 0x01 (SZ)": ("UTF-16LE NULL-terminated string", "\"UTF-16LE NULL-terminated string\""),
    "VALUE 0x02 (EXP_SZ)": ("%SystemRoot%", "hex(2): UTF-16LE '%SystemRoot%' + NULL"),
    "VALUE 0x03 (BINARY)": ("b'binary data'", "hex(3):62,69,6E,61,72,79,20,64,61,74,61"),
    "VALUE 0x04 (DWORD-LE)": ("4", "hex(4):04,00,00,00 (little-endian = 4)"),
    "VALUE 0x05 (DWORD-BE)": ("4", "hex(5):00,00,00,04 (big-endian = 4)"),
    "VALUE 0x06 (LINK)": ("Symbolic link", "hex(6): UTF-16LE 'Symbolic link' + NULL"),
    "VALUE 0x07 (MULTI_SZ)": ("['REG_MULTI_SZ_1', 'REG_MULTI_SZ_2', 'REG_MULTI_SZ_3']",
                              "hex(7): 3 string UTF-16LE, masing-masing diakhiri NULL"),
    "VALUE 0x08 (RES_LIST)": ("b'resource_list'", "hex(8):72,65,73,6F,75,72,63,65,5F,6C,69,73,74"),
    "VALUE 0x09 (RES_DESC)": ("b'resource_descriptor'", "hex(9):72,65,...,6F,72 ('resource_descriptor')"),
    "VALUE 0x0A (REQ_LIST)": ("b'requirements_list'", "hex(A):72,65,...,73,74 ('requirements_list')"),
    "VALUE 0x0B (QWORD-LE)": ("8", "hex(B):08,00,00,00,00,00,00,00 (little-endian = 8)"),
}
# [nr]-02-1 .REG (hlm.13): default value (@) bertipe BINARY ("hex:").
TREE_VAL = {"Node_1": "b'\\x01'", "Node_1\\Node_1-1": "b'\\x01\\x01'", "Node_1\\Node_1-2": "b'\\x01\\x02'",
            "Node_2": "b'\\x02'", "Node_2\\Node_2-1": "b'\\x02\\x01'"}


def nr01(aid, cat, hive, vname, status, src, note):
    val, raw = NR01[vname]
    return [aid, cat, hive, DT, vname, val, NA, status, src, f"{note}; NIST: {raw}"]


def tree(aid, cat, hive, node, src, note):
    return [aid, cat, hive, f"{TREE}\\{node}", "(default)", TREE_VAL[node], NA, "ACTIVE", src,
            f"{note}; NIST: @ = hex:{TREE_VAL[node][2:-1].replace(chr(92) + 'x', ',').lstrip(',')}"]


def nonascii(aid, cat, hive, name, lang, src, note):
    return [aid, cat, hive, f"{NONASCII}\\{name}", name, f"{name} : {lang}", NA, "ACTIVE", src, note]


NR1, NR2, NR7 = "[nr]-01-1_v15.hive", "[nr]-02-1_v15.hive", "[nr]-07-1_v15.hive"
D1, D4, D8, D14 = "[nrd]-01-1_v15.hive", "[nrd]-04-1_v15.hive", "[nrd]-08-1_v15.hive", "[nrd]-14-1_v15.hive"
C1, C5 = "[cr]-01_v15.hive", "[cr]-05_v15.hive"
M1, M6 = "[mr]-01.(1)_v15.hive", "[mr]-06.(1)_v15.hive"
RUSSIAN_NOTE = ("Dokumen NIST hlm.20 menulis 'Здравствуйте : Russia'; byte UTF-16LE pada hive NIST berisi "
                "'Здравствуйте : Russian' + NULL (pemeriksaan byte, bukan output parser). Dipakai nilai pada file "
                "dataset NIST; ketidakkonsistenan dokumen dicatat di GROUND_TRUTH_AMENDMENT.md")

ROWS = [
    # ---------------- normal ----------------
    nr01("REG-N-001", "normal", NR1, "VALUE 0x00 (NONE)", "ACTIVE", S_NR01, "REG_NONE"),
    nr01("REG-N-002", "normal", NR1, "VALUE 0x01 (SZ)", "ACTIVE", S_NR01, "REG_SZ"),
    nr01("REG-N-003", "normal", NR1, "VALUE 0x02 (EXP_SZ)", "ACTIVE", S_NR01, "REG_EXPAND_SZ"),
    nr01("REG-N-004", "normal", NR1, "VALUE 0x03 (BINARY)", "ACTIVE", S_NR01, "REG_BINARY"),
    nr01("REG-N-005", "normal", NR1, "VALUE 0x04 (DWORD-LE)", "ACTIVE", S_NR01, "REG_DWORD"),
    nr01("REG-N-006", "normal", NR1, "VALUE 0x05 (DWORD-BE)", "ACTIVE", S_NR01, "REG_DWORD_BIG_ENDIAN"),
    nr01("REG-N-007", "normal", NR1, "VALUE 0x06 (LINK)", "ACTIVE", S_NR01, "REG_LINK"),
    nr01("REG-N-008", "normal", NR1, "VALUE 0x07 (MULTI_SZ)", "ACTIVE", S_NR01, "REG_MULTI_SZ"),
    nr01("REG-N-009", "normal", NR1, "VALUE 0x08 (RES_LIST)", "ACTIVE", S_NR01, "REG_RESOURCE_LIST"),
    nr01("REG-N-010", "normal", NR1, "VALUE 0x09 (RES_DESC)", "ACTIVE", S_NR01, "REG_FULL_RESOURCE_DESCRIPTOR"),
    nr01("REG-N-011", "normal", NR1, "VALUE 0x0A (REQ_LIST)", "ACTIVE", S_NR01, "REG_RESOURCE_REQUIREMENTS_LIST"),
    nr01("REG-N-012", "normal", NR1, "VALUE 0x0B (QWORD-LE)", "ACTIVE", S_NR01, "REG_QWORD"),
    tree("REG-N-013", "normal", NR2, "Node_1", S_NR02, "Tree level 1"),
    tree("REG-N-014", "normal", NR2, "Node_1\\Node_1-1", S_NR02, "Tree level 2"),
    tree("REG-N-015", "normal", NR2, "Node_1\\Node_1-2", S_NR02, "Tree level 2, cabang kedua"),
    tree("REG-N-016", "normal", NR2, "Node_2", S_NR02, "Tree level 1, node kedua"),
    tree("REG-N-017", "normal", NR2, "Node_2\\Node_2-1", S_NR02, "Tree level 2 di bawah Node_2"),
    nonascii("REG-N-018", "normal", NR7, "Hello", "English", S_NR07, "Baseline ASCII"),
    nonascii("REG-N-019", "normal", NR7, "¡Hola!", "Spanish", S_NR07,
             "Nama key Latin-1; NIST hlm.10 menyebut '¡Hola!' dienkode ISO-8859-15"),
    nonascii("REG-N-020", "normal", NR7, "Здравствуйте", "Russian", S_NR07, RUSSIAN_NOTE),
    nonascii("REG-N-021", "normal", NR7, "こんにちは", "Japanese", S_NR07, "Hiragana"),
    nonascii("REG-N-022", "normal", NR7, "您好", "Chinese", S_NR07, "Hanzi"),
    # ---------------- deleted ----------------
    [ "REG-D-001", "deleted", D1, DT, NA, NA, NA, "DELETED", S_NRD01,
      "NIST: [-HKEY_LOCAL_MACHINE\\ROOT\\0x01_TYPE1_DATA-TYPES] (key beserta value dihapus)"],
    [ "REG-D-002", "deleted", D1, "ROOT\\0x06_TYPE1_BIG-DATA", NA, NA, NA, "DELETED", S_NRD01,
      "NIST: [-HKEY_LOCAL_MACHINE\\ROOT\\0x06_TYPE1_BIG-DATA]"],
    tree("REG-D-003", "deleted", D1, "Node_1", f"{S_NRD_BASE}; {S_NR02}", "Key tree tidak termasuk yang dihapus §2.3.1"),
    tree("REG-D-004", "deleted", D1, "Node_2", f"{S_NRD_BASE}; {S_NR02}", "Key tree tidak termasuk yang dihapus §2.3.1"),
    nonascii("REG-D-005", "deleted", D1, "Hello", "English", f"{S_NRD_BASE}; {S_NR07}",
             "Key non-ASCII tidak termasuk yang dihapus §2.3.1"),
    [ "REG-D-006", "deleted", D4, "ROOT\\0x05_TYPE1_VALUE-NAME-MAX\\Value_V", V_NAME,
      "V Node - a value name has a limit of 16,383 characters", NA, "DELETED", f"{S_NRD04}; {S_NR05}",
      "NIST: \"VVVVV…(skip)…VVVVV-16383\" =- ; nama lengkap 16.383 karakter (V x16377 + '-16383')"],
    nr01("REG-D-007", "deleted", D4, "VALUE 0x00 (NONE)", "ACTIVE", f"{S_NRD_BASE}; {S_NR01}",
         "Tidak termasuk value yang dihapus §2.3.4"),
    nr01("REG-D-008", "deleted", D4, "VALUE 0x01 (SZ)", "ACTIVE", f"{S_NRD_BASE}; {S_NR01}",
         "Tidak termasuk value yang dihapus §2.3.4"),
    nr01("REG-D-009", "deleted", D4, "VALUE 0x04 (DWORD-LE)", "ACTIVE", f"{S_NRD_BASE}; {S_NR01}",
         "Tidak termasuk value yang dihapus §2.3.4"),
    [ "REG-D-010", "deleted", D4, "ROOT\\0x04_TYPE1_KEY-NAME-MAX", "(default)",
      "Root Node - a key name has a limit of 255 characters", NA, "ACTIVE", f"{S_NRD_BASE}; {S_NR04}",
      "Tidak termasuk value yang dihapus §2.3.4"],
    [ "REG-D-011", "deleted", D8, DT, "VALUE 0x01 (SZ)", "UTF-EE NULL-terminated string", NA, "MODIFIED", S_NRD08,
      "NIST: \"VALUE 0x01 (SZ)\" = \"UTF-EE NULL-terminated string\" (data diperkecil)"],
    [ "REG-D-012", "deleted", D8, DT, "VALUE 0x03 (BINARY)", "b'bi\\xee\\xee data'", NA, "MODIFIED", S_NRD08,
      "NIST: hex(3):62,69,EE,EE,20,64,61,74,61 (data diperkecil)"],
    nr01("REG-D-013", "deleted", D8, "VALUE 0x02 (EXP_SZ)", "ACTIVE", f"{S_NRD_BASE}; {S_NR01}",
         "Tidak diubah oleh §2.3.8"),
    nr01("REG-D-014", "deleted", D8, "VALUE 0x05 (DWORD-BE)", "ACTIVE", f"{S_NRD_BASE}; {S_NR01}",
         "Tidak diubah oleh §2.3.8"),
    nonascii("REG-D-015", "deleted", D8, "¡Hola!", "Spanish", f"{S_NRD_BASE}; {S_NR07}", "Tidak diubah oleh §2.3.8"),
    nr01("REG-D-016", "deleted", D14, "VALUE 0x00 (NONE)", "ACTIVE", f"{S_NRD_BASE}; {S_NR01}",
         "Tidak di-rename oleh §2.3.14 (yang di-rename: VALUE 0x07 (MULTI_SZ) dan TEST 2)"),
    nr01("REG-D-017", "deleted", D14, "VALUE 0x01 (SZ)", "ACTIVE", f"{S_NRD_BASE}; {S_NR01}",
         "Tidak di-rename oleh §2.3.14"),
    tree("REG-D-018", "deleted", D14, "Node_1", f"{S_NRD_BASE}; {S_NR02}", "Tidak di-rename oleh §2.3.14"),
    tree("REG-D-019", "deleted", D1, "Node_1\\Node_1-1", f"{S_NRD_BASE}; {S_NR02}", "Key tree tidak termasuk yang dihapus §2.3.1"),
    tree("REG-D-020", "deleted", D1, "Node_2\\Node_2-1", f"{S_NRD_BASE}; {S_NR02}", "Key tree tidak termasuk yang dihapus §2.3.1"),
    # ---------------- corrupted ----------------
    [ "REG-C-001", "corrupted", C1, "ROOT", NA, NA, NA, "CORRUPTED", S_CR01,
      "NIST .hive.txt: offset 4096 size 4096 (hive bin pertama, memuat root key) dirusak"],
    [ "REG-C-002", "corrupted", C1, DT, "VALUE 0x01 (SZ)", NA, NA, "CORRUPTED", S_CR01,
      "Tidak terjangkau karena hbin root rusak"],
    [ "REG-C-003", "corrupted", C1, "ROOT\\0x02_TYPE1_TREE", NA, NA, NA, "CORRUPTED", S_CR01,
      "Tidak terjangkau karena hbin root rusak"],
    [ "REG-C-004", "corrupted", C1, NONASCII, NA, NA, NA, "CORRUPTED", S_CR01,
      "Tidak terjangkau karena hbin root rusak"],
    [ "REG-C-005", "corrupted", C1, "HEADER", "signature", "b'regf'", NA, "ACTIVE", S_CR01,
      "Kerusakan mulai offset 4096; base block (header regf, offset 0) tetap utuh"],
    [ "REG-C-006", "corrupted", C5, "HEADER", "signature", "CORRUPTED", NA, "CORRUPTED", S_CR05,
      "NIST .hive.txt: offset 0000 size 4096 (hive header) dirusak"],
    [ "REG-C-007", "corrupted", C5, "ROOT", NA, NA, NA, "CORRUPTED", S_CR05, "Tidak terjangkau karena header rusak"],
    [ "REG-C-008", "corrupted", C5, DT, NA, NA, NA, "CORRUPTED", S_CR05, "Tidak terjangkau karena header rusak"],
    [ "REG-C-009", "corrupted", C5, "ROOT\\0x02_TYPE1_TREE", NA, NA, NA, "CORRUPTED", S_CR05,
      "Tidak terjangkau karena header rusak"],
    [ "REG-C-010", "corrupted", C5, NONASCII, NA, NA, NA, "CORRUPTED", S_CR05, "Tidak terjangkau karena header rusak"],
    # ---------------- manipulated ----------------
    [ "REG-M-001", "manipulated", M1, "ROOT", NA, NA, NA, "MANIPULATED", S_MR01,
      "NIST .hive.txt: root cell offset 0x00000020 -> 0x00000120 (@0x24); checksum tidak diubah"],
    nr01("REG-M-002", "manipulated", M1, "VALUE 0x01 (SZ)", "ACTIVE", f"{S_MR01}; {S_NR01}",
         "Subkey pertama root asli yang dijadikan root palsu; value-nya tidak diubah"),
    nr01("REG-M-003", "manipulated", M1, "VALUE 0x04 (DWORD-LE)", "ACTIVE", f"{S_MR01}; {S_NR01}",
         "Subkey pertama root asli yang dijadikan root palsu; value-nya tidak diubah"),
    [ "REG-M-004", "manipulated", M1, "ROOT\\0x02_TYPE1_TREE", NA, NA, NA, "MANIPULATED", S_MR01,
      "Tersembunyi karena root dialihkan ke subkey pertama"],
    [ "REG-M-005", "manipulated", M1, NONASCII, NA, NA, NA, "MANIPULATED", S_MR01,
      "Tersembunyi karena root dialihkan ke subkey pertama"],
    [ "REG-M-006", "manipulated", M6, DT, "VALUE 0x03 (BINARY)", "TAMPERED_OR_EMPTY", NA, "MANIPULATED", S_MR06,
      "NIST .hive.txt: target vk 'VALUE 0x03 (BINARY)', data size 0x0B -> 0x00 (@0x12A8)"],
    nr01("REG-M-007", "manipulated", M6, "VALUE 0x00 (NONE)", "ACTIVE", f"{S_MR_BASE}; {S_NR01}",
         "Value lain pada key yang sama, tidak dimanipulasi"),
    nr01("REG-M-008", "manipulated", M6, "VALUE 0x04 (DWORD-LE)", "ACTIVE", f"{S_MR_BASE}; {S_NR01}",
         "Value lain pada key yang sama, tidak dimanipulasi"),
    tree("REG-M-009", "manipulated", M6, "Node_1", f"{S_MR_BASE}; {S_NR02}", "Cabang lain, tidak dimanipulasi"),
    nonascii("REG-M-010", "manipulated", M6, "Hello", "English", f"{S_MR_BASE}; {S_NR07}", "Cabang lain, tidak dimanipulasi"),
]


def crosscheck(rows):
    """Cek apakah representasi byte dari expected_value ada di file hive NIST (byte search, tanpa parser).

    Ini hanya pemeriksaan konsistensi dokumen NIST vs file dataset NIST; hasilnya tidak dipakai
    untuk mengisi ground truth, kecuali kasus REG-N-020 yang dicatat terpisah di dokumen amandemen.
    """
    import ast
    import struct
    paths = {f: os.path.join(d, f) for d, _, fs in os.walk(os.path.join(BASE, "01_BASELINE"))
             for f in fs if f.endswith("_v15.hive")}
    out = []
    for r in rows:
        aid, hive, vname, val, status = r[0], r[2], r[4], r[5], r[7]
        if val in (NA, "TAMPERED_OR_EMPTY", "CORRUPTED"):
            continue
        data = open(paths[hive], "rb").read()
        if val.startswith("b'"):
            needles = [("bytes", ast.literal_eval(val))]
        elif val.startswith("["):
            needles = [("utf16_multi", "\0".join(ast.literal_eval(val)).encode("utf-16-le"))]
        elif val.isdigit():
            n = int(val)
            needles = [("dword_be" if "BE" in vname else "int_le",
                        struct.pack(">I", n) if "BE" in vname else
                        struct.pack("<Q" if "QWORD" in vname else "<I", n))]
        else:
            needles = [("utf16", (val + "\0").encode("utf-16-le"))]
        for kind, nd in needles:
            hit = data.count(nd)
            out.append({"artifact_id": aid, "hive_file": hive, "expected_status": status, "encoding": kind,
                        "found_in_hive_bytes": int(hit > 0), "occurrences": hit,
                        "catatan": "angka 4-8 byte pendek: kemunculan di byte hive tidak spesifik"
                        if kind in ("int_le", "dword_be") else ""})
    return out


def main():
    assert len(ROWS) == 62, len(ROWS)
    assert len({r[0] for r in ROWS}) == 62
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(FIELDS)
        w.writerows(ROWS)
    print(f"Wrote {len(ROWS)} rows to {os.path.relpath(OUT, BASE)}")
    chk = crosscheck(ROWS)
    with open(OUT_CHECK, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(chk[0]))
        w.writeheader()
        w.writerows(chk)
    miss = [c for c in chk if not c["found_in_hive_bytes"]]
    print(f"Crosscheck: {len(chk) - len(miss)}/{len(chk)} expected value ditemukan di byte hive")
    for c in miss:
        print("  TIDAK DITEMUKAN:", c["artifact_id"], c["hive_file"], c["encoding"])


if __name__ == "__main__":
    main()
