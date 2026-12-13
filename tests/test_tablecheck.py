import pandas as pd

from wot.tablecheck import norm_text, norm_num, norm_date, table_agreement


def test_normalisers():
    assert norm_text(" Dakshin  Kannada ") == norm_text("dakshin-kannada")
    assert norm_num("13.0") == norm_num("13") == "13" and norm_num("") == ""
    assert norm_date("20-07- 2025") == norm_date("20-07-2025") == "2025-07-20"
    assert norm_date("05-01-17") == "2017-01-05"


def test_table_agreement_per_field():
    parsed = pd.DataFrame({"id": ["a", "b"], "state_col": ["Kerala", "Assam"], "district": ["Kozhikode", "Nagaon"],
                           "disease": ["Cholera", "ADD"], "cases": ["67.0", "5.0"], "deaths": ["0.0", "1.0"],
                           "start_raw": ["23-11-23", "01-02-24"], "report_raw": ["24-11-23", ""]})
    reader = pd.DataFrame({"id": ["a", "b"], "state": ["Kerala", "Assam"], "district": ["Kozhikode", "Nowgong"],
                           "disease": ["Cholera", "ADD"], "cases": ["67", "5"], "deaths": ["0", "2"],
                           "start_date": ["23-11-23", "01-02-24"], "report_date": ["24-11-23", ""]})
    t = table_agreement(parsed, reader).set_index("field")
    assert t.loc["state", "agreement"] == 1.0 and t.loc["district", "agreement"] == 0.5
    assert t.loc["deaths", "agreement"] == 0.5 and t.loc["report_date", "agreement"] == 1.0
