from scripts import eval_reviewers as ev


def test_clean_case_passes_only_on_exact_no_issues():
    expected = {"clean": True, "keywords": []}
    assert ev.grade(expected, "No issues found in this diff.")
    assert not ev.grade(expected, "- [low] file.py:1 - nit")


def test_bug_case_passes_when_keyword_is_mentioned():
    expected = {"clean": False, "keywords": ["8081", "targetPort"]}
    assert ev.grade(expected, "- [high] service.yaml:11 - targetPort 8081 is wrong")
    assert not ev.grade(expected, "No issues found in this diff.")


def test_summary_counts_catches_and_false_alarms():
    cases = [
        ("bug", "", {"clean": False, "keywords": ["x"]}),
        ("ok", "", {"clean": True, "keywords": []}),
    ]
    results = {"bug": [True, False], "ok": [True, False]}
    s = ev.summarise(results, cases)
    assert s["catch_rate"] == 0.5
    assert s["pass_k_bugs"] == "0/1"
    assert s["false_alarm_rate"] == 0.5
