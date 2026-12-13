"""Draw the 250-entry development sample (2017-2021, waterborne, seed 3617, 50 per year) and write a reading file."""
from pathlib import Path

import pandas as pd

from wot.outbreaks import disease_class

ROOT = Path(__file__).resolve().parents[1]
SEED, PER_YEAR, TOTAL = 3617, 50, 250


def main():
    e = pd.read_csv(ROOT / "outputs" / "entries_all.csv")
    n = pd.read_parquet(ROOT / "data_local" / "notes_dev.parquet")
    e = e[e.report_year.between(2017, 2021)].copy()
    e["id_year"] = e["id"].str.split("/").str[2].astype(int)
    e = e[e.id_year.between(2017, 2021)]
    e["disease_class"] = e.disease.map(disease_class)
    e = e[e.disease_class == "waterborne"]
    e["key"] = e["id"] + "|" + e.report_year.astype(str) + "|" + e.report_week.astype(str)
    e = e.drop_duplicates("key")
    picks = []
    for y in range(2017, 2022):
        g = e[e.id_year == y]
        picks.append(g.sample(n=min(PER_YEAR, len(g)), random_state=SEED))
    s = pd.concat(picks)
    if len(s) < TOTAL:  # shortfall filled from the remaining pool, logged
        rest = e[~e.key.isin(s.key)]
        extra = rest.sample(n=TOTAL - len(s), random_state=SEED)
        print(f"shortfall {TOTAL - len(s)} filled from other years: {extra.id_year.value_counts().to_dict()}")
        s = pd.concat([s, extra])
    s = s.sort_values(["id_year", "key"])
    s[["key", "id", "id_year", "report_year", "report_week", "disease", "disease_class"]].to_csv(
        ROOT / "data" / "dev_sample_ids.csv", index=False)
    n["key"] = n["id"] + "|" + n.report_year.astype(str) + "|" + n.report_week.astype(str)
    notes = n.drop_duplicates("key").set_index("key").note
    with open(ROOT / "data_local" / "dev_reading.md", "w", encoding="utf-8") as f:
        for i, r in enumerate(s.itertuples(), 1):
            f.write(f"### {i}. {r.key} | {r.disease}\n{notes[r.key]}\n\n")
    print(len(s), s.id_year.value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main()
