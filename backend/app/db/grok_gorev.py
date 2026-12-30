"""Grok (xAI) ile rastgele meslek görevleri üretir. Yalnızca test amaçlıdır.

Kullanım (backend/ içinde):
    XAI_API_KEY=... XAI_MODEL=... python -m app.db.grok_gorev 5
"""

import json
import os
import random
import sys
from http.client import HTTPSConnection

from app.db.meslek_seed import add_task, ensure_lesson
from app.db.session import session_scope

FIELDS = (
    "tıp",
    "lojistik",
    "askerî eğitim ve ikmal",
    "eğitim",
    "hukuk",
    "tarım",
    "turizm",
    "bankacılık",
    "inşaat",
    "enerji",
    "gazetecilik",
    "aşçılık",
)
SYSTEM = (
    "Türkçe prompt yazma alıştırmaları hazırlıyorsun. Her görev, verilen meslek alanında "
    "kurgusal bir proje anlatsın ve öğrenciden bunun için bir prompt yazmasını istesin. "
    "Gerçek kişi veya kurum, kişisel veri, silah, operasyon planı, teşhis veya tedavi "
    "kararı içermesin. Yalnızca şu JSON'u döndür: "
    '{"gorevler": [{"gorev": "...", "zorluk": 1}]}. zorluk 1 ile 5 arasında tam sayıdır.'
)


def generate(count: int, key: str, model: str) -> list[tuple[str, int]]:
    fields = [random.choice(FIELDS) for _ in range(count)]
    connection = HTTPSConnection("api.x.ai", timeout=60)
    try:
        connection.request(
            "POST",
            "/v1/chat/completions",
            body=json.dumps(
                {
                    "model": model,
                    "messages": [
                        {"role": "system", "content": SYSTEM},
                        {"role": "user", "content": "Alanlar: " + ", ".join(fields)},
                    ],
                    "response_format": {"type": "json_object"},
                }
            ).encode(),
            headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
        )
        response = connection.getresponse()
        if response.status != 200:
            raise SystemExit(f"xAI isteği başarısız: HTTP {response.status}")
        body = json.loads(response.read())
    finally:
        connection.close()
    return parse(body["choices"][0]["message"]["content"], count)


def parse(content: str, count: int) -> list[tuple[str, int]]:
    tasks = []
    for item in json.loads(content)["gorevler"][:count]:
        text, level = item.get("gorev"), item.get("zorluk")
        if isinstance(text, str) and 20 <= len(text.strip()) <= 1000 and level in range(1, 6):
            tasks.append((text.strip(), int(level)))
    return tasks


def main() -> None:
    key, model = os.environ.get("XAI_API_KEY"), os.environ.get("XAI_MODEL")
    if not key or not model:
        raise SystemExit("XAI_API_KEY ve XAI_MODEL ortam değişkenlerini tanımlayın.")
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    if not 1 <= count <= 20:
        raise SystemExit("Görev sayısı 1 ile 20 arasında olmalı.")
    tasks = generate(count, key, model)
    with session_scope() as session:
        lesson = ensure_lesson(
            session,
            "Grok deneme görevleri",
            99,
            "Yapay zekânın ürettiği kurgusal test görevleri. İçerik eğitmen tarafından "
            "denetlenmelidir.",
        )
        for text, level in tasks:
            if add_task(session, lesson, text, level):
                print(f"+ [{level}/5] {text}")


if __name__ == "__main__":
    main()
