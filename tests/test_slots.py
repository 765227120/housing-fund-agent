from app.dialog.slots import extract_slots, missing_key_slots


def test_city_and_conditions():
    slots = extract_slots("我在北京，退休了，贷款没还完，账户冻结了")
    assert slots["city"]["value"] == "beijing"
    assert slots["retirement_status"]["value"] == "completed"
    assert slots["loan_status"]["value"] == "unsettled"
    assert slots["account_status"]["value"] == "frozen"


def test_in_progress_and_missing():
    slots = extract_slots("我下个月退休，公积金能取吗")
    assert slots["retirement_status"]["value"] == "in_progress"
    assert "city" in missing_key_slots(slots)


def test_unit_dissolved_and_sealed():
    slots = extract_slots("单位没了，账户封存好多年")
    assert slots["unit_status"]["value"] == "dissolved"
    assert slots["account_status"]["value"] == "sealed"
