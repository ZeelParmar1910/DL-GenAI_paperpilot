from paperpilot.evidence.claim_extractor import extract_claims, uncited_claims


def test_splits_sentences_and_reads_markers():
    answer = ("The model is compared with BERT and RoBERTa [paper-1:p3]. "
              "It improves F1 by 2.4 points [paper-1:p7][paper-1:p8].")
    claims = extract_claims(answer)
    assert [c.text for c in claims] == [
        "The model is compared with BERT and RoBERTa.",
        "It improves F1 by 2.4 points.",
    ]
    assert claims[0].passage_ids == ("paper-1:p3",)
    assert claims[1].passage_ids == ("paper-1:p7", "paper-1:p8")


def test_abbreviations_and_decimals_do_not_split():
    answer = "Devlin et al. report 91.2 accuracy, e.g. on MNLI [paper-1:p2]."
    claims = extract_claims(answer)
    assert len(claims) == 1
    assert claims[0].text == "Devlin et al. report 91.2 accuracy, e.g. on MNLI."


def test_marker_after_full_stop_joins_previous_claim():
    claims = extract_claims("The dataset has 5,049 questions. [paper-1:p1] It covers NLP papers.")
    assert claims[0].passage_ids == ("paper-1:p1",)
    assert claims[1].passage_ids == ()


def test_uncited_claims_are_reported():
    claims = extract_claims("Training used Adam [paper-1:p4]. The authors are from Stanford.")
    assert [c.text for c in uncited_claims(claims)] == ["The authors are from Stanford."]


def test_questions_and_empty_input_are_skipped():
    assert extract_claims("") == []
    claims = extract_claims("Which baseline do you mean? The paper lists two [paper-1:p3].")
    assert [c.text for c in claims] == ["The paper lists two."]


def test_duplicate_markers_are_kept_once():
    claims = extract_claims("Adam is used [paper-1:p4] with warmup [paper-1:p4].")
    assert claims[0].passage_ids == ("paper-1:p4",)
