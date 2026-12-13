import pandas as pd

from wot.validate import draw_sample, reader_packet, compare, score
from wot.fields import ALL_FIELDS


def frame():
    rows = []
    for y in (2017, 2018, 2019, 2020):
        for i in range(30):
            rows.append({"id": f"AS/DHE/{y}/{i % 52 + 1}/{i}", "id_year": y, "first_report": f"{y}-w{i % 52 + 1}",
                         "disease_class": "waterborne" if i % 5 else "food_poisoning", "state": "Assam",
                         "district": "Dhemaji", "disease": "Acute Diarrheal Disease", "cases": 10, "deaths": 0,
                         "start_date": "", "report_date": ""})
    return pd.DataFrame(rows)


def test_draw_sample_reproducible_equal_and_excluding():
    f = frame()
    a = draw_sample(f, 40, 3622, exclude_weeks={(2018, 3)}, exclude_ids={"AS/DHE/2017/2/1"})
    b = draw_sample(f, 40, 3622, exclude_weeks={(2018, 3)}, exclude_ids={"AS/DHE/2017/2/1"})
    assert list(a.id) == list(b.id)
    assert a.id_year.value_counts().nunique() == 1 and len(a) == 40
    assert (a.disease_class == "waterborne").all()
    assert "AS/DHE/2017/2/1" not in set(a.id) and not (a.first_report == "2018-w3").any()


def test_reader_packet_hides_rule_output():
    f = frame().head(2)
    notes = {f.id.iloc[0]: ["Three water samples were collected."], f.id.iloc[1]: ["No samples."]}
    pk = reader_packet(f, notes)
    assert "Three water samples were collected." in pk and "water_sampled" in pk
    assert "any_unsatisfactory" in pk  # vocabulary shown
    assert "RULE" not in pk.upper().replace("RULES FOR READING", "")


def coded(n=10):
    base = {f: "0" for f in ALL_FIELDS}
    base.update(water_sampled="yes", water_result="all_satisfactory", test_method="mpn", water_lab_type="dphl",
                clinical_confirmed="not_stated", n_water_samples="3", n_unsatisfactory="0")
    return pd.DataFrame([{**base, "id": f"X{i}"} for i in range(n)])


def test_score_identical():
    s = score(coded(), coded()).set_index("field")
    assert s.loc["water_sampled", "accuracy"] == 1.0
    assert s.loc["water_sampled", "kappa"] == 1.0


def test_score_one_disagreement():
    r = coded()
    ref = coded()
    ref.loc[0, "water_sampled"] = "no_mention"
    assert score(r, ref).set_index("field").loc["water_sampled", "accuracy"] == 0.9
    d = compare(r, ref)
    assert len(d) == 1 and d.iloc[0].field == "water_sampled"


def test_counts_blank_equal_blank():
    r, ref = coded(), coded()
    r["n_unsatisfactory"] = ""
    ref["n_unsatisfactory"] = ""
    assert score(r, ref).set_index("field").loc["n_unsatisfactory", "accuracy"] == 1.0


def _coded(ids, **over):
    base = {f: "0" for f in ALL_FIELDS}
    base.update(water_sampled="yes", n_water_samples="3", n_unsatisfactory="1", water_result="any_unsatisfactory",
                test_method="not_stated", water_lab_type="dphl", clinical_confirmed="not_stated")
    base.update(over)
    return pd.DataFrame([{"id": i, **base} for i in ids])


def test_norm_treats_3_and_3_0_alike():
    from wot.validate import _norm
    assert _norm(3.0) == _norm("3") == "3" and _norm(float("nan")) == ""


def test_ab_sheet_hides_source_and_balances():
    from wot.validate import ab_sheet
    ids = [f"X/{i}" for i in range(400)]
    rule, reader = _coded(ids), _coded(ids, water_lab_type="other")
    sheet, key = ab_sheet(rule, reader, seed=3625)
    assert list(sheet.columns) == ["row", "id", "field", "A", "B", "decision", "reason"]
    assert len(sheet) == 400 and set(sheet.field) == {"water_lab_type"}
    share = (key.A_is == "rule").mean()
    assert 0.4 < share < 0.6


def test_apply_adjudication_builds_reference():
    from wot.validate import ab_sheet, apply_adjudication
    rule, reader = _coded(["a", "b"]), _coded(["a", "b"], water_lab_type="other")
    sheet, key = ab_sheet(rule, reader, seed=1)
    sheet["decision"] = ["A", "third:medical_college"]
    ref = apply_adjudication(rule, reader, sheet, key).set_index("id")
    first = sheet.iloc[0]
    expect_a = "dphl" if key.set_index("row").loc[first.row, "A_is"] == "rule" else "other"
    assert ref.loc[first.id, "water_lab_type"] == expect_a
    assert ref.loc[sheet.iloc[1].id, "water_lab_type"] == "medical_college"
    assert ref.loc["a", "water_sampled"] == "yes"


def test_score_flags_sparse_and_counts():
    ids = [f"X/{i}" for i in range(100)]
    rule = _coded(ids)
    ref = _coded(ids)
    ref.loc[:2, "src_tanker"] = "1"
    s = score(rule, ref).set_index("field")
    assert not s.loc["src_tanker", "kappa_used"] and not s.loc["n_water_samples", "kappa_used"]
    assert s.loc["water_sampled", "passes"]
    assert s.loc["src_tanker", "passes"]  # accuracy 0.97 decides


def test_kappa_used_for_multiclass_field_with_one_rare_class():
    ids = [f"X/{i}" for i in range(100)]
    rule = _coded(ids)
    ref = _coded(ids)
    ref.loc[:39, "water_sampled"] = "no_mention"
    ref.loc[40, "water_sampled"] = "stated_not_done"
    s = score(rule, ref).set_index("field")
    assert s.loc["water_sampled", "kappa_used"]
