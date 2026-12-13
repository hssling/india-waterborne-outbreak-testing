"""State-code fallback table, reviewed disease-name list, and the 2022-2025 outbreak table (table fields only)."""
from pathlib import Path

import pandas as pd

from wot.outbreaks import build_outbreaks, canonical_state, disease_class, prefix_mismatch

ROOT = Path(__file__).resolve().parents[1]


def main():
    e = pd.read_csv(ROOT / "outputs" / "entries_all.csv")
    e["prefix"] = e.id.str.split("/").str[0]
    e["canon"] = e.state_col.map(canonical_state)
    sc = (e.dropna(subset=["canon"]).groupby(["prefix", "canon"]).size().reset_index(name="n")
          .sort_values(["prefix", "n"], ascending=[True, False]).drop_duplicates("prefix"))
    sc[["prefix", "canon", "n"]].rename(columns={"canon": "state"}).to_csv(ROOT / "data" / "state_codes.csv", index=False)
    names = e.disease.fillna("").str.replace(r"\s+", " ", regex=True).str.strip()
    dr = names.value_counts().rename_axis("name").reset_index(name="n_appearances")
    dr["class"] = dr.name.map(disease_class)
    dr["reason"] = "rule (wot.outbreaks.disease_class)"
    dr.to_csv(ROOT / "data" / "disease_review.csv", index=False)
    o = build_outbreaks(e, dict(zip(sc.prefix, sc.canon)))
    o.to_csv(ROOT / "outputs" / "outbreaks_tablefields.csv", index=False)
    pm = prefix_mismatch(o, dict(zip(sc.prefix, sc.canon)))
    pm.to_csv(ROOT / "outputs" / "state_prefix_mismatch.csv", index=False)
    print("State column differs from prefix State:", len(pm), "waterborne:", int((pm.disease_class == "waterborne").sum()))
    print(pd.crosstab(o.id_year, o.disease_class, margins=True).to_string())
    print("state from prefix:", int((o.state_source == "prefix").sum()), "multi-district:", int(o.multi_district.sum()))


if __name__ == "__main__":
    main()
