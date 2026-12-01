"""Evaluasi ulang Langkah 5-8 terhadap ground truth amandemen (registry_expected_v2.csv).

Jalankan dari folder DF04_Kelompok4 (setelah 02_GROUND_TRUTH/build_registry_expected_v2.py):
    .venv/bin/python 07_ANALYSIS/run_v2_pipeline.py

Script ini TIDAK mengubah logika evaluasi. Ia memanggil script yang sama dengan v1
(evaluate_artifacts.py, compute_confusion.py, generate_step8_analysis.py, generate_figures.py)
dan hanya mengganti path input/output, sehingga semua file v1 tetap utuh.

Output (semua berakhiran _v2):
  07_ANALYSIS/registry_item_results_v2.csv
  07_ANALYSIS/tool_disagreement_v2.csv
  07_ANALYSIS/confusion_counts_v2.csv
  07_ANALYSIS/unsupported_error_cases_v2.csv
  07_ANALYSIS/f1_per_category_v2.csv
  07_ANALYSIS/disagreement_matrix_v2.csv
  07_ANALYSIS/gt_v1_v2_comparison.csv      (perubahan klasifikasi per artifact dan tool)
  07_ANALYSIS/figures_v2/*.png

Analisis kualitatif failure case untuk v2 ditulis di laporan amandemen, bukan di sini,
karena teks kasus di generate_step8_analysis.py ditulis manual untuk v1.
"""
import os
import sys

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import compute_confusion  # noqa: E402
import evaluate_artifacts  # noqa: E402
import generate_figures  # noqa: E402
import generate_step8_analysis  # noqa: E402

A = lambda name: os.path.join(BASE, "07_ANALYSIS", name)  # noqa: E731


def main():
    gt_v2 = os.path.join(BASE, "02_GROUND_TRUTH", "registry_expected_v2.csv")
    if not os.path.exists(gt_v2):
        sys.exit("registry_expected_v2.csv belum ada; jalankan 02_GROUND_TRUTH/build_registry_expected_v2.py")

    print("== Langkah 5: evaluate_artifacts (GT v2)")
    evaluate_artifacts.GT = gt_v2
    evaluate_artifacts.OUT = A("registry_item_results_v2.csv")
    evaluate_artifacts.DIS_OUT = A("tool_disagreement_v2.csv")
    evaluate_artifacts.EXTRA_NOTES = {}  # catatan REG-M-006 v1 tidak berlaku lagi di v2
    evaluate_artifacts.main()

    print("\n== Langkah 6: compute_confusion (v2)")
    compute_confusion.SRC = A("registry_item_results_v2.csv")
    compute_confusion.OUT_COUNTS = A("confusion_counts_v2.csv")
    compute_confusion.OUT_ERR = A("unsupported_error_cases_v2.csv")
    compute_confusion.main()

    print("\n== Langkah 8.1-8.2: f1_per_category & disagreement_matrix (v2)")
    generate_step8_analysis.RES_PATH = A("registry_item_results_v2.csv")
    generate_step8_analysis.CONF_PATH = A("confusion_counts_v2.csv")
    generate_step8_analysis.OUT_F1 = A("f1_per_category_v2.csv")
    generate_step8_analysis.OUT_DIS_MATRIX = A("disagreement_matrix_v2.csv")
    generate_step8_analysis.OUT_FAIL_CSV = os.devnull  # teks kasus kualitatif v1 tidak ditulis ulang
    generate_step8_analysis.OUT_FAIL_MD = os.devnull
    generate_step8_analysis.main()

    print("\n== Perbandingan klasifikasi v1 vs v2")
    v1 = pd.read_csv(A("registry_item_results.csv"))
    v2 = pd.read_csv(A("registry_item_results_v2.csv"))
    m = v1.merge(v2, on=["artifact_id", "tool"], suffixes=("_v1", "_v2"))
    comp = m[["artifact_id", "category_v1", "hive_file_v1", "tool", "classification_v1", "classification_v2",
              "notes_v1", "notes_v2"]].rename(columns={"category_v1": "category", "hive_file_v1": "hive_file"})
    comp["changed"] = (comp["classification_v1"] != comp["classification_v2"]).astype(int)
    comp.to_csv(A("gt_v1_v2_comparison.csv"), index=False)
    ch = comp[comp["changed"] == 1]
    print(f"{len(ch)} dari {len(comp)} baris (artifact x tool) berubah klasifikasi")
    print(ch[["artifact_id", "tool", "classification_v1", "classification_v2"]].to_string(index=False))

    print("\n== Figure (v2)")
    generate_figures.ITEM_PATH = A("registry_item_results_v2.csv")
    generate_figures.CONF_PATH = A("confusion_counts_v2.csv")
    generate_figures.ERR_PATH = A("unsupported_error_cases_v2.csv")
    generate_figures.FIG_DIR = A("figures_v2")
    generate_figures.GT_LABEL = "v2 (amandemen)"
    generate_figures.main()


if __name__ == "__main__":
    main()
