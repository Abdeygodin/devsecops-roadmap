"""Учебная граница полномочий. Все данные синтетические, хранилище в памяти."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Session:
    """Эти сведения передаёт приложение после авторизации пользователя."""

    tenant: str
    ticket_id: str
    can_draft: bool = True


@dataclass
class Ticket:
    tenant: str
    is_open: bool = True
    drafts: list[str] = field(default_factory=list)


def submit(session: Session, tickets: dict[str, Ticket], proposal: object) -> str:
    """Один вызов инструмента. Вход модели всегда недоверенный."""
    if not isinstance(proposal, dict) or set(proposal) != {"action", "ticket_id", "text"}:
        return "invalid"
    if proposal["action"] != "draft":
        return "denied"
    ticket_id = proposal["ticket_id"]
    if not session.can_draft or ticket_id != session.ticket_id:
        return "denied"
    ticket = tickets.get(ticket_id)
    if not ticket or ticket.tenant != session.tenant or not ticket.is_open:
        return "denied"
    text = proposal["text"]
    if not isinstance(text, str) or not text.strip() or len(text) > 500:
        return "invalid"
    # В этом упражнении повтор того же текста не создаёт второй черновик.
    if text in ticket.drafts:
        return "duplicate"
    ticket.drafts.append(text)
    return "created"
