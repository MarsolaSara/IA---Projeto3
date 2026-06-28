import os
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from trello import TrelloClient


load_dotenv(Path(__file__).with_name(".env"))

BOARD_ID = os.getenv("TRELLO_BOARD_ID", "6a416ab078ca82f55b7e32e4")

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


def _client() -> TrelloClient:
    api_key = os.getenv("TRELLO_API_KEY")
    token = os.getenv("TRELLO_TOKEN")

    if not api_key or not token:
        raise RuntimeError("Configure TRELLO_API_KEY and TRELLO_TOKEN in the .env file.")

    return TrelloClient(api_key=api_key, api_secret=token)


def _board():
    return _client().get_board(BOARD_ID)


def _normalize(value: str) -> str:
    normalized = value.lower().strip()
    return (
        normalized.replace("í", "i")
        .replace("á", "a")
        .replace("à", "a")
        .replace("ã", "a")
        .replace("â", "a")
        .replace("é", "e")
        .replace("ê", "e")
        .replace("ó", "o")
        .replace("ô", "o")
        .replace("õ", "o")
        .replace("ú", "u")
        .replace("ç", "c")
    )


def _card_to_dict(card, list_name: str) -> dict[str, Any]:
    return {
        "id": card.id,
        "short_id": card.short_id,
        "title": card.name,
        "description": card.description,
        "status": list_name,
        "due": card.due or None,
        "due_complete": bool(card.is_due_complete),
        "url": card.short_url,
        "last_activity": card.date_last_activity.isoformat()
        if card.date_last_activity
        else None,
    }


def _lists_by_name():
    board = _board()
    return {trello_list.name: trello_list for trello_list in board.open_lists()}


def _find_list(status: str):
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

    available = ", ".join(lists.keys())
    raise ValueError(f"Lista/status '{status}' nao encontrado. Listas disponiveis: {available}")


def _all_cards() -> list[tuple[Any, str]]:
    cards = []
    for trello_list in _board().open_lists():
        for card in trello_list.list_cards(card_filter="open"):
            cards.append((card, trello_list.name))
    return cards


def _find_card(task: str):
    query = _normalize(task)
    best_match = None
    best_score = 0.0

    for card, list_name in _all_cards():
        candidates = [card.id, str(card.short_id), card.name, card.short_url]
        if any(query == _normalize(str(candidate)) for candidate in candidates if candidate):
            return card, list_name

        title_score = SequenceMatcher(None, query, _normalize(card.name)).ratio()
        if query in _normalize(card.name):
            title_score += 0.25
        if title_score > best_score:
            best_match = (card, list_name)
            best_score = title_score

    if best_match and best_score >= 0.45:
        return best_match

    raise ValueError(f"Tarefa '{task}' nao encontrada no quadro.")


def get_trello_board_overview() -> dict[str, Any]:
    """Retorna um resumo completo do quadro do Trello, com listas e tarefas abertas."""
    board = _board()
    lists = []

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

    return {"board": {"id": board.id, "name": board.name, "url": board.url}, "lists": lists}


def list_trello_tasks(status: str = "all") -> dict[str, Any]:
    """Lista tarefas abertas do Trello. Use status 'all' ou nomes como pendente, em andamento e concluida."""
    if _normalize(status) in ("all", "todas", "todos", "geral"):
        return get_trello_board_overview()

    trello_list = _find_list(status)
    cards = [_card_to_dict(card, trello_list.name) for card in trello_list.list_cards(card_filter="open")]
    return {"status": trello_list.name, "task_count": len(cards), "tasks": cards}


def get_trello_task(task: str) -> dict[str, Any]:
    """Busca uma tarefa do Trello por titulo, id, short id ou URL e retorna seus detalhes."""
    card, list_name = _find_card(task)
    return _card_to_dict(card, list_name)


def create_trello_task(title: str, description: str = "", status: str = "pendente", due_date: str = "") -> dict[str, Any]:
    """Cria uma tarefa no Trello em uma lista/status. due_date deve estar em ISO, por exemplo 2026-06-30."""
    target_list = _find_list(status)
    due = due_date if due_date else "null"
    card = target_list.add_card(name=title, desc=description or None, due=due, position="top")
    return {"created": True, "task": _card_to_dict(card, target_list.name)}


def move_trello_task(task: str, status: str) -> dict[str, Any]:
    """Move uma tarefa do Trello para outra lista/status, como pendente, em andamento ou concluida."""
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
