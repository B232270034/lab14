from collections import Counter
from check_staff import load

rows = load("staff.csv")
for field in rows[0][1]:
    counts = Counter(r[field] for _, r in rows)
    blanks = sum(n for v, n in counts.items() if not v.strip())
    print(field, "ялгаатай:", len(counts), "хоосон:", blanks)
    for value, count in sorted(counts.items()):
        print(f"  {value!r}: {count}")
