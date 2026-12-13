"""Convert the designer's compact development labels (data_local, git-ignored) into data/dev_labels.csv."""
from pathlib import Path

import pandas as pd

from wot.fields import ALL_FIELDS

ROOT = Path(__file__).resolve().parents[1]
WS = {"Y": "yes", "N": "no_mention", "S": "stated_not_done"}
RES = {"U": "any_unsatisfactory", "A": "all_satisfactory", "P": "pending", "R": "no_result_stated"}
MET = {"M": "mpn", "H": "h2s", "C": "culture", "O": "other", "N": "not_stated"}
LAB = {"D": "dphl", "M": "medical_college", "P": "phed_jal_shakti", "O": "other", "N": "not_stated"}
CLIN = {"+": "positive", "0": "tested_negative", "P": "pending", "N": "not_stated"}
SRC = {"p": "src_pipeline", "i": "src_well_handpump", "w": "src_open", "t": "src_tanker", "o": "src_other"}
ACT = {"c": "act_chlorination", "r": "act_pipeline_repair", "s": "act_source_closure", "o": "act_other"}


def convert(lines, keys):
    rows = []
    for line in lines:
        if not line.strip() or line.startswith("#"):
            continue
        idx, ws, n, un, res, met, lab, clin, src, act = line.rstrip("\n").split("|")
        r = {"key": keys[int(idx) - 1], "water_sampled": WS[ws]}
        yes = ws == "Y"
        r["water_result"] = RES[res] if yes else "not_applicable"
        r["test_method"] = MET[met] if yes else "not_applicable"
        r["water_lab_type"] = LAB[lab] if yes else "not_applicable"
        r["clinical_confirmed"] = CLIN[clin]
        r["n_water_samples"] = n if yes else ""
        r["n_unsatisfactory"] = un if yes else ""
        for k, f in SRC.items():
            r[f] = "1" if k in src else "0"
        for k, f in ACT.items():
            r[f] = "1" if k in act else "0"
        rows.append(r)
    return pd.DataFrame(rows)[["key"] + ALL_FIELDS]


def main():
    keys = pd.read_csv(ROOT / "data" / "dev_sample_ids.csv", dtype=str)["key"].tolist()
    lines = (ROOT / "data_local" / "dev_labels_compact.txt").read_text(encoding="utf-8").splitlines()
    df = convert(lines, keys)
    df.to_csv(ROOT / "data" / "dev_labels.csv", index=False)
    print(len(df), df.water_sampled.value_counts().to_dict())


if __name__ == "__main__":
    main()
