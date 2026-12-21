import re
import unicodedata

_EMAIL = re.compile(r"(?i)[\w.!#$%&'*+/=?^_\x60{|}~-]+@[\w-]+(?:\.[\w-]+)+")
_IBAN = re.compile(r"(?i)(?<!\w)TR(?:[\s-]*\d){24}(?!\w)")
_PHONE = re.compile(
    r"(?<!\d)(?:(?:\+?90|0090|0)[\s.\-]*)?"
    r"(?:\(\s*[2-5]\d{2}\s*\)|[2-5]\d{2})[\s.\-]*"
    r"\d{3}[\s.\-]*\d{2}[\s.\-]*\d{2}(?!\d)"
)
_ID = re.compile(r"(?<!\d)\d(?:[\s-]*\d){10}(?!\d)")


def normalize_text(value: str) -> str:
    text = unicodedata.normalize("NFKC", value)
    return "".join(character for character in text if unicodedata.category(character) != "Cf")


def mask_personal_data(value: str) -> str:
    text = normalize_text(value)
    for pattern, replacement in (
        (_EMAIL, "[E-POSTA]"),
        (_IBAN, "[IBAN]"),
        (_PHONE, "[TELEFON]"),
        (_ID, "[T.C. KİMLİK]"),
    ):
        text = pattern.sub(replacement, text)
    return text
