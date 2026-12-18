import pytest
import validators

# ==========================================
# is_valid_email(email) тестүүд
# ==========================================

@pytest.mark.parametrize(
    "email, expected",
    [
        # Зөв и-мэйл хаягууд
        ("user@example.com", True),
        ("a@b.co", True),
        ("test123@gmail.com", True),
        ("user@mail.domain.org", True),

        # @ тэмдэгт байхгүй
        ("userexample.com", False),
        ("example.com", False),

        # @ тэмдэгт яг нэг байх ёстой
        ("user@@example.com", False),
        ("us@er@example.com", False),

        # @-ийн дараах хэсэгт цэг байх ёстой
        ("user@examplecom", False),
        ("user@domain", False),

        # @-ийн өмнөх хэсэг хоосон биш байх ёстой
        ("@example.com", False),

        # test.com домэйныг зөвшөөрөхгүй
        ("user@test.com", False),
        ("admin@test.com", False),

        # Хоосон утга
        ("", False),
    ],
)
def test_is_valid_email(email, expected):
    assert validators.is_valid_email(email) == expected


# ==========================================
# password_strength(pw) тестүүд
# ==========================================

@pytest.mark.parametrize(
    "password, expected",
    [
        # Weak: урт 8-аас бага
        ("", "weak"),
        ("a", "weak"),
        ("abc", "weak"),
        ("1234567", "weak"),
        ("Abc1234", "weak"),

        # Medium: урт >= 8 боловч тоо эсвэл үсэг дутуу
        ("abcdefgh", "medium"),
        ("12345678", "medium"),
        ("ABCDEFGH", "medium"),
        ("!!!!!!!!", "medium"),

        # Strong: урт >= 8, тоо болон үсэг хоёулаа байна
        ("abc12345", "strong"),
        ("Password1", "strong"),
        ("1234567a", "strong"),
        ("AbCdEf123", "strong"),
        ("abc12345!", "strong"),
    ],
)
def test_password_strength(password, expected):
    assert validators.password_strength(password) == expected


# ==========================================
# Boundary тестүүд
# ==========================================

@pytest.mark.parametrize(
    "password, expected",
    [
        ("abc1234", "weak"),  # Урт 7
        ("abc12345", "strong"),  # Урт 8
        ("abcdefgh", "medium"),  # Урт 8, зөвхөн үсэг
        ("12345678", "medium"),  # Урт 8, зөвхөн тоо
    ],
)
def test_password_strength_boundary(password, expected):
    assert validators.password_strength(password) == expected


# ==========================================
# Тодорхойгүй нөхцөлүүд
# ==========================================

@pytest.mark.parametrize(
    "email",
    [
        " user@example.com ",
        "user@sub.test.com",
        "user@.com",
        "user@domain.",
        "user name@example.com",
        "user@domain..com",
    ],
)
def test_email_unspecified_cases(email):
    """
    ТОДРУУЛАХ ШААРДЛАГАТАЙ:

    Спецификацид дараах нөхцөлүүдийн талаар тодорхой заагаагүй:
    - Эхлэл болон төгсгөлийн хоосон зайг зөвшөөрөх эсэх.
    - test.com нь зөвхөн яг домэйн байх уу,
      эсвэл sub.test.com зэрэг дэд домэйныг хамруулах эсэх.
    - Домэйны эхлэл, төгсгөлд цэг байж болох эсэх.
    - Хоосон зай болон дараалсан цэгийг зөвшөөрөх эсэх.

    Иймээс эдгээр нь PASS/FAIL шалгалт биш.
    Тестийн тайлбарт тодорхойгүй нөхцөлүүдийг баримтжуулав.
    """
    pytest.skip(
        f"Спецификацид тодорхойгүй нөхцөл: {email}"
    )
