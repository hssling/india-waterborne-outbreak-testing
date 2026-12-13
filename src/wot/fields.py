"""Coded fields and their fixed vocabularies (analysis plan, Global Constraints)."""
VOCAB = {
    "water_sampled": {"yes", "no_mention", "stated_not_done"},
    "water_result": {"any_unsatisfactory", "all_satisfactory", "pending", "no_result_stated", "not_applicable"},
    "test_method": {"mpn", "h2s", "culture", "other", "not_stated", "not_applicable"},
    "water_lab_type": {"dphl", "medical_college", "phed_jal_shakti", "other", "not_stated", "not_applicable"},
    "clinical_confirmed": {"positive", "tested_negative", "pending", "not_stated"},
}
COUNTS = ["n_water_samples", "n_unsatisfactory"]
INDICATORS = ["src_pipeline", "src_well_handpump", "src_open", "src_tanker", "src_other",
              "act_chlorination", "act_pipeline_repair", "act_source_closure", "act_other"]
ALL_FIELDS = list(VOCAB) + COUNTS + INDICATORS
