"""Audit synthetic users. The header occupies line 1."""
import csv
import re
import sys

FIELDS = ("name", "email", "age", "country", "role")
EMAIL = re.compile(r"[^@\s,;]+@[^@.\s,;]+(?:\.[^@.\s,;]+)+")


def issues(rows):
    if len(rows) != 20:
        yield f"Мөрийн тоо {len(rows)}, хүлээлт 20"
    seen = {}
    for n, row in enumerate(rows, 2):
        values = {k: (row.get(k) or "").strip() for k in FIELDS}
        for key, value in values.items():
            if not value:
                yield f"Мөр {n}: {key} хоосон"
        email = values["email"].casefold()
        if email:
            if not EMAIL.fullmatch(email):
                yield f"Мөр {n}: {email} формат буруу"
            if email in seen:
                yield f"Мөр {seen[email]}, {n}: {email} давхардсан"
            seen.setdefault(email, n)
        age = values["age"]
        if age and not (age.isdecimal() and 0 < int(age) < 120):
            yield f"Мөр {n}: age={age} — 1–119 бүхэл тоо шаардлагатай"


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8-sig", newline="") as source:
        errors = list(issues(list(csv.DictReader(source))))
    for error in errors:
        print(error)
    print("Нийт асуудал:", len(errors))
    sys.exit(bool(errors))
