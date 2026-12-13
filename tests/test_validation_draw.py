from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
IDS = ROOT / "data" / "validation_ids.csv"
FEAS = {(2022, 30), (2023, 30), (2024, 20), (2025, 30)}
CODED_VALUES = ("any_unsatisfactory", "all_satisfactory", "no_result_stated", "phed_jal_shakti", "medical_college",
                "tested_negative", "src_pipeline=", "n_water_samples:")

pytestmark = pytest.mark.skipif(not IDS.exists(), reason="validation sample not drawn yet")


def test_300_waterborne_75_per_year_no_feasibility_week():
    s = pd.read_csv(IDS)
    o = pd.read_csv(ROOT / "outputs" / "outbreaks_coded.csv").set_index("id")
    assert len(s) == 300 and s.id.is_unique
    assert s.id_year.value_counts().to_dict() == {2022: 75, 2023: 75, 2024: 75, 2025: 75}
    assert (o.loc[s.id, "disease_class"] == "waterborne").all()
    wk = o.loc[s.id, "first_report"].str.extract(r"(\d{4})-w(\d+)").astype(int)
    assert not any((a, b) in FEAS for a, b in zip(wk[0], wk[1]))


def test_packets_carry_no_rule_output():
    for k in (1, 2, 3):
        t = (ROOT / "data_local" / f"validation_packet_{k}.md").read_text(encoding="utf-8")
        body = t.split("## ", 1)[1]
        for v in CODED_VALUES:
            assert v not in body, v
        assert t.count("\n## ") == 100


REVAL = ROOT / "data" / "revalidation_ids.csv"


@pytest.mark.skipif(not REVAL.exists(), reason="re-validation sample not drawn yet")
def test_revalidation_100_fresh_waterborne():
    r = pd.read_csv(REVAL)
    s = pd.read_csv(IDS)
    o = pd.read_csv(ROOT / "outputs" / "outbreaks_coded.csv").set_index("id")
    assert len(r) == 100 and r.id.is_unique and not set(r.id) & set(s.id)
    assert r.id_year.value_counts().to_dict() == {2022: 25, 2023: 25, 2024: 25, 2025: 25}
    assert (o.loc[r.id, "disease_class"] == "waterborne").all()
    wk = o.loc[r.id, "first_report"].str.extract(r"(\d{4})-w(\d+)").astype(int)
    assert not any((a, b) in FEAS for a, b in zip(wk[0], wk[1]))
    t = (ROOT / "data_local" / "revalidation_packet.md").read_text(encoding="utf-8")
    body = t.split("## ", 1)[1]
    for v in CODED_VALUES:
        assert v not in body, v
