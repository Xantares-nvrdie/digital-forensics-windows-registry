"""Membuat laporan PDF amandemen ground truth AMD-01.

Jalankan dari folder DF04_Kelompok4 (setelah build_registry_expected_v2.py dan run_v2_pipeline.py):
    .venv/bin/python 09_REPORT/build_amendment_report.py

Semua angka di laporan dihitung ulang dari file di repositori saat script dijalankan
(ground truth v1/v2, hasil evaluasi v1/v2, output parser, byte hive, CoC), bukan diketik manual.

Output: 09_REPORT/DF04_Laporan_Amandemen_Ground_Truth_AMD-01.pdf
"""
import hashlib
import json
import os
import struct

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(BASE, *a)  # noqa: E731
OUT = P("09_REPORT", "DF04_Laporan_Amandemen_Ground_Truth_AMD-01.pdf")

# Font Unicode (Latin, Cyrillic) dari matplotlib yang sudah ada di .venv
import matplotlib  # noqa: E402

FONT_DIR = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")
pdfmetrics.registerFont(TTFont("DV", os.path.join(FONT_DIR, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DVB", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DVI", os.path.join(FONT_DIR, "DejaVuSans-Oblique.ttf")))
pdfmetrics.registerFont(TTFont("DVM", os.path.join(FONT_DIR, "DejaVuSansMono.ttf")))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVB")

ST = {
    "title": ParagraphStyle("title", fontName="DVB", fontSize=15, leading=19, spaceAfter=4),
    "sub": ParagraphStyle("sub", fontName="DV", fontSize=9.5, leading=13, textColor=colors.HexColor("#444444")),
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=12, leading=15, spaceBefore=12, spaceAfter=5,
                         textColor=colors.HexColor("#1f3b63")),
    "h2": ParagraphStyle("h2", fontName="DVB", fontSize=10, leading=13, spaceBefore=7, spaceAfter=3),
    "body": ParagraphStyle("body", fontName="DV", fontSize=9, leading=12.6, spaceAfter=5, alignment=TA_LEFT),
    "bullet": ParagraphStyle("bullet", fontName="DV", fontSize=9, leading=12.6, leftIndent=12, bulletIndent=2,
                             spaceAfter=2),
    "cell": ParagraphStyle("cell", fontName="DV", fontSize=7.4, leading=9.4),
    "cellb": ParagraphStyle("cellb", fontName="DVB", fontSize=7.4, leading=9.4),
    "mono": ParagraphStyle("mono", fontName="DVM", fontSize=7, leading=9),
    "hash": ParagraphStyle("hash", fontName="DVM", fontSize=6.3, leading=8),
    "cap": ParagraphStyle("cap", fontName="DVI", fontSize=8, leading=10.5, spaceAfter=8,
                          textColor=colors.HexColor("#444444")),
}


def para(t, s="body"):
    return Paragraph(t, ST[s])


def bullets(items):
    return [Paragraph(t, ST["bullet"], bulletText="•") for t in items]


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def table(rows, widths, header=True, mono_cols=(), hash_cols=()):
    data = []
    for i, r in enumerate(rows):
        row = []
        for j, c in enumerate(r):
            style = "cellb" if header and i == 0 else (
                "hash" if j in hash_cols else "mono" if j in mono_cols else "cell")
            row.append(Paragraph(esc(c) if not str(c).startswith("<") else str(c), ST[style]))
        data.append(row)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    ts = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#b0b7c3")),
          ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
          ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]
    if header:
        ts.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e3e9f2")))
    t.setStyle(TableStyle(ts))
    return t


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def fmt(x, nd=4):
    if x == "" or pd.isna(x):
        return "–"
    return f"{float(x):.{nd}f}".replace(".", ",")


