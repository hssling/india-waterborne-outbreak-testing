import pandas as pd

from wot.coding import code_outbreaks
from wot.fields import VOCAB


def test_combines_appearances_and_keeps_empty_notes():
    tf = pd.DataFrame({"id": ["GJ/ANA/2025/52/101", "KN/MYS/2024/10/5"], "id_year": [2025, 2024],
                       "disease_class": ["waterborne", "waterborne"]})
    notes = pd.DataFrame({
        "id": ["GJ/ANA/2025/52/101", "GJ/ANA/2025/52/101", "KN/MYS/2024/10/5", "KN/MYS/2024/10/5", "XX/OLD/2021/1/1"],
        "report_year": [2025, 2026, 2024, 2024, 2022], "report_week": [52, 2, 10, 11, 1],
        "section": ["current", "follow_up", "current", "follow_up", "current"],
        "note": ["3 water samples sent to DPHL, result awaited.", "9 water samples tested; 4 were non potable.", "", None,
                 "5 water samples unfit."]})
    out = code_outbreaks(tf, notes).set_index("id")
    assert len(out) == 2
    a = out.loc["GJ/ANA/2025/52/101"]
    assert (a.water_sampled, a.n_water_samples, a.n_unsatisfactory, a.water_result) == ("yes", 9, 4, "any_unsatisfactory")
    b = out.loc["KN/MYS/2024/10/5"]
    assert (b.water_sampled, b.n_note_empty, b.n_notes) == ("no_mention", 2, 2)
    for f, v in VOCAB.items():
        assert set(out[f]) <= v
