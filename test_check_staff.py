"""
Дүрэм бол КОД — тиймээс дүрмийг ч тестлэнэ (Лекц 8).
Хэмжүүр бүрд дор хаяж: нэг "зөрчил олох ёстой" тест, нэг "цэвэр мөрийг
зөрчил гэж тоолохгүй" тест бич (false positive-оос сэргийлнэ).

Ажиллуулах:  pytest -v
"""
import pytest

from check_staff import (check_accuracy, check_completeness, check_consistency,
                         check_timeliness, check_uniqueness, check_validity,
                         k_anonymity)

UNITS = {"U01": "Компьютерийн ухааны тэнхим", "U02": "Программ хангамжийн тэнхим"}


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


def codes(found):
    return [why.split()[0] for _, why in found]


# ------------------------------------------------------------------ Uniqueness
def test_u1_exact_duplicate_is_found():
    rows = rows_of(row(), row())
    assert [n for n, _ in check_uniqueness(rows)] == [3]


def test_u1_clean_rows_have_no_duplicates():
    rows = rows_of(row(), row(staff_id="S10002", firstname="Сүх", email="sukh.b@example.edu"))
    assert check_uniqueness(rows) == []


def test_u2_same_id_other_person_lower_row_is_found():
    rows = rows_of(row(), row(lastname="Дорж", firstname="Сүх", email="sukh.d@example.edu"))
    found = check_uniqueness(rows)
    assert [n for n, _ in found] == [3] and codes(found) == ["U2"]


def test_u2_same_person_other_fields_is_not_u2():
    # Ижил хүн (ижил ID, овог, нэр), өөр утас — U2 биш, U1 ч биш
    rows = rows_of(row(), row(ext_phone="5678"))
    assert check_uniqueness(rows) == []


# ------------------------------------------------------------------ Completeness
@pytest.mark.parametrize("value", ["", "   ", "-", "0", "мэдээлэл байхгүй", "мэдээлэл байхгvй"])
def test_c1_required_placeholder_is_found(value):
    found = check_completeness(rows_of(row(email=value)))
    assert codes(found) == ["C1"]


def test_c2_optional_placeholder_is_found():
    found = check_completeness(rows_of(row(room="мэдээлэл байхгvй"), row(ext_phone="0")))
    assert [n for n, _ in found] == [2, 3] and set(codes(found)) == {"C2"}


def test_c_clean_row_and_truly_empty_optional_not_counted():
    # Заавал биш талбар жинхэнэ хоосон ("") бол зөрчил биш
    assert check_completeness(rows_of(row(), row(ext_phone="", room=""))) == []


# ------------------------------------------------------------------ Validity
@pytest.mark.parametrize("email, code", [
    ("bold@example", "V3"), ("bold@@example.edu", "V3"), ("bold.example.edu", "V3"),
    ("bold@example.edu.", "V3"), ("a@example.edu; b@example.edu", "V2"),
])
def test_v_email_problems_are_found(email, code):
    assert codes(check_validity(rows_of(row(email=email)))) == [code]


@pytest.mark.parametrize("kw, code", [
    ({"hire_date": "2019/03/15"}, "V6"), ({"hire_date": "2026-13-01"}, "V6"),
    ({"hire_date": "2026-09-02"}, "V7"), ({"ext_phone": "123"}, "V4"),
    ({"room": "30"}, "V5"), ({"room": "304a"}, "V5"), ({"staff_id": "S1001"}, "V1"),
])
def test_v_format_problems_are_found(kw, code):
    assert codes(check_validity(rows_of(row(**kw)))) == [code]


def test_v_clean_and_boundary_values_not_counted():
    rows = rows_of(row(), row(hire_date="2026-09-01"), row(room="321а"),
                   row(ext_phone="", room=""))
    assert check_validity(rows) == []


def test_v_placeholder_not_double_counted():
    # Орлуулагчийг Completeness тоолно — Validity дахин тоолохгүй
    assert check_validity(rows_of(row(room="мэдээлэл байхгүй", ext_phone="0", email=""))) == []


# ------------------------------------------------------------------ Consistency
@pytest.mark.parametrize("kw, code", [
    ({"firstname": "Tэмүүлэн"}, "K2"),          # латин T
    ({"lastname": "Эpдэнэ"}, "K2"),             # латин p
    ({"firstname": " Чинбат"}, "K1"),           # эхэнд зай
    ({"lastname": "Номин  "}, "K1"),            # төгсгөлд зай
    ({"job_title": "Lecturer"}, "K4"),
    ({"education": "MSc"}, "K5"), ({"education": "Магистр "}, "K5"),
    ({"education": "магистр"}, "K5"),
])
def test_k_problems_are_found(kw, code):
    assert codes(check_consistency(rows_of(row(**kw)))) == [code]


def test_k_clean_cyrillic_and_hyphen_names_not_counted():
    rows = rows_of(row(), row(lastname="Нямдорж-Очир", firstname="Өнөр", education="Доктор"))
    assert check_consistency(rows) == []


# ------------------------------------------------------------------ Accuracy
def test_a_unit_name_mismatch_and_unknown_unit_are_found():
    rows = rows_of(row(unit_name="Программ хангамжийн тэнхим"), row(unit_id="U99"))
    assert codes(check_accuracy(rows, UNITS)) == ["A2", "A1"]


def test_a_matching_unit_not_counted():
    rows = rows_of(row(), row(unit_id="U02", unit_name="Программ хангамжийн тэнхим"))
    assert check_accuracy(rows, UNITS) == []


# ------------------------------------------------------------------ Timeliness
def test_t_stale_day_before_boundary_is_found():
    found = check_timeliness(rows_of(row(updated_at="2024-08-31"), row(updated_at="2019-11-06")))
    assert [n for n, _ in found] == [2, 3]


def test_t_boundary_and_recent_not_counted():
    # 2024-09-01 нь яг 2 жил — "< 2024-09-01" биш тул хуучирсан биш
    assert check_timeliness(rows_of(row(updated_at="2024-09-01"), row())) == []


# ------------------------------------------------------------------ k-anonymity
def test_k_anonymity_unique_combo_is_reported():
    rows = rows_of(row(), row(staff_id="S10002"), row(staff_id="S10003", job_title="Профессор"))
    assert k_anonymity(rows) == [4]


def test_k_anonymity_shared_combo_not_reported():
    assert k_anonymity(rows_of(row(), row(staff_id="S10002"))) == []
