import os
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any
from unicodedata import combining, normalize

from dotenv import load_dotenv
from trello import TrelloClient


load_dotenv(Path(__file__).with_name(".env"))

STATUS_ALIASES = {
    "pendente": ("pendente", "pendentes", "a fazer", "afazer", "todo", "to do", "backlog"),
    "em andamento": (
        "em andamento",
        "andamento",
        "fazendo",
        "doing",
        "in progress",
        "progresso",
    ),
    "concluida": (
        "concluida",
        "concluido",
        "concluidos",
        "feito",
        "feitos",
        "done",
        "finalizado",
        "finalizada",
    ),
}


class TrelloConfigError(RuntimeError):
    """Erro de conexão ou de configuração do Trello."""


def _client() -> TrelloClient:
    api_key = os.getenv("TRELLO_API_KEY")
    api_secret = os.getenv("TRELLO_API_SECRET")
    token = os.getenv("TRELLO_TOKEN")

    missing = [
        name
        for name, value in {
            "TRELLO_API_KEY": api_key,
            "TRELLO_API_SECRET": api_secret,
            "TRELLO_TOKEN": token,
        }.items()
        if not value
    ]
    if missing:
        raise TrelloConfigError(
            "Configure as variáveis do Trello no arquivo .env: "
            + ", ".join(missing)
        )

    return TrelloClient(api_key, api_secret, token)


def _board():
    board_id = os.getenv("TRELLO_BOARD_ID")
    if not board_id:
        raise TrelloConfigError("TRELLO_BOARD_ID não foi informado.")
    return _client().get_board(board_id)


def _normalize(value: Any) -> str:
    if value is None:
        return ""

    value = str(value).lower().strip().replace("–", "-").replace("—", "-")
    return "".join(character for character in normalize("NFKD", value) if not combining(character))


def _normalize_due_date(due_date: str | None) -> str | None:
    if not due_date:
        return None

    value = str(due_date).strip()
    if not value:
        return None

    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        try:
            return datetime.strptime(value, "%d/%m/%Y").date().isoformat()
        except ValueError as exc:
            raise ValueError(
                "Data inválida. Use AAAA-MM-DD, uma data/hora ISO ou DD/MM/AAAA."
            ) from exc

    return parsed.date().isoformat() if "T" not in value else value


def _card_to_dict(card, list_name: str) -> dict[str, Any]:
    return {
        "id": getattr(card, "id", None),
        "short_id": getattr(card, "short_id", None),
        "title": getattr(card, "name", None),
        "description": getattr(card, "description", None),
        "status": list_name,
        "due": getattr(card, "due", None) or None,
        "due_complete": bool(getattr(card, "is_due_complete", False)),
        "url": getattr(card, "short_url", None),
        "last_activity": getattr(card.date_last_activity, "isoformat", lambda: None)()
        if getattr(card, "date_last_activity", None)
        else None,
    }


def _lists_by_name() -> dict[str, Any]:
    board = _board()
    return {trello_list.name: trello_list for trello_list in board.open_lists()}


def _find_list(status: str):
    if not status or not str(status).strip():
        raise ValueError("Informe um status ou lista válida para consultar o Trello.")

    lists = _lists_by_name()
    normalized_status = _normalize(status)

    for list_name, trello_list in lists.items():
        if _normalize(list_name) == normalized_status:
            return trello_list

    aliases = STATUS_ALIASES.get(normalized_status, (normalized_status,))
    for list_name, trello_list in lists.items():
        normalized_name = _normalize(list_name)
        if any(alias in normalized_name or normalized_name in alias for alias in aliases):
            return trello_list

    available = ", ".join(lists.keys()) or "nenhuma"
    raise ValueError(f"Lista/status '{status}' nao encontrado. Listas disponiveis: {available}")


def _all_cards() -> list[tuple[Any, str]]:
    cards: list[tuple[Any, str]] = []
    for trello_list in _board().open_lists():
        for card in trello_list.list_cards(card_filter="open"):
            cards.append((card, trello_list.name))
    return cards


def _find_card(task: str):
    if not task or not str(task).strip():
        raise ValueError("Informe o título, ID ou URL da tarefa.")

    query = _normalize(task)
    best_match = None
    best_score = 0.0

    for card, list_name in _all_cards():
        candidates = [
            getattr(card, "id", None),
            str(getattr(card, "short_id", "")),
            getattr(card, "name", None),
            getattr(card, "short_url", None),
        ]
        if any(query == _normalize(candidate) for candidate in candidates if candidate):
            return card, list_name

        title_score = SequenceMatcher(None, query, _normalize(getattr(card, "name", ""))).ratio()
        if query in _normalize(getattr(card, "name", "")):
            title_score += 0.25
        if title_score > best_score:
            best_match = (card, list_name)
            best_score = title_score

    if best_match and best_score >= 0.45:
        return best_match

    raise ValueError(f"Tarefa '{task}' nao encontrada no quadro.")


def get_trello_board_overview() -> dict[str, Any]:
    """Retorna um resumo completo do quadro do Trello com listas e tarefas ativas."""
    board = _board()
    lists: list[dict[str, Any]] = []

    for trello_list in board.open_lists():
        cards = [_card_to_dict(card, trello_list.name) for card in trello_list.list_cards(card_filter="open")]
        lists.append(
            {
                "id": trello_list.id,
                "name": trello_list.name,
                "task_count": len(cards),
                "tasks": cards,
            }
        )

    return {
        "board": {"id": board.id, "name": board.name, "url": board.url},
        "lists": lists,
        "total_tasks": sum(item["task_count"] for item in lists),
    }


def list_trello_tasks(status: str = "all") -> dict[str, Any]:
    """Lista tarefas abertas do Trello. Use status 'all' ou nomes como pendente, em andamento e concluida."""
    if _normalize(status) in ("all", "todas", "todos", "geral"):
        return get_trello_board_overview()

    trello_list = _find_list(status)
    cards = [_card_to_dict(card, trello_list.name) for card in trello_list.list_cards(card_filter="open")]
    return {"status": trello_list.name, "task_count": len(cards), "tasks": cards}


def get_trello_task(task: str) -> dict[str, Any]:
    """Busca uma tarefa do Trello por título, ID, short ID ou URL e retorna detalhes."""
    card, list_name = _find_card(task)
    return _card_to_dict(card, list_name)


def create_trello_task(
    title: str,
    description: str = "",
    status: str = "pendente",
    due_date: str = "",
) -> dict[str, Any]:
    """Cria uma tarefa no Trello em uma lista/status válida."""
    if not title or not str(title).strip():
        raise ValueError("O título da tarefa não pode estar vazio.")

    target_list = _find_list(status)
    due = _normalize_due_date(due_date)
    card = target_list.add_card(name=str(title).strip(), desc=description or None, due=due or None, position="top")
    return {"created": True, "task": _card_to_dict(card, target_list.name)}


def move_trello_task(task: str, status: str) -> dict[str, Any]:
    """Move uma tarefa do Trello para outra lista/status."""
    card, previous_status = _find_card(task)
    target_list = _find_list(status)
    card.change_list(target_list.id)
    card.fetch(eager=False)
    return {
        "moved": True,
        "from": previous_status,
        "to": target_list.name,
        "task": _card_to_dict(card, target_list.name),
    }


__all__ = [
    "get_trello_board_overview",
    "list_trello_tasks",
    "get_trello_task",
    "create_trello_task",
    "move_trello_task",
    "TrelloConfigError",
]
