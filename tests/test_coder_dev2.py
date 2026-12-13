"""DEV-2: the one allowed rule correction for the three fields that failed validation (wording from 2022-25 notes)."""
import pytest

from wot.coder import code_note


@pytest.mark.parametrize("note", [
    "Two rectal swabs were sent to DPHL. The rectal swab test report found to be normal.",
    "3 stool samples sent to DPHL Anantnag showed normal flora. 3 water samples were found non-potable.",
    "Two rectal samples were collected & sent to DPHL Cuttack. No entero-pathogenic bacteria were found in rectal samples.",
    "Four Stool samples sent to VIMS. No Bacterial Pathogen was isolated in stool culture.",
    "Four stool samples were sent to Regional Lab and none of the samples showed presence of any enteropathogenic organism.",
    "All 4 Stool samples culture were sterile.",
    "Three rectal swabs and three water samples were sent. All water samples tested positive for H2S. "
    "No entero-pathogenic organisms were detected in rectal swabs.",
    "Two water and two rectal swab samples were sent to DPHL, Keonjhar. No Enteropathogenic organisms were found.",
    "Five stool samples were sent to DPHL and 2 water samples were sent to PHE Rewa. All samples were found to be normal.",
    "Total 3 stool and water samples were collected, which were found to be negative for any pathogen.",
    "All the rectal swab samples culture reports showed the growth of normal gut flora.",
])
def test_negative_clinical_wording(note):
    assert code_note(note)["clinical_confirmed"] == "tested_negative"


def test_clinical_positive_in_carried_sentence():
    note = ("10 stool and 20 water samples were sent for lab analysis to DPHL, Kolhapur. "
            "All 10 samples showed presence of Vibrio cholerae. All the water samples were found unfit for drinking.")
    assert code_note(note)["clinical_confirmed"] == "positive"


def test_mixed_sample_sentence_without_result_is_pending():
    note = "Three rectal swabs and 3 water samples were collected & sent to DPHL."
    assert code_note(note)["clinical_confirmed"] == "pending"


def test_serology_samples_count_as_clinical():
    assert code_note("22 Serology sample of suspected cases had been taken.")["clinical_confirmed"] == "pending"


@pytest.mark.parametrize("note", [
    "The outbreak might be caused by consumption of contaminated food and water.",
    "Cause of outbreak might be water consumed from the hostel.",
])
def test_unspecified_water_source(note):
    assert code_note(note)["src_other"] == 1


@pytest.mark.parametrize("note", [
    "Water sources has been cleaned and chlorination has been done for drinking water.",
    "Grama panchayat repaired pipeline leakages and cleaned overhead tank.",
    "OverHead Tank cleaning and Chlorination done.",
    "Water tanks were cleaned and pipeline leakages were repaired.",
    "Protected drinking water supply to the area was given.",
    "Water safety measures included sealing of contaminated sources, and provision of emergency tankers.",
])
def test_other_water_actions(note):
    assert code_note(note)["act_other"] == 1


@pytest.mark.parametrize("note", [
    "Health education was given on safe drinking water.",
    "The Jal Shakti Department was informed to clean the tanks.",
])
def test_other_water_actions_not_triggered(note):
    assert code_note(note)["act_other"] == 0