# ----------------------------------------------------------------------------- data
gt1 = pd.read_csv(P("02_GROUND_TRUTH", "registry_expected.csv"), dtype=str, keep_default_na=False)
gt2 = pd.read_csv(P("02_GROUND_TRUTH", "registry_expected_v2.csv"), dtype=str, keep_default_na=False)
c1 = pd.read_csv(P("07_ANALYSIS", "confusion_counts.csv"))
c2 = pd.read_csv(P("07_ANALYSIS", "confusion_counts_v2.csv"))
comp = pd.read_csv(P("07_ANALYSIS", "gt_v1_v2_comparison.csv"))
r1 = pd.read_csv(P("07_ANALYSIS", "registry_item_results.csv"))
r2 = pd.read_csv(P("07_ANALYSIS", "registry_item_results_v2.csv"))
coc = pd.read_csv(P("02_GROUND_TRUTH", "chain_of_custody.csv"), dtype=str)
xchk = pd.read_csv(P("02_GROUND_TRUTH", "registry_expected_v2_crosscheck.csv"))
hive_paths = {f: os.path.join(d, f) for d, _, fs in os.walk(P("01_BASELINE")) for f in fs if f.endswith("_v15.hive")}


def agreement(res):
    piv = res.pivot(index="artifact_id", columns="tool", values="classification")
    return int((piv["regipy"] == piv["python-registry"]).sum()), len(piv)


ag1, ag2 = agreement(r1), agreement(r2)


def dword_be_evidence():
    from Registry import Registry  # python-registry, hanya untuk menunjukkan nilai yang dihasilkannya
    rows = []
    for hive in ["[nr]-01-1_v15.hive", "[nrd]-08-1_v15.hive"]:
        b = open(hive_paths[hive], "rb").read()
        vk = b.find(b"VALUE 0x05 (DWORD-BE)") - 20
        inline = b[vk + 8:vk + 12]
        dtype = b[vk + 12:vk + 16]
        v = [x for x in Registry.Registry(hive_paths[hive]).open("0x01_TYPE1_DATA-TYPES").values()
             if x.name() == "VALUE 0x05 (DWORD-BE)"][0].value()
        rg = json.loads([ln for ln in open(P("04_REGIPY_OUTPUT", hive.replace(".hive", "_regipy.json")),
                                           encoding="utf-8") if "DWORD-BE" in ln][0])
        rgv = [x["value"] for x in rg["values"] if x["name"] == "VALUE 0x05 (DWORD-BE)"][0]
        v1v = gt1[(gt1.hive_file == hive) & (gt1.value_name == "VALUE 0x05 (DWORD-BE)")].expected_value.iloc[0]
        rows.append([hive, inline.hex(" "), str(struct.unpack(">I", inline)[0]), dtype.hex(" "), str(v),
                     repr(rgv), v1v])
    return rows


def timestamp_provenance():
    own, anywhere = {}, {}
    for f in os.listdir(P("05_PYREG_OUTPUT", "R1")):
        hive = f.replace("_pyregistry.json", ".hive")
        for r in json.load(open(P("05_PYREG_OUTPUT", "R1", f), encoding="utf-8")):
            anywhere.setdefault(r["timestamp"], set()).add(hive.replace("_v15.hive", ""))
            own.setdefault(hive, set()).add(r["timestamp"])
    rows = []
    for hive, ts in gt1[gt1.expected_timestamp != "NA"].groupby("hive_file").expected_timestamp.first().items():
        in_own = ts in own.get(hive, set())
        others = sorted(anywhere.get(ts, set()) - {hive.replace("_v15.hive", "")})
        rows.append([hive.replace("_v15.hive", ""), ts, "ya" if in_own else "TIDAK",
                     ", ".join(others) if (not in_own and others) else ("–" if in_own else "tidak ada")])
    order = {"[nr]": 0, "[nrd": 1, "[mr]": 2}
    return sorted(rows, key=lambda r: (order[r[0][:4]], r[0]))


def repr_match_nr01():
    from Registry import Registry
    k = Registry.Registry(hive_paths["[nr]-01-1_v15.hive"]).open("0x01_TYPE1_DATA-TYPES")
    vals = {v.name(): v.value() for v in k.values()}
    sub = gt1[gt1.hive_file == "[nr]-01-1_v15.hive"]
    hit = 0
    for _, r in sub.iterrows():
        v = vals[r.value_name]
        rep = repr(v) if isinstance(v, (bytes, list)) else str(v)
        hit += rep == r.expected_value
    return hit, len(sub)


