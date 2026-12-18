"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest
import check_staff as dq
from check_staff import check_uniqueness


def row(**kw):
    """Толины бүх дүрмийг хангасан ЦЭВЭР мөр. Шаардлагатай талбараа kw-ээр дар."""
    base = {
        "staff_id": "S10001", "lastname": "Бат", "firstname": "Болд",
        "unit_id": "U01", "unit_name": "Компьютерийн ухааны тэнхим",
        "job_title": "Багш", "education": "Магистр",
        "email": "bold.b@example.edu", "ext_phone": "1234", "room": "304",
        "hire_date": "2015-09-01", "updated_at": "2026-03-01",
    }
    base.update(kw)
    return base


def rows_of(*dicts):
    return [(n, d) for n, d in enumerate(dicts, start=2)]


def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []

# TODO: U2 болон бусад 5 хэмжүүрийн тестүүд

def test_id_conflict_only_later_owner():
    assert dq.check_uniqueness(rows_of(row(), row(firstname="Сүх"))) == [(3, "U2 өөр хүний ID")]


def test_same_owner_changed_contact():
    assert not dq.check_uniqueness(rows_of(row(), row(room="901")))


@pytest.mark.parametrize("changes,code", [
    ({"email": ""}, "C1"), ({"room": " "}, "C1"), ({"room": "-"}, "C2"),
    ({"room": "мэдээлэл байхгvй"}, "C2"), ({"ext_phone": "0"}, "C2"),
])
def test_missing(changes, code):
    data = rows_of(row(**changes))
    assert dq.check_completeness(data)[0][1].split()[0] == code
    assert not dq.check_validity(data)


def test_optional_absent():
    assert not dq.check_completeness(rows_of(row(room="", ext_phone="")))


@pytest.mark.parametrize("field,value,code", [
    ("staff_id", "S1234", "V1"), ("email", "a@b.co;c@d.co", "V2"),
    ("email", "a@b", "V2"), ("ext_phone", "123", "V3"), ("room", "321a", "V4"),
    ("hire_date", "2025-02-29", "V5"), ("updated_at", "20240901", "V5"),
    ("hire_date", "2026-09-02", "V6"),
])
def test_format(field, value, code):
    assert dq.check_validity(rows_of(row(**{field: value}))) == [(2, f"{code} {field}")]


def test_valid_limits():
    assert not dq.check_validity(rows_of(row(room="321а", ext_phone="0123", hire_date="2026-09-01")))


@pytest.mark.parametrize("field,value,code", [
    ("firstname", "Бoлд", "S1"), ("lastname", "Ба т", "S2"),
    ("education", "Магистр ", "S3"), ("job_title", "багш", "S4"),
])
def test_spelling(field, value, code):
    assert dq.check_consistency(rows_of(row(**{field: value}))) == [(2, f"{code} {field}")]


def test_hyphen():
    assert not dq.check_consistency(rows_of(row(firstname="Өнөр-Үжин")))


def test_unknown_and_mismatch():
    data = rows_of(row(unit_id="U99"), row(unit_name="Номын сан"))
    assert dq.check_accuracy(data, {"U01": row()["unit_name"]}) == [(2, "A1 unit_id"), (3, "A2 unit_name")]


def test_reference_match():
    assert not dq.check_accuracy(rows_of(row()), {"U01": row()["unit_name"]})


def test_old():
    assert dq.check_timeliness(rows_of(row(updated_at="2024-08-31"))) == [(2, "T1 updated_at")]


def test_cutoff_and_invalid_not_stale():
    assert not dq.check_timeliness(rows_of(row(updated_at="2024-09-01"), row(updated_at="bad")))


def test_singletons():
    data = rows_of(row(), row(staff_id="S10002"), row(education="Доктор"))
    assert dq.k_anonymity(data) == [4]
    assert dq.k_anonymity(data, ("unit_id",)) == []
