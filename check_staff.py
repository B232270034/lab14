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


# ------------------------------------------------------------------ Uniqueness
OPTIONAL = {"room", "ext_phone"}
TITLES = set("Профессор,Дэд профессор,Ахлах багш,Багш,Туслах багш,Мэргэжилтэн,Ахлах мэргэжилтэн,Нягтлан бодогч,Номын санч,Инженер,Менежер".split(","))
DEGREES = {"Бакалавр", "Магистр", "Доктор"}
PATTERNS = {
    "staff_id": ("V1", r"S[0-9]{5}"),
    "email": ("V2", r"[^@,;\s]+@[^@.,;\s]+(?:\.[^@.,;\s]+)+"),
    "ext_phone": ("V3", r"[0-9]{4}"),
    "room": ("V4", r"[0-9]{3}[а-яёөү]?"),
}


def missing(value):
    return value.strip().casefold().replace("v", "ү") in {
        "", "-", "0", "мэдээлэл байхгүй"
    }


def parsed(value):
    if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    return None


def check_uniqueness(rows):
    seen, owners, found = set(), {}, []
    for n, r in rows:
        key = tuple(sorted(r.items()))
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
            continue
        seen.add(key)
        sid = r["staff_id"]
        person = (r["lastname"], r["firstname"])
        if not any(map(missing, (sid, *person))) and owners.setdefault(sid, person) != person:
            found.append((n, "U2 өөр хүний ID"))
    return found


def check_completeness(rows):
    found = []
    for n, r in rows:
        for field, value in r.items():
            if not value and field in OPTIONAL:
                continue
            if missing(value):
                found.append((n, ("C1 " if not value.strip() else "C2 ") + field))
    return found


def check_validity(rows):
    found = []
    for n, r in rows:
        for field, (code, pattern) in PATTERNS.items():
            if not missing(r[field]) and not re.fullmatch(pattern, r[field]):
                found.append((n, f"{code} {field}"))
        for field in ("hire_date", "updated_at"):
            if missing(r[field]):
                continue
            day = parsed(r[field])
            if day is None:
                found.append((n, "V5 " + field))
            elif field == "hire_date" and day > AS_OF:
                found.append((n, "V6 hire_date"))
    return found


def check_consistency(rows):
    found = []
    for n, r in rows:
        for field in ("lastname", "firstname"):
            value = r[field]
            if missing(value):
                continue
            if re.search(r"[^А-Яа-яЁёӨөҮү\s-]", value) or not re.search(r"[А-Яа-яЁёӨөҮү]", value):
                found.append((n, "S1 " + field))
            if re.search(r"\s", value):
                found.append((n, "S2 " + field))
        for field, allowed, code in (("education", DEGREES, "S3"), ("job_title", TITLES, "S4")):
            if not missing(r[field]) and r[field] not in allowed:
                found.append((n, f"{code} {field}"))
    return found


def check_accuracy(rows, units):
    found = []
    for n, r in rows:
        uid, name = r["unit_id"], r["unit_name"]
        if missing(uid):
            continue
        if uid not in units:
            found.append((n, "A1 unit_id"))
        elif not missing(name) and units[uid] != name:
            found.append((n, "A2 unit_name"))
    return found


def check_timeliness(rows):
    return [(n, "T1 updated_at") for n, r in rows
            if (day := parsed(r["updated_at"])) and day < date(2024, 9, 1)]


def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    keys = [(n, tuple(r[field] for field in qi)) for n, r in rows]
    counts = Counter(key for _, key in keys)
    return [n for n, key in keys if counts[key] == 1]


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