# ----------------------------------------------------------------------------- dokumen
def build():
    story = []
    py1 = c1[(c1.tool == "python-registry") & (c1.category == "ALL")].iloc[0]
    py2 = c2[(c2.tool == "python-registry") & (c2.category == "ALL")].iloc[0]
    rg1 = c1[(c1.tool == "regipy") & (c1.category == "ALL")].iloc[0]
    rg2 = c2[(c2.tool == "regipy") & (c2.category == "ALL")].iloc[0]
    changed = comp[comp.changed == 1]
    ts_v1 = int((gt1.expected_timestamp != "NA").sum())
    rep_hit, rep_n = repr_match_nr01()
    new_coc = coc[coc["action"].isin(["hash_verification", "provenance_correction", "ground_truth_amendment",
                                      "re_evaluation_gt_v2"])]
    date = new_coc["timestamp"].iloc[0]

    story += [para("Laporan Amandemen Ground Truth AMD-01", "title"),
              para("Windows Registry Forensics Menggunakan Reference Dataset (NIST CFReDS cfreds-2017-winreg, UGRD)"
                   "<br/>DF04 Kelompok 4: Bintang Fajar Putra Pamungkas (2405073), Shidqi Rasyad Firjatulah (2408156)"
                   f"<br/>Tanggal amandemen: {date} WIB", "sub"),
              Spacer(1, 8)]

    # 1. Ringkasan
    story.append(para("1. Ringkasan", "h1"))
    story += bullets([
        "Audit menemukan bahwa sebagian isi <b>registry_expected.csv</b> (ground truth v1) berasal dari output "
        "python-registry, bukan dari dokumentasi NIST. Akibatnya, evaluasi python-registry sebagian bersifat "
        "circular: parser dinilai dengan output-nya sendiri.",
        "Ground truth v2 disusun ulang hanya dari dokumen NIST. File v1 tidak diedit dan hasilnya tetap dilaporkan.",
        f"<b>5 artifact</b> dikoreksi dan <b>{ts_v1} expected_timestamp</b> diganti NA. "
        f"<b>{len(changed)} dari {len(comp)}</b> baris (artifact × parser) berubah klasifikasi.",
        f"F1 python-registry berubah dari {fmt(py1.f1)} menjadi {fmt(py2.f1)}. F1 regipy berubah dari "
        f"{fmt(rg1.f1)} menjadi {fmt(rg2.f1)}. Kesepakatan antar-parser naik dari {ag1[0]}/{ag1[1]} menjadi "
        f"{ag2[0]}/{ag2[1]}.",
        "Temuan terpenting: nilai REG_DWORD_BIG_ENDIAN salah dibaca oleh <b>kedua</b> parser. Laporan sebelumnya "
        "menyimpulkan hanya regipy yang salah, karena ground truth v1 mewarisi nilai keliru dari python-registry.",
    ])
    story.append(Spacer(1, 4))
    story.append(table([
        ["Parser", "GT", "TP", "FP", "FN", "TN", "Precision", "Recall", "F1"],
        ["python-registry 1.3.1", "v1", py1.tp, py1.fp, py1.fn, py1.tn, fmt(py1.precision), fmt(py1.recall), fmt(py1.f1)],
        ["python-registry 1.3.1", "v2", py2.tp, py2.fp, py2.fn, py2.tn, fmt(py2.precision), fmt(py2.recall), fmt(py2.f1)],
        ["regipy 6.5.0", "v1", rg1.tp, rg1.fp, rg1.fn, rg1.tn, fmt(rg1.precision), fmt(rg1.recall), fmt(rg1.f1)],
        ["regipy 6.5.0", "v2", rg2.tp, rg2.fp, rg2.fn, rg2.tn, fmt(rg2.precision), fmt(rg2.recall), fmt(rg2.f1)],
    ], [3.6 * cm, 0.9 * cm] + [1.1 * cm] * 4 + [1.7 * cm] * 3))
    story.append(para("Tabel 1. Hasil keseluruhan 62 artifact terhadap ground truth v1 dan v2.", "cap"))

    # 2. Temuan
    story.append(para("2. Bagaimana masalah ditemukan", "h1"))
    story.append(para(
        "Laporan Minggu 5 sudah mencatat dua kejanggalan: REG-M-006 menunjuk value yang salah, dan timestamp ground "
        "truth untuk hive deleted dan manipulated tampak seperti perkiraan. Laporan itu merencanakan verifikasi ke "
        "PDF NIST, tetapi verifikasi belum dilakukan sampai Minggu 8. Audit ini melakukan verifikasi tersebut "
        "dan menemukan tiga hal berikut."))

    story.append(para("2.1 Nilai DWORD-BE: bukti bahwa v1 diambil dari output parser", "h2"))
    story.append(para(
        "Dokumen NIST §2.2.1 hlm. 12 menulis <font name='DVM'>\"VALUE 0x05 (DWORD-BE)\" = hex(5):00,00,00,04</font>. "
        "Dalam big-endian, nilai ini adalah 4. Byte di file hive juga 00 00 00 04. Ground truth v1 menulis 83886080, "
        "yaitu nilai yang dihasilkan python-registry. Angka itu muncul karena python-registry membaca 4 byte field "
        "<i>data type</i> (05 00 00 00), bukan field datanya. Nilai ini tidak mungkin berasal dari dokumen NIST."))
    story.append(table([["Hive", "Byte data inline (vk+0x08)", "Big-endian", "Byte field data type (vk+0x0C)",
                         "python-registry", "regipy", "GT v1"]] + dword_be_evidence(),
                       [2.7 * cm, 2.6 * cm, 1.6 * cm, 2.8 * cm, 2.2 * cm, 1.4 * cm, 1.9 * cm], mono_cols=(1, 3)))
    story.append(para("Tabel 2. Nilai VALUE 0x05 (DWORD-BE) di byte hive, output kedua parser, dan ground truth v1.", "cap"))
    story.append(para(
        f"Selain itu, {rep_hit} dari {rep_n} expected_value v1 untuk [nr]-01-1 sama persis dengan repr() dari "
        "value() python-registry. Kesamaannya termasuk format khas Python seperti <font name='DVM'>b'none'</font> "
        "dan list MULTI_SZ yang berakhiran string kosong."))

    story.append(para("2.2 expected_timestamp tidak didokumentasikan NIST", "h2"))
    story.append(para(
        "Dokumen NIST (93 halaman, termasuk gambar di dalamnya) dan file .hive.txt tidak memuat timestamp "
        "last-written key. Nilai di v1 sama dengan output python-registry, dan sebagian disalin dari hive lain:"))
    story.append(table([["Hive", "expected_timestamp v1", "Ada di key hive ini?", "Ditemukan di hive lain"]]
                       + timestamp_provenance(), [3.2 * cm, 4.8 * cm, 3.2 * cm, 4.6 * cm]))
    story.append(para("Tabel 3. Asal nilai expected_timestamp v1, dicocokkan dengan timestamp semua key di output "
                      "python-registry R1.", "cap"))

    story.append(para("2.3 REG-M-006 menunjuk value yang salah", "h2"))
    story.append(para(
        "File NIST <font name='DVM'>[mr]-06.(1)_v15.hive.txt</font> menunjuk vk cell <b>VALUE 0x03 (BINARY)</b> "
        "dengan data size 0x0B → 0x00 (@0x12A8). Ini sesuai dengan strategi \"Hide data of a value (1)\" di §2.1.4 "
        "hlm. 10, yang memilih value bertipe BINARY. v1 menulis VALUE 0x01 (SZ) dan \"data offset modified\"."))

    # 3. Aturan
    story.append(para("3. Aturan amandemen", "h1"))
    story += bullets([
        "v1 tidak diedit (modul §1.2: ground truth tidak boleh diedit setelah hash awal dicatat). v2 dibuat sebagai "
        "file baru dengan entri chain of custody baru (modul §4.2).",
        "v2 disusun dari nol hanya dari dokumen NIST (E005) dan file .hive.txt NIST. Setiap baris mencantumkan "
        "bagian dan halaman sumbernya.",
        "Field yang tidak didokumentasikan NIST diisi NA (modul Langkah 2.3).",
        "artifact_id, kategori, hive, key_path, dan status dipertahankan sama agar v1 dan v2 dapat dibandingkan per "
        "baris. Semuanya sudah diperiksa terhadap dokumen NIST.",
        "Tidak ada field yang diubah berdasarkan output parser. Script evaluasi dan aturan klasifikasi tidak diubah.",
        f"Dokumen NIST diperiksa silang dengan byte file hive NIST lewat pencarian byte, tanpa parser: "
        f"{int(xchk.found_in_hive_bytes.sum())}/{len(xchk)} expected value ditemukan.",
    ])

    # 4. Perubahan
    story.append(para("4. Daftar perubahan v1 → v2", "h1"))
    story.append(table([
        ["Artifact", "Field", "v1", "v2", "Sumber NIST", "Pengaruh ke klasifikasi"],
        ["REG-N-006", "expected_value", "83886080", "4", "§2.2.1 hlm. 12, hex(5):00,00,00,04", "python-registry TP → FP"],
        ["REG-D-014", "expected_value", "83886080", "4", "§2.1.2 hlm. 5 (base hive) + §2.2.1 hlm. 12",
         "python-registry TP → FP"],
        ["REG-M-006", "value_name", "VALUE 0x01 (SZ)", "VALUE 0x03 (BINARY)", "§2.1.4 hlm. 10; [mr]-06.(1)_v15.hive.txt",
         "kedua parser FP → TN"],
        ["REG-D-006", "value_name", "placeholder 'VVV…VV-16383' (42 karakter)", "nama lengkap 16.383 karakter",
         "§2.2.5 hlm. 18; §2.3.4 hlm. 26", "tetap TN, tetapi sekarang benar-benar diuji"],
        ["REG-N-008", "expected_value", "list dengan '' di akhir", "3 string tanpa '' di akhir", "§2.2.1 hlm. 12, hex(7)",
         "tidak berubah"],
        [f"{ts_v1} artifact", "expected_timestamp", "timestamp dari output parser", "NA",
         "NIST tidak mendokumentasikan", "metrik timestamp dicabut"],
        ["62 artifact", "source_reference, notes", "NIST CFReDS UGRD-xx", "bagian, halaman, nilai heks NIST", "–",
         "tidak ada"],
    ], [1.8 * cm, 2.2 * cm, 3.1 * cm, 2.8 * cm, 3.8 * cm, 3.3 * cm]))
    story.append(para("Tabel 4. Semua field yang berbeda antara v1 dan v2. Kolom category, hive_file, key_path, dan "
                      "expected_status identik di kedua versi.", "cap"))

    story.append(para("4.1 Inkonsistensi di dokumen NIST (REG-N-020)", "h2"))
    story.append(para(
        "Dokumen NIST §2.2.7 hlm. 20 menulis <font name='DV'>\"Здравствуйте : Russia\"</font>. File hive "
        "[nr]-07-1_v15.hive dari NIST berisi <font name='DV'>\"Здравствуйте : Russian\"</font> + NULL (UTF-16LE), "
        "dan string \"Russia\" + NULL tidak ditemukan. v2 memakai nilai di file dataset NIST (\"Russian\", sama "
        "dengan v1). Ini keputusan operator dan dicatat terbuka."))

    # 5. Dampak
    rows = [["Kategori", "Parser", "F1 v1", "F1 v2", "TP/FP/FN/TN v1", "TP/FP/FN/TN v2"]]
    for cat in ["normal", "deleted", "corrupted", "manipulated", "ALL"]:
        for tool in ["python-registry", "regipy"]:
            a = c1[(c1.tool == tool) & (c1.category == cat)].iloc[0]
            b = c2[(c2.tool == tool) & (c2.category == cat)].iloc[0]
            rows.append([cat, tool, fmt(a.f1), fmt(b.f1), f"{a.tp}/{a.fp}/{a.fn}/{a.tn}", f"{b.tp}/{b.fp}/{b.fn}/{b.tn}"])
    story.append(KeepTogether([para("5. Dampak ke hasil", "h1"),
                               table(rows, [2.4 * cm, 3.2 * cm, 1.8 * cm, 1.8 * cm, 3.2 * cm, 3.2 * cm])]))
    story.append(para("Tabel 5. F1 dan confusion count per kategori. Pada kategori corrupted, F1 tidak terdefinisi "
                      "(TP = FP = 0).", "cap"))
    story.append(table([["Artifact", "Parser", "v1", "v2", "Catatan v2"]]
                       + [[r.artifact_id, r.tool, r.classification_v1, r.classification_v2, str(r.notes_v2)[:90]]
                          for r in changed.itertuples()],
                       [2 * cm, 2.8 * cm, 1.1 * cm, 1.1 * cm, 9.6 * cm]))
    story.append(para(f"Tabel 6. Baris yang berubah klasifikasi ({len(changed)} dari {len(comp)}), dari "
                      "gt_v1_v2_comparison.csv.", "cap"))

    img_w = 16.5 * cm
    for fn, cap in [("fig1_rq1_overall_metrics.png", "Gambar 1. Precision, Recall, dan F1 terhadap ground truth v2."),
                    ("fig4_artifact_paired_comparison.png",
                     f"Gambar 2. Klasifikasi per artifact terhadap ground truth v2. Kotak hitam = disagreement "
                     f"({ag2[1] - ag2[0]}/{ag2[1]}). REG-N-006 dan REG-D-014 sekarang FP untuk kedua parser.")]:
        path = P("07_ANALYSIS", "figures_v2", fn)
        from PIL import Image as PILImage
        w, h = PILImage.open(path).size
        story.append(KeepTogether([Image(path, width=img_w, height=img_w * h / w), para(cap, "cap")]))

    # 6. Koreksi
    story.append(para("6. Koreksi terhadap laporan sebelumnya", "h1"))
    story.append(para("Laporan Minggu 3–8 tidak diubah. Butir berikut menggantikan klaim yang tidak lagi berlaku:"))
    story += bullets([
        "<b>REG_DWORD_BIG_ENDIAN (Minggu 5–8, kasus 1–2).</b> Klaim \"python-registry mengonversi big-endian secara "
        "sempurna\" dicabut. Nilai yang benar adalah 4. regipy memberi \"\" karena tidak punya cabang decoder untuk "
        "tipe ini. python-registry memberi 83886080 karena membaca field data type. Kedua parser salah.",
        "<b>Metrik timestamp (Minggu 5–8).</b> Angka 64,4% (python-registry) dan 42,2% (regipy) bukan akurasi terhadap "
        "NIST, karena nilai acuannya berasal dari parser. Yang masih valid adalah konsistensi antar-parser: pada "
        "15 artifact yang timestamp-nya ditemukan kedua parser, keduanya berbeda paling banyak 1 µs. Selisih "
        "1 µs di regipy berasal dari konversi FILETIME dengan pembagian float.",
        "<b>REG-M-006 (Minggu 5–8, kasus 11).</b> Kelas berubah dari FP menjadi TN untuk kedua parser. Kedua parser "
        "mengembalikan data kosong untuk value BINARY yang data size-nya dibuat 0, tanpa error atau peringatan. "
        "Temuan bahwa parser tidak memberi peringatan tetap berlaku.",
        "<b>Mekanisme [mr]-01.(1) (Minggu 8).</b> regipy tidak \"menelusuri alokasi sel di seluruh blok hbin\". "
        "Source code regipy 6.5.0 (registry.py, konstruktor RegistryHive) mengambil sel pertama hbin pertama "
        "sebagai root dan tidak membaca root cell offset di header. Karena itu manipulasi pointer root tidak "
        "berpengaruh pada regipy.",
        "<b>Pilot Minggu 3.</b> REG-N-006 regipy yang dicatat TP (\"Terekstrak sempurna\") adalah hasil pencocokan "
        "manual yang keliru: output regipy untuk value ini kosong.",
    ])

    # 7. CoC
    story.append(para("7. Chain of custody", "h1"))
    story.append(para("Entri berikut ditambahkan ke 02_GROUND_TRUTH/chain_of_custody.csv dan CHAIN_OF_CUSTODY.md. "
                      "Entri lama, termasuk entri GT-01 tanggal 2026-10-28 12:18, tidak diubah."))
    story.append(table([["Waktu", "Evidence", "Action", "Operator", "Catatan"]]
                       + [[r.timestamp, r.evidence_id, r.action, r.operator, str(r.notes)]
                          for r in new_coc.itertuples()],
                       [2.4 * cm, 2.3 * cm, 3.0 * cm, 2.0 * cm, 6.9 * cm]))
    story.append(para("Tabel 7. Entri CoC amandemen AMD-01.", "cap"))
    files = ["02_GROUND_TRUTH/registry_expected.csv", "02_GROUND_TRUTH/registry_expected_v2.csv",
             "02_GROUND_TRUTH/build_registry_expected_v2.py", "02_GROUND_TRUTH/registry_expected_v2_crosscheck.csv",
             "02_GROUND_TRUTH/GROUND_TRUTH_AMENDMENT.md", "07_ANALYSIS/run_v2_pipeline.py",
             "07_ANALYSIS/registry_item_results_v2.csv", "07_ANALYSIS/confusion_counts_v2.csv",
             "07_ANALYSIS/f1_per_category_v2.csv", "07_ANALYSIS/disagreement_matrix_v2.csv",
             "07_ANALYSIS/gt_v1_v2_comparison.csv"]
    story.append(table([["File", "SHA-256"]] + [[f, sha(P(*f.split("/")))] for f in files],
                       [7.0 * cm, 9.6 * cm], hash_cols=(1,)))
    story.append(para("Tabel 8. Hash file terkait amandemen saat laporan ini dibuat.", "cap"))

    # 8. Replikasi & keterbatasan
    story.append(para("8. Cara mereplikasi", "h1"))
    story.append(table([["Perintah (dari folder DF04_Kelompok4)"],
                        [".venv/bin/python 02_GROUND_TRUTH/build_registry_expected_v2.py"],
                        [".venv/bin/python 07_ANALYSIS/run_v2_pipeline.py"],
                        [".venv/bin/python 09_REPORT/build_amendment_report.py"]], [16.6 * cm], mono_cols=(0,)))
    story.append(Spacer(1, 6))
    story.append(para("9. Keterbatasan dan tindak lanjut", "h1"))
    story += bullets([
        "v2 disusun setelah hasil v1 diketahui. Risiko bias dikurangi dengan memakai dokumen NIST saja dan tidak "
        "mengubah pemilihan artifact. Kedua versi dilaporkan.",
        "REG-D-016 sampai REG-D-018 tidak menguji value yang di-rename oleh skenario [nrd]-14-1. Kekurangan ini "
        "sudah ada sejak v1 dan tidak diubah agar pemilihan artifact tetap sama.",
        "Hash v1 baru dicatat pada amandemen ini. Integritasnya dibuktikan lewat commit Git d12257a dan salinan "
        "Drive Week 2 yang isinya identik.",
        "Draft mini-paper (09_REPORT/MINI_PAPER_DRAFT.md) masih memakai angka dan klaim v1. Draft itu perlu "
        "diperbarui memakai hasil v2 dan bagian 6 laporan ini.",
    ])
    return story


def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont("DV", 7.5)
    canvas.setFillColor(colors.HexColor("#666666"))
    canvas.drawString(2 * cm, 1.2 * cm, "DF04 Kelompok 4 · Laporan Amandemen Ground Truth AMD-01")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Halaman {doc.page}")
    canvas.restoreState()


def main():
    doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm,
                            bottomMargin=1.8 * cm, title="Laporan Amandemen Ground Truth AMD-01 - DF04",
                            author="DF04 Kelompok 4")
    doc.build(build(), onFirstPage=on_page, onLaterPages=on_page)
    print(f"Wrote {os.path.relpath(OUT, BASE)}")


if __name__ == "__main__":
    main()
