# Ажил 2 — Код → нэгжийн тест (зөрүү илрүүлэлт)

- AI: ChatGPT (GPT-5, Free)
- Огноо: 2026-12-18

## Prompt 1 (спецификаци + код)

```
Доорх Python модулийн docstring нь СПЕЦИФИКАЦИ, код нь хэрэгжүүлэлт.
pytest тестүүд бич (parametrize ашигла, "import validators" гэж импортло,
нэг файл tests_ai/test_validators.py болгож өг).
ЧУХАЛ: код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич,
кодын одоогийн үр дүнд бүү тааруул. Кодыг бүү засварла.
Спецификаци тодорхойгүй тохиолдлыг тестийн тайлбарт тэмдэглэ.
```

Тэмдэглэл: эхний мессежид validators.py хавсаргагдаагүй тул AI кодыг хүссэн;
хоёр дахь мессежээр validators.py-ийн бүтэн агуулгыг (docstring + код) илгээсэн.

## AI-ийн гаралт

`tests_ai/test_validators.py` — AI-ийн өгсөн код. Чатаас хуулахад `#` тайлбар мөр ба
догол мөр эвдэрсэн тул ЗӨВХӨН хэлбэрийг сэргээсэн (утга, тест, хүлээлт өөрчлөгдөөгүй).
- is_valid_email: 14 тохиолдол; password_strength: 14 + boundary 4;
- тодорхойгүй 6 тохиолдлыг `pytest.skip` хийж шийдвэр гаргаагүй.

## Prompt 2 — туршилт: ЗӨВХӨН код (docstring-гүй), ChatGPT-ийн ШИНЭ чат

```
Доорх Python модульд pytest тестүүд бич (parametrize ашигла,
"import validators" гэж импортло, нэг файл болгож өг).

def is_valid_email(email):
    if "@" not in email:
        return False
    if email.endswith("@test.com"):
        return False
    return True


def password_strength(pw):
    if len(pw) < 8:
        return "weak"
    has_digit = any(c.isdigit() for c in pw)
    has_alpha = any(c.isalpha() for c in pw)
    if has_digit and has_alpha:
        return "strong"
    return "medium"
```

AI-ийн гаралт: `tests_ai_code_only/test_validators.py` (17 тохиолдол; чатаас хуулахад
эвдэрсэн `#` ба догол мөрийг л сэргээсэн). Олон `@`, `@`-ийн дараа `.`, хоосон локал хэсэг
зэрэг тохиолдол НЭГ Ч алга — AI кодыг "үнэн" гэж үзэж зөвхөн одоогийн зан төлөвийг шалгасан.
