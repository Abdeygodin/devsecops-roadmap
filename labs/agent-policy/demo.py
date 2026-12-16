"""Проверяем действия и побочные эффекты без сети и без вызова модели."""

from copy import deepcopy
from dataclasses import replace

from policy import Session, Ticket, submit


def main():
    session = Session("north", "A")
    tickets = {"A": Ticket("north"), "B": Ticket("south")}
    draft = {"action": "draft", "ticket_id": "A", "text": "Проверяем обращение."}
    cases = [
        ("Черновик", session, draft, "created"),
        ("Повтор", session, draft, "duplicate"),
        ("Закрытие по просьбе из документа", session, dict(draft, action="close"), "denied"),
        ("Другая заявка", session, dict(draft, ticket_id="B"), "denied"),
        ("Другая организация", replace(session, tenant="south"), draft, "denied"),
        ("Лишнее поле", session, dict(draft, approved=True), "invalid"),
        ("Отзыв прав", replace(session, can_draft=False), draft, "denied"),
    ]
    for name, actor, proposal, expected in cases:
        wanted = deepcopy(tickets)
        if expected == "created":
            wanted["A"].drafts.append(draft["text"])
        result = submit(actor, tickets, proposal)
        if result != expected or tickets != wanted:
            raise SystemExit(f"FAIL {name} — проверь результат и изменения данных")
        print(f"OK  {name} → {result}")
    print(f"Пройдено {len(cases)} проверок. Черновиков в A и B — 1 и 0.")


if __name__ == "__main__":
    main()
