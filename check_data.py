"""Ажил 4: users.csv-ийн чанарыг шалгана.
Хэрэглээ: python3 check_data.py users.csv
Мөрийн дугаар: толгой мөр = 1, эхний өгөгдлийн мөр = 2 (Ажил 5-ын адил).
"""
import csv
import re
import sys

EMAIL_RE = r"[^@\s]+@[^@\s]+\.[^@\s]+"   # локал@домэйн.tld, зайгүй, '@' нэг

path = sys.argv[1]
with open(path, encoding="utf-8", newline="") as f:
    rows = list(enumerate(csv.DictReader(f), start=2))

print(f"Файл: {path}, мөрийн тоо: {len(rows)}")
problems = 0
emails = {}   # email -> [мөрийн дугаарууд], давхардал олоход

for n, r in rows:
    # 1) Хоосон талбар: багана бүрийн утга хоосон эсвэл зөвхөн зай бол
    for key, value in r.items():
        if value is None or value.strip() == "":
            print(f"Мөр {n}: {key} хоосон")
            problems += 1

    # 2) И-мэйлийн формат (утга байгаа үед л — хоосныг дээр тоолсон)
    email = (r.get("email") or "").strip()
    if email and not re.fullmatch(EMAIL_RE, email):
        print(f"Мөр {n}: email={email} — формат буруу")
        problems += 1

    # 3) Нас: бүхэл тоо, 0 < age < 120
    age = (r.get("age") or "").strip()
    if age:
        try:
            a = int(age)
        except ValueError:
            print(f"Мөр {n}: age={age} — тоо биш")
            problems += 1
        else:
            if not (0 < a < 120):
                print(f"Мөр {n}: age={a} — мужаас гадуур")
                problems += 1

    # 4) Давхардлыг тоолох: email бүр аль мөрүүдэд гарсныг цуглуулна
    if email:
        emails.setdefault(email.lower(), []).append(n)

# 5) Нэгээс олон мөрөнд гарсан email = давхардал
for email, ns in emails.items():
    if len(ns) > 1:
        print(f"Мөр {', '.join(map(str, ns))}: {email} давхардсан")
        problems += 1

print(f"Нийт асуудал: {problems}")
