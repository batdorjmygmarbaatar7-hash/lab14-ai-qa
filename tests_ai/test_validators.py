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

# Тестийн засвар (Ажил 2c): AI тодорхойгүй 6 тохиолдлыг pytest.skip хийж шийдвэр
# гаргаагүй байсан. Шийдвэр: спецификацийн 4 дүрмийг ҮГЧЛЭН мөрдөнө — 4 дүрмийг
# хангасан бол True. Спекэд зай, дараалсан цэг, домэйны эхэнд/төгсгөлд цэгийн
# тухай дүрэм алга тул эдгээрийг хүлээж авна (README "Тодруулах асуулт"-д бичсэн).
# A@TEST.COM: домэйн нэр том/жижиг үсэг ялгадаггүй тул test.com-той ижил -> False.
@pytest.mark.parametrize(
    "email, expected",
    [
        (" user@example.com ", True),   # зайн тухай дүрэм спекэд алга
        ("user@sub.test.com", True),    # спек зөвхөн test.com-ийг хориглоно, дэд домэйныг биш
        ("user@.com", True),            # '@'-ийн дараа '.' бий (дүрэм 2 үгчлэн хангагдсан)
        ("user@domain.", True),         # '.' бий
        ("user name@example.com", True),  # зайн тухай дүрэм спекэд алга
        ("user@domain..com", True),     # дараалсан цэгийн тухай дүрэм алга
        ("A@TEST.COM", False),          # test.com домэйн, том үсгээр
    ],
)
def test_email_unspecified_cases_decided(email, expected):
    assert validators.is_valid_email(email) == expected
