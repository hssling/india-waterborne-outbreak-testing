import pandas as pd
import pytest

from wot.outbreaks import disease_class, build_outbreaks

STATES = {"AS": "Assam", "GJ": "Gujarat", "KN": "Karnataka"}


@pytest.mark.parametrize("name", ["Acute Diarrheal Disease", "Acute Diarrhoeal Disease", "Cholera", "Hepatitis A",
                                  "Hepatitis E", "Enteric Fever", "Typhoid", "Shigellosis", "Dysentery",
                                  "Gastroenteritis", "Acute Viral Hepatitis", "Jaundice", "Acute Gastroenteritis"])
def test_waterborne_names(name):
    assert disease_class(name) == "waterborne"


@pytest.mark.parametrize("name,cls", [("Food Poisoning", "food_poisoning"), ("Food Borne Illness", "food_poisoning"),
                                      ("Food Poisoning (Acute Diarrhoeal Disease)", "food_poisoning"),
                                      ("Hepatitis B", "other"), ("Measles", "other"), ("Dengue", "other"),
                                      ("Mushroom Poisoning", "other")])
def test_other_classes(name, cls):
    assert disease_class(name) == cls


def entry(**k):
    base = dict(id="AS/DHE/2024/20/915", state_col="Assam", district="Dhemaji", disease="Acute Diarrheal Disease",
                cases=15, deaths=0, start_date="2024-05-12", report_date="2024-05-13", section="current",
                report_year=2024, report_week=20)
    base.update(k)
    return base


def test_membership_by_id_year_and_appearances_from_2022_on():
    E = pd.DataFrame([entry(id="GJ/ANA/2021/52/100", report_year=2022, report_week=1),
                      entry(id="GJ/ANA/2025/52/101", report_year=2025, report_week=52),
                      entry(id="GJ/ANA/2025/52/101", report_year=2026, report_week=2, section="follow_up",
                            report_date=None, cases=20)])
    O = build_outbreaks(E, STATES).set_index("id")
    assert "GJ/ANA/2021/52/100" not in O.index
    r = O.loc["GJ/ANA/2025/52/101"]
    assert r.n_appearances == 2 and r.cases == 20 and r.id_year == 2025


def test_state_from_normalised_column_with_prefix_fallback():
    O = build_outbreaks(pd.DataFrame([entry(state_col="Karnatak a", id="KN/RCR/2024/9/1")]), STATES)
    assert O.iloc[0].state == "Karnataka"
    # ambiguous prefix (AP used for Arunachal): the column wins
    O = build_outbreaks(pd.DataFrame([entry(state_col="Arunachal Pradesh", id="AP/PPM/2024/9/2")]), {"AP": "Andhra Pradesh"})
    assert O.iloc[0].state == "Arunachal Pradesh"
    # blank column (follow-up tables): prefix map
    O = build_outbreaks(pd.DataFrame([entry(state_col="", id="GJ/ANA/2024/9/3")]), STATES)
    assert O.iloc[0].state == "Gujarat"


@pytest.mark.parametrize("raw,canon", [("Tami Nadu", "Tamil Nadu"), ("Tamilnadu", "Tamil Nadu"), ("Chhattisgar h", "Chhattisgarh"),
                                       ("IDSP-NCDC Madhya Pradesh", "Madhya Pradesh"), ("Uttar Pradesh (IHIP)", "Uttar Pradesh"),
                                       ("Jammu & Kashmir", "Jammu and Kashmir"), ("D&N Haveli", "Dadra and Nagar Haveli and Daman and Diu"),
                                       ("Daman & Diu", "Dadra and Nagar Haveli and Daman and Diu"), ("Kerela", "Kerala"),
                                       ("Andaman And Nicobar Island", "Andaman and Nicobar Islands"), ("Puduchchery", "Puducherry"),
                                       ("Madhya", None), ("", None)])
def test_canonical_state(raw, canon):
    from wot.outbreaks import canonical_state
    assert canonical_state(raw) == canon


def test_multi_district_first_kept_and_flagged():
    O = build_outbreaks(pd.DataFrame([entry(district="Dhemaji, Dhubri and Dibrugarh")]), STATES)
    assert O.iloc[0].district == "Dhemaji" and O.iloc[0].multi_district == 1
    O2 = build_outbreaks(pd.DataFrame([entry(district="Dadra & Nagar Haveli", id="AS/DNH/2024/1/2")]), STATES)
    assert O2.iloc[0].multi_district == 0


def test_delay_from_first_current_appearance_only():
    E = pd.DataFrame([entry(start_date="2024-05-12", report_date="2024-05-15")])
    assert build_outbreaks(E, STATES).iloc[0].delay_days == 3
    E2 = pd.DataFrame([entry(section="late", report_date=None)])
    assert pd.isna(build_outbreaks(E2, STATES).iloc[0].delay_days)


def test_disease_class_from_latest_appearance():
    E = pd.DataFrame([entry(disease="Acute Diarrheal Disease", report_week=20),
                      entry(disease="Cholera", report_week=22, section="follow_up")])
    r = build_outbreaks(E, STATES).iloc[0]
    assert r.disease == "Cholera" and r.disease_first == "Acute Diarrheal Disease" and r.disease_class == "waterborne"


@pytest.mark.parametrize("name,grp", [("Acute Diarrheal Disease", "diarrhoeal"), ("Gastroenteritis", "diarrhoeal"),
                                      ("Shigellosis", "diarrhoeal"), ("Dysentery", "diarrhoeal"), ("Cholera", "cholera"),
                                      ("Acute Diarrhoeal Disease (Cholera)", "cholera"), ("Hepatitis E", "hepatitis"),
                                      ("Jaundice", "hepatitis"), ("Typhoid", "typhoid"), ("Enteric Fever", "typhoid")])
def test_disease_group(name, grp):
    from wot.outbreaks import disease_group
    assert disease_group(name) == grp


def test_canonical_state_missing_value():
    from wot.outbreaks import canonical_state
    assert canonical_state(float("nan")) is None and canonical_state(None) is None


@pytest.mark.parametrize("name,cls", [("Acute Gastroenterit is (Norovirus)", "waterborne"), ("Hepatits A", "waterborne"),
                                      ("Viral Hepatits A & E", "waterborne"), ("Noro Virus", "waterborne"),
                                      ("Leptospirosis & Hepatitis A & E", "waterborne"), ("Leptospirosis", "other"),
                                      ("Salmonellosis", "food_poisoning"), ("Hepatitis B&C", "other"),
                                      ("Viral Hepatitis B", "other"), ("Scrub Typhus", "other"), ("Fever", "other")])
def test_edge_names(name, cls):
    assert disease_class(name) == cls


def test_prefix_mismatch_lists_disagreeing_states():
    from wot.outbreaks import prefix_mismatch
    o = pd.DataFrame({"id": ["WB/HWR/2022/08/037", "GJ/ANA/2022/01/1"], "prefix": ["WB", "GJ"],
                      "state": ["Gujarat", "Gujarat"], "disease_class": ["waterborne", "waterborne"]})
    m = prefix_mismatch(o, {"WB": "West Bengal", "GJ": "Gujarat"})
    assert list(m.id) == ["WB/HWR/2022/08/037"] and m.iloc[0].prefix_state == "West Bengal"
