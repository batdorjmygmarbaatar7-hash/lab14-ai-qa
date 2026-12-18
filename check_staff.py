#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Туслах
REQUIRED = ["staff_id", "lastname", "firstname", "unit_id", "unit_name",
            "job_title", "education", "email", "hire_date", "updated_at"]
OPTIONAL = ["ext_phone", "room"]
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
              "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
              "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
STALE_BEFORE = date(2024, 9, 1)          # updated_at < 2024-09-01 -> хуучирсан
CYR_NAME = re.compile(r"[А-ЯЁӨҮа-яёөү]+(?:-[А-ЯЁӨҮа-яёөү]+)*")
EMAIL = re.compile(r"[^@\s,;]+@[^@\s,;]+\.[A-Za-z]{2,}")


def is_placeholder(value):
    """Толины 'Дутуу утгын тохиролцоо': хоосон, зөвхөн зай, '-', '0', 'мэдээлэл байхгүй'.
    'байхгүй'-г гарнаас латин v/y-гээр буруу бичсэн хувилбарыг ч таньна (кодоор, нүдээр биш)."""
    v = (value or "").strip()
    if v in ("", "-", "0"):
        return True
    return re.fullmatch(r"мэдээлэл\s+байхг[үvVyY]й", v) is not None


def parse_date(value):
    """Яг YYYY-MM-DD бөгөөд жинхэнэ огноо бол date, эс бөгөөс None."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value or ""):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    found = []
    seen = set()
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
        seen.add(key)
    # U2: нэг staff_id өөр овог/нэртэй хүнд олгогдсон бол доод мөр нь зөрчил
    owner = {}
    for n, r in rows:
        sid = r["staff_id"].strip()
        person = (r["lastname"].strip(), r["firstname"].strip())
        if sid in owner and owner[sid] != person:
            found.append((n, f"U2 {sid} өөр хүнд ({' '.join(owner[sid])}) олгогдсон"))
        owner.setdefault(sid, person)
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    found = []
    for n, r in rows:
        for col in REQUIRED:                       # C1: заавал талбар утгагүй
            if is_placeholder(r[col]):
                found.append((n, f"C1 {col} утгагүй ({r[col]!r})"))
        for col in OPTIONAL:                       # C2: заавал биш талбарт орлуулагч бичсэн
            if r[col] != "" and is_placeholder(r[col]):
                found.append((n, f"C2 {col} орлуулагч утга ({r[col]!r})"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Формат шалгалтыг УТГА БАЙГАА үед л (орлуулагчийг Completeness тоолсон)."""
    found = []
    for n, r in rows:
        if not is_placeholder(r["staff_id"]) and not re.fullmatch(r"S\d{5}", r["staff_id"]):
            found.append((n, f"V1 staff_id формат ({r['staff_id']!r})"))
        e = r["email"]
        if not is_placeholder(e):
            if len(re.findall(r"@", e)) > 1 and re.search(r"[,;\s]", e.strip()):
                found.append((n, f"V2 нэг нүдэнд олон email ({e!r})"))
            elif not EMAIL.fullmatch(e):
                found.append((n, f"V3 email формат ({e!r})"))
        p = r["ext_phone"]
        if p != "" and not is_placeholder(p) and not re.fullmatch(r"\d{4}", p):
            found.append((n, f"V4 ext_phone формат ({p!r})"))
        m = r["room"]
        if m != "" and not is_placeholder(m) and not re.fullmatch(r"\d{3}[а-яёөү]?", m):
            found.append((n, f"V5 room формат ({m!r})"))
        for col in ("hire_date", "updated_at"):
            v = r[col]
            if not is_placeholder(v) and parse_date(v) is None:
                found.append((n, f"V6 {col} YYYY-MM-DD биш ({v!r})"))
        hd = parse_date(r["hire_date"])
        if hd is not None and hd > AS_OF:
            found.append((n, f"V7 hire_date as-of-оос хойш ({r['hire_date']})"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    found = []
    for n, r in rows:
        for col in ("lastname", "firstname"):
            v = r[col]
            if is_placeholder(v):
                continue
            if v != v.strip() or "  " in v:
                found.append((n, f"K1 {col} илүү зай ({v!r})"))
            if re.search(r"[A-Za-z]", v):
                latin = "".join(sorted(set(c for c in v if c.isascii() and c.isalpha())))
                found.append((n, f"K2 {col} латин үсэг '{latin}' ({v!r})"))
            elif not CYR_NAME.fullmatch(v.strip()):
                found.append((n, f"K3 {col} кирилл бус тэмдэгт ({v!r})"))
        if not is_placeholder(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, f"K4 job_title жагсаалтаас гадуур ({r['job_title']!r})"))
        if not is_placeholder(r["education"]) and r["education"] not in EDUCATION:
            found.append((n, f"K5 education жагсаалтаас гадуур ({r['education']!r})"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    found = []
    for n, r in rows:
        uid = r["unit_id"]
        if is_placeholder(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id лавлахад алга ({uid!r})"))
        elif r["unit_name"] != units[uid]:
            found.append((n, f"A2 {uid} нэр зөрсөн ({r['unit_name']!r} != {units[uid]!r})"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    found = []
    for n, r in rows:
        d = parse_date(r["updated_at"])
        if d is not None and d < STALE_BEFORE:
            found.append((n, f"T1 updated_at хуучирсан ({r['updated_at']})"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    combos = Counter(tuple(r[c] for c in qi) for _, r in rows)
    return [n for n, r in rows if combos[tuple(r[c] for c in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
