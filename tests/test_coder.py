from wot.coder import code_note, combine
from wot.fields import ALL_FIELDS, VOCAB


def test_every_field_present_and_in_vocabulary():
    r = code_note("Cases reported. Health education given.")
    assert set(ALL_FIELDS) <= set(r)
    for f, v in VOCAB.items():
        assert r[f] in v


def test_stool_count_never_read_as_water_count():
    r = code_note("10 water and four stool samples were sent to DPHL. Of these, five water samples were "
                  "found not suitable for potable purpose.")
    assert (r["water_sampled"], r["n_water_samples"], r["n_unsatisfactory"], r["water_result"]) == \
        ("yes", 10, 5, "any_unsatisfactory")


def test_out_of_counts():
    r = code_note("Out of 22 water samples collected, 7 samples were unsatisfactory for drinking purpose.")
    assert (r["n_water_samples"], r["n_unsatisfactory"]) == (22, 7)


def test_all_satisfactory_mpn():
    r = code_note("Three water samples were collected and found to be satisfactory for drinking by MPN test.")
    assert (r["n_water_samples"], r["n_unsatisfactory"], r["water_result"], r["test_method"]) == \
        (3, 0, "all_satisfactory", "mpn")


def test_pending_is_not_a_result():
    r = code_note("Water samples sent, result awaited.")
    assert (r["water_sampled"], r["water_result"]) == ("yes", "pending")


def test_stated_not_done():
    assert code_note("No water sample was collected. All cases treated.")["water_sampled"] == "stated_not_done"


def test_stool_only_is_no_mention():
    r = code_note("05 stool samples sent for culture; result awaited. Health education given on safe drinking water.")
    assert (r["water_sampled"], r["water_result"], r["test_method"], r["water_lab_type"]) == \
        ("no_mention", "not_applicable", "not_applicable", "not_applicable")
    assert r["n_water_samples"] is None


def test_method_and_labs():
    assert code_note("02 water samples tested by H2S strip test were fit.")["test_method"] == "h2s"
    assert code_note("03 water samples sent to DPHL Kupwara, result awaited.")["water_lab_type"] == "dphl"
    assert code_note("03 water samples sent to Medical College Raipur, result awaited.")["water_lab_type"] == \
        "medical_college"


def test_sources_and_actions():
    r = code_note("Pipeline leakages were repaired by PHED. Halogen tablets were distributed.")
    assert (r["src_pipeline"], r["act_pipeline_repair"], r["act_chlorination"]) == (1, 1, 1)


def test_clinical_confirmation():
    assert code_note("8 blood samples collected; 6 were positive for Hepatitis A by IgM ELISA.")[
        "clinical_confirmed"] == "positive"
    assert code_note("4 stool samples tested negative for V. cholerae.")["clinical_confirmed"] == "tested_negative"


def test_combine_keeps_yes_and_larger_count():
    a = code_note("9 water samples sent to DPHL; 3 were non potable.")
    b = code_note("Further cases reported. Health education given.")
    c = combine([a, b])
    assert (c["water_sampled"], c["n_water_samples"], c["n_unsatisfactory"], c["water_result"]) == \
        ("yes", 9, 3, "any_unsatisfactory")


import pytest


@pytest.mark.parametrize("note", [
    "Water samples have not been sent yet.",
    "Water samples could not be collected due to rain.",
    "Water sampling could not be done.",
    "Water was not tested.",
])
def test_negated_sampling_is_stated_not_done(note):
    assert code_note(note)["water_sampled"] == "stated_not_done"


@pytest.mark.parametrize("note", [
    "3 water samples were found to be free from contamination.",
    "3 water samples were not contaminated.",
    "3 water samples tested; no contamination was found.",
])
def test_negated_contamination_is_satisfactory(note):
    assert code_note(note)["water_result"] == "all_satisfactory"


def test_x_of_y_samples():
    r = code_note("Water samples were tested: 2 of 5 samples found unsatisfactory.")
    assert (r["n_water_samples"], r["n_unsatisfactory"]) == (5, 2)


def test_bacteriologically_contaminated_and_residual_chlorine_nil():
    assert code_note("Water samples sent to DPHL. Result: bacteriologically contaminated.")["water_result"] == \
        "any_unsatisfactory"
    assert code_note("2 water samples tested; residual chlorine nil.")["water_result"] != "all_satisfactory"


def test_combine_two_yes_rows_and_pending_then_result():
    a = code_note("3 water samples sent to DPHL, result awaited.")
    b = code_note("8 water samples sent to DPHL; 2 were non potable.")
    c = combine([a, b])
    assert (c["n_water_samples"], c["n_unsatisfactory"], c["water_result"]) == (8, 2, "any_unsatisfactory")
