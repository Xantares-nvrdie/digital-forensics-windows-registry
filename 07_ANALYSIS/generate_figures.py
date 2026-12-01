"""Visualisasi hasil eksperimen (modul Bagian 9.1 dan Output Khusus I: minimal 4 figure).

Jalankan dari folder DF04_Kelompok4:
    .venv/bin/python 07_ANALYSIS/generate_figures.py

Input (semua sudah ada, tidak diubah oleh script ini):
  07_ANALYSIS/registry_item_results.csv     (124 baris, 62 artifact x 2 tool)
  07_ANALYSIS/confusion_counts.csv          (TP/FP/FN/TN per tool dan kategori)
  07_ANALYSIS/unsupported_error_cases.csv   (29 kasus error/unsupported)
  06_RAW_RESULTS/replication_run_log.csv    (66 run: 11 hive x 2 tool x 3 replikasi)

Output (07_ANALYSIS/figures/):
  fig1_rq1_overall_metrics.png      RQ1  - Precision/Recall/F1/timestamp match per parser
  fig2_f1_per_category.png          RQ1/RQ3 - F1 per kategori hive
  fig3_classification_per_category.png  RQ3 - komposisi TP/FP/FN/TN per kategori
  fig4_artifact_paired_comparison.png   RQ2 - klasifikasi case-by-case 62 artifact (paired)
  fig5_disagreement_matrix.png      RQ2 - matriks regipy vs python-registry
  fig6_error_analysis.png           Error analysis - tipe masalah per parser
  fig7_runtime.png                  Efisiensi - runtime per hive, 3 replikasi (raw points)
  fig8_timestamp_error.png          RQ1 - selisih timestamp terhadap ground truth
"""
import os
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANALYSIS = os.path.join(BASE, "07_ANALYSIS")
FIG_DIR = os.path.join(ANALYSIS, "figures")

ITEM_PATH = os.path.join(ANALYSIS, "registry_item_results.csv")
CONF_PATH = os.path.join(ANALYSIS, "confusion_counts.csv")
ERR_PATH = os.path.join(ANALYSIS, "unsupported_error_cases.csv")
RUNLOG_PATH = os.path.join(BASE, "06_RAW_RESULTS", "replication_run_log.csv")
GT_LABEL = "v1"  # diganti menjadi "v2 (amandemen)" oleh run_v2_pipeline.py

TOOLS = ["regipy", "python-registry"]
TOOL_LABEL = {"regipy": "regipy 6.5.0", "python-registry": "python-registry 1.3.1"}
TOOL_COLOR = {"regipy": "#3b6fb6", "python-registry": "#e08a2c"}
CATEGORIES = ["normal", "deleted", "corrupted", "manipulated"]
CAT_LABEL = {"normal": "Normal", "deleted": "Deleted", "corrupted": "Corrupted", "manipulated": "Manipulated"}
CLASSES = ["TP", "TN", "FP", "FN"]
CLASS_COLOR = {"TP": "#4c9a5b", "TN": "#9fb3c8", "FP": "#e6a03b", "FN": "#c8453b"}

plt.rcParams.update({
    "figure.dpi": 100,
    "savefig.dpi": 200,
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def save(fig, name):
    path = os.path.join(FIG_DIR, name)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    print(f"  {os.path.relpath(path, BASE)}")


def bar_labels(ax, bars, fmt="{:.3f}"):
    for b in bars:
        h = b.get_height()
        if np.isnan(h):
            continue
        ax.annotate(fmt.format(h), (b.get_x() + b.get_width() / 2, h),
                    xytext=(0, 2), textcoords="offset points", ha="center", va="bottom", fontsize=8)


def fig1_overall(conf):
    """RQ1: satu figure utama yang langsung menjawab ketepatan ekstraksi."""
    overall = conf[conf["category"] == "ALL"].set_index("tool")
    metrics = ["precision", "recall", "f1"]
    labels = ["Precision", "Recall", "F1-score"]
    if overall["ts_total"].sum() > 0:  # ground truth v2 tidak punya expected timestamp
        overall = overall.assign(ts_rate=overall["ts_match"] / overall["ts_total"])
        ts_txt = ", ".join(f"{'rg' if t == 'regipy' else 'pr'} {int(overall.loc[t, 'ts_match'])}/"
                           f"{int(overall.loc[t, 'ts_total'])}" for t in TOOLS)
        metrics.append("ts_rate")
        labels.append(f"Timestamp match\n({ts_txt})")

    x = np.arange(len(metrics))
    w = 0.38
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for i, tool in enumerate(TOOLS):
        vals = overall.loc[tool, metrics].astype(float).values
        bars = ax.bar(x + (i - 0.5) * w, vals, w, label=TOOL_LABEL[tool], color=TOOL_COLOR[tool])
        bar_labels(ax, bars)
    ax.set_xticks(x, labels)
    ax.set_ylim(0, 1.22)
    ax.set_yticks(np.arange(0, 1.01, 0.2))
    ax.set_ylabel("Nilai")
    ax.set_title(f"RQ1: Ketepatan ekstraksi terhadap ground truth {GT_LABEL} (62 artifact, R1)")
    ax.legend(loc="upper center", ncol=2, frameon=False)
    save(fig, "fig1_rq1_overall_metrics.png")


def fig2_f1_per_category(conf):
    """Satu figure per kondisi eksperimen: F1 per kategori hive."""
    x = np.arange(len(CATEGORIES))
    w = 0.38
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for i, tool in enumerate(TOOLS):
        sub = conf[conf["tool"] == tool].set_index("category").loc[CATEGORIES]
        vals = sub["f1"].astype(float).values
        bars = ax.bar(x + (i - 0.5) * w, np.nan_to_num(vals, nan=0.0), w,
                      label=TOOL_LABEL[tool], color=TOOL_COLOR[tool])
        bar_labels(ax, [b for b, v in zip(bars, vals) if not np.isnan(v)])
        for b, v, rec in zip(bars, vals, sub["recall"].values):
            if np.isnan(v):
                ax.annotate(f"F1 tak terdefinisi\n(TP=FP=0, recall={rec:.0f})",
                            (b.get_x() + b.get_width() / 2, 0.02), ha="center", va="bottom",
                            fontsize=7, rotation=90, color="#444")
    n = conf[conf["tool"] == TOOLS[0]].set_index("category").loc[CATEGORIES, "n_artifacts"].astype(int)
    ax.set_xticks(x, [f"{CAT_LABEL[c]}\n(n={n[c]})" for c in CATEGORIES])
    ax.set_ylim(0, 1.22)
    ax.set_yticks(np.arange(0, 1.01, 0.2))
    ax.set_ylabel("F1-score")
    ax.set_title("F1-score per kategori hive")
    ax.legend(loc="upper center", ncol=2, frameon=False)
    save(fig, "fig2_f1_per_category.png")


def fig3_classification(conf):
    """RQ3: komposisi hasil klasifikasi per kategori, kedua parser berdampingan."""
    fig, ax = plt.subplots(figsize=(9, 4.4))
    w = 0.38
    x = np.arange(len(CATEGORIES))
    for i, tool in enumerate(TOOLS):
        sub = conf[conf["tool"] == tool].set_index("category").loc[CATEGORIES]
        bottom = np.zeros(len(CATEGORIES))
        xpos = x + (i - 0.5) * w
        for cls in CLASSES:
            vals = sub[cls.lower()].astype(int).values
            ax.bar(xpos, vals, w, bottom=bottom, color=CLASS_COLOR[cls],
                   edgecolor="white", linewidth=0.6, label=cls if i == 0 else None)
            for xp, b, v in zip(xpos, bottom, vals):
                if v > 0:
                    ax.text(xp, b + v / 2, str(v), ha="center", va="center", fontsize=8)
            bottom += vals
        for xp in xpos:
            ax.text(xp, -0.9, "rg" if tool == "regipy" else "pr", ha="center", va="top", fontsize=8, color="#555")
    ax.set_xticks(x, [CAT_LABEL[c] for c in CATEGORIES])
    ax.tick_params(axis="x", pad=14)
    ax.set_ylabel("Jumlah artifact")
    ax.set_title("Komposisi klasifikasi per kategori (rg = regipy, pr = python-registry)")
    ax.legend(title="Klasifikasi", ncol=4, loc="upper right", frameon=False)
    ax.set_ylim(0, 25)
    save(fig, "fig3_classification_per_category.png")


def fig4_paired(items):
    """Paired comparison case-by-case (modul Bagian 9): 62 artifact x 2 parser."""
    piv = items.pivot(index="artifact_id", columns="tool", values="classification")
    order = items.drop_duplicates("artifact_id")[["artifact_id", "category"]]
    piv = piv.loc[order["artifact_id"]]
    code = {c: i for i, c in enumerate(CLASSES)}
    mat = np.array([[code[piv.loc[a, t]] for a in piv.index] for t in TOOLS])

    from matplotlib.colors import ListedColormap
    cmap = ListedColormap([CLASS_COLOR[c] for c in CLASSES])
    fig, ax = plt.subplots(figsize=(17, 2.9))
    ax.imshow(mat, cmap=cmap, vmin=-0.5, vmax=len(CLASSES) - 0.5, aspect="auto")
    ax.set_yticks(range(len(TOOLS)), [TOOL_LABEL[t] for t in TOOLS])
    ax.set_xticks(range(len(piv.index)), piv.index, rotation=90, fontsize=7)
    for j, a in enumerate(piv.index):
        for i, t in enumerate(TOOLS):
            ax.text(j, i, piv.loc[a, t], ha="center", va="center", fontsize=6)
        if piv.loc[a, TOOLS[0]] != piv.loc[a, TOOLS[1]]:
            ax.add_patch(plt.Rectangle((j - 0.5, -0.5), 1, 2, fill=False, edgecolor="black", linewidth=1.6))
    # batas antar kategori
    cats = order["category"].tolist()
    for j in range(1, len(cats)):
        if cats[j] != cats[j - 1]:
            ax.axvline(j - 0.5, color="black", linewidth=1)
    for c in CATEGORIES:
        idx = [j for j, v in enumerate(cats) if v == c]
        ax.text(np.mean(idx), -0.6, CAT_LABEL[c], ha="center", va="bottom", fontsize=9, fontweight="bold")
    n_dis = int((piv[TOOLS[0]] != piv[TOOLS[1]]).sum())
    ax.set_title(f"Klasifikasi per artifact, kedua parser (kotak hitam = disagreement, {n_dis}/{len(piv)} artifact)",
                 pad=30)
    for spine in ax.spines.values():
        spine.set_visible(False)
    save(fig, "fig4_artifact_paired_comparison.png")


def fig5_disagreement(items):
    piv = items.pivot(index="artifact_id", columns="tool", values="classification")
    ct = pd.crosstab(piv["regipy"], piv["python-registry"]).reindex(index=CLASSES, columns=CLASSES, fill_value=0)
    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    im = ax.imshow(ct.values, cmap="Blues")
    ax.set_xticks(range(4), CLASSES)
    ax.set_yticks(range(4), CLASSES)
    ax.set_xlabel("python-registry")
    ax.set_ylabel("regipy")
    vmax = ct.values.max()
    for i in range(4):
        for j in range(4):
            v = ct.values[i, j]
            ax.text(j, i, str(v), ha="center", va="center",
                    color="white" if v > vmax / 2 else "black", fontweight="bold" if i != j and v else None)
    agree = int(np.trace(ct.values))
    total = int(ct.values.sum())
    ax.set_title(f"Disagreement matrix\nsepakat {agree}/{total} ({agree / total:.1%}), beda {total - agree}")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    save(fig, "fig5_disagreement_matrix.png")


def fig6_errors(errs):
    """Error analysis figure: tipe masalah per parser, dipecah menurut klasifikasi."""
    labels_map = {
        "parser_crash": "Parser crash\n(hive corrupted)",
        "tampered_object_reported_active": "Objek manipulated\ndilaporkan aktif",
        "value_misread": "Value salah baca\n(REG_DWORD_BIG_ENDIAN)",
        "name_encoding_mangled": "Nama key non-ASCII\nrusak (U+FFFD)",
    }
    types = list(labels_map)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, tool in zip(axes, TOOLS):
        sub = errs[errs["tool"] == tool]
        left = np.zeros(len(types))
        for cls in CLASSES:
            vals = np.array([((sub["issue_type"] == t) & (sub["classification"] == cls)).sum() for t in types])
            if vals.sum() == 0:
                continue
            ax.barh(range(len(types)), vals, left=left, color=CLASS_COLOR[cls], label=cls, edgecolor="white")
            for k, (l, v) in enumerate(zip(left, vals)):
                if v:
                    ax.text(l + v / 2, k, str(v), ha="center", va="center", fontsize=8)
            left += vals
        ax.set_yticks(range(len(types)), [labels_map[t] for t in types])
        ax.invert_yaxis()
        ax.set_title(f"{TOOL_LABEL[tool]} ({len(sub)} baris)")
        ax.set_xlabel("Jumlah artifact")
        ax.set_xlim(0, 11)
    used = [c for c in CLASSES if (errs["classification"] == c).any()]
    handles = [plt.Rectangle((0, 0), 1, 1, color=CLASS_COLOR[c]) for c in used]
    fig.legend(handles, used, title="Klasifikasi", loc="lower center", ncol=len(used), frameon=False,
               bbox_to_anchor=(0.5, -0.14))
    fig.suptitle("Error analysis: kasus unsupported/error per parser (unsupported_error_cases.csv)")
    fig.tight_layout()
    save(fig, "fig6_error_analysis.png")


def fig7_runtime(runlog):
    """Runtime per hive, raw points tiap replikasi + median (modul Bagian 9: tampilkan raw points)."""
    hives = runlog.drop_duplicates("hive_file")[["hive_file", "category"]]
    hives["cat_order"] = hives["category"].map({c: i for i, c in enumerate(CATEGORIES)})
    hives = hives.sort_values(["cat_order", "hive_file"]).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(10, 4.4))
    offs = {"regipy": -0.15, "python-registry": 0.15}
    for tool in TOOLS:
        for k, h in enumerate(hives["hive_file"]):
            sub = runlog[(runlog["tool"] == tool) & (runlog["hive_file"] == h)]
            ok = sub[sub["status"] == "OK"]
            fail = sub[sub["status"] != "OK"]
            xs = np.full(len(ok), k + offs[tool])
            ax.scatter(xs, ok["runtime_sec"], s=18, color=TOOL_COLOR[tool], alpha=0.85,
                       label=TOOL_LABEL[tool] if k == 0 else None, zorder=3)
            ax.scatter(np.full(len(fail), k + offs[tool]), fail["runtime_sec"], s=30, marker="x",
                       color=TOOL_COLOR[tool], zorder=3,
                       label=f"{TOOL_LABEL[tool]} (run gagal)" if h.startswith("[cr]-01") else None)
            med = sub["runtime_sec"].median()
            ax.hlines(med, k + offs[tool] - 0.1, k + offs[tool] + 0.1, color="black", linewidth=1, zorder=4)
    ax.set_yscale("log")
    ax.set_xticks(range(len(hives)), [h.replace("_v15.hive", "") for h in hives["hive_file"]], rotation=35,
                  ha="right")
    cats = hives["category"].tolist()
    for j in range(1, len(cats)):
        if cats[j] != cats[j - 1]:
            ax.axvline(j - 0.5, color="#bbb", linewidth=0.8)
    ax.set_ylabel("Runtime (detik, skala log)")
    ax.set_title(f"Runtime ekstraksi per hive, {runlog['rep'].nunique()} replikasi "
                 f"({len(runlog)} run; garis hitam = median)")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    save(fig, "fig7_runtime.png")


def timestamp_errors(items):
    """Ambil |timestamp_tool - timestamp_GT| dalam mikrodetik dari kolom notes evaluate_artifacts.py.

    Populasi sama dengan ts_total di compute_confusion.py: baris dengan timestamp_match 0/1
    (NA = GT tidak memberi timestamp, tidak dihitung). Baris match=0 tanpa angka selisih berarti
    key tidak ditemukan parser; err_us diisi NaN dan dihitung sebagai 'tidak ditemukan'.
    """
    rows = []
    pat = re.compile(r"selisih timestamp (\d+) us")
    for _, r in items.iterrows():
        if pd.isna(r["timestamp_match"]):
            continue
        if int(r["timestamp_match"]) == 1:
            err = 0.0
        else:
            m = pat.search(str(r["notes"]))
            err = float(m.group(1)) if m else np.nan
        rows.append({"artifact_id": r["artifact_id"], "tool": r["tool"], "category": r["category"], "err_us": err})
    return pd.DataFrame(rows)


def fig8_timestamp(items, conf):
    ts = timestamp_errors(items)
    if ts.empty:
        print("  (fig8 dilewati: ground truth tidak memuat expected timestamp)")
        return
    # cek silang dengan confusion_counts.csv agar figure konsisten dengan tabel
    for tool in TOOLS:
        got = ts[ts["tool"] == tool]
        exp = conf[(conf["tool"] == tool) & (conf["category"] == "ALL")].iloc[0]
        n_match = int((got["err_us"] == 0).sum())
        if n_match != int(exp["ts_match"]):
            print(f"  PERINGATAN {tool}: ts_match figure={n_match} vs confusion_counts={int(exp['ts_match'])}")
        if len(got) != int(exp["ts_total"]):
            print(f"  CATATAN {tool}: titik timestamp di figure={len(got)} vs ts_total={int(exp['ts_total'])}")

    fig, ax = plt.subplots(figsize=(9, 4.4))
    floor = 0.3  # posisi titik error = 0 pada sumbu log
    cats = [c for c in CATEGORIES if (ts["category"] == c).any()]
    rng = np.random.default_rng(4)  # jitter deterministik agar figure bisa diregenerasi identik
    tick_labels = []
    for k, c in enumerate(cats):
        lines = [CAT_LABEL[c]]
        for tool in TOOLS:
            sub = ts[(ts["category"] == c) & (ts["tool"] == tool)]
            found = sub.dropna(subset=["err_us"])
            y = np.where(found["err_us"] == 0, floor, found["err_us"])
            xc = k + (-0.15 if tool == "regipy" else 0.15)
            x = xc + rng.uniform(-0.07, 0.07, len(found))
            ax.scatter(x, y, s=20, color=TOOL_COLOR[tool], alpha=0.8,
                       label=TOOL_LABEL[tool] if k == 0 else None)
            n0 = int((sub["err_us"] == 0).sum())
            n_missing = int(sub["err_us"].isna().sum())
            lines.append(f"{'rg' if tool == 'regipy' else 'pr'}: {n0}/{len(sub)} cocok"
                         + (f", {n_missing} key tdk ditemukan" if n_missing else ""))
        tick_labels.append("\n".join(lines))
    ax.set_yscale("log")
    ax.set_ylim(0.15, 1e8)
    ax.axhline(floor, color="#ccc", linewidth=0.8, zorder=0)
    ax.set_yticks([floor, 1, 1e3, 1e6, 1e7], ["0 (cocok)", "1 µs", "1 ms", "1 s", "10 s"])
    ax.set_xticks(range(len(cats)), tick_labels, fontsize=8)
    ax.set_ylabel("|timestamp parser - timestamp GT|")
    ax.set_title("Selisih timestamp last-written terhadap ground truth (rg = regipy, pr = python-registry)")
    ax.legend(frameon=False, fontsize=8, loc="center left")
    save(fig, "fig8_timestamp_error.png")


def main():
    os.makedirs(FIG_DIR, exist_ok=True)
    items = pd.read_csv(ITEM_PATH)
    conf = pd.read_csv(CONF_PATH)
    errs = pd.read_csv(ERR_PATH)
    runlog = pd.read_csv(RUNLOG_PATH)

    assert len(items) == 124, f"registry_item_results.csv berisi {len(items)} baris, harusnya 124"
    assert len(runlog) == 66, f"replication_run_log.csv berisi {len(runlog)} run, harusnya 66"

    print("Menulis figure:")
    fig1_overall(conf)
    fig2_f1_per_category(conf)
    fig3_classification(conf)
    fig4_paired(items)
    fig5_disagreement(items)
    fig6_errors(errs)
    fig7_runtime(runlog)
    fig8_timestamp(items, conf)


if __name__ == "__main__":
    main()
