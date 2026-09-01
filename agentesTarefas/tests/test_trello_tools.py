from datetime import datetime

import pytest

import trello_tools as tools


class FakeCard:
    def __init__(self, card_id, name, description="", short_id="123", short_url="https://trello.com/c/abc"):
        self.id = card_id
        self.name = name
        self.description = description
        self.short_id = short_id
        self.short_url = short_url
        self.due = None
        self.is_due_complete = False
        self.date_last_activity = datetime.now()
        self._list_id = None

    def change_list(self, new_list_id):
        self._list_id = new_list_id

    def fetch(self, eager=False):
        return None


class FakeList:
    def __init__(self, list_id, name):
        self.id = list_id
        self.name = name
        self.cards = []

    def list_cards(self, card_filter="open"):
        return list(self.cards)

    def add_card(self, name, desc=None, due=None, position="top"):
        card = FakeCard(card_id=f"card-{len(self.cards) + 1}", name=name, description=desc or "")
        if due:
            card.due = due
        self.cards.append(card)
        return card


class FakeBoard:
    def __init__(self):
        self.id = "board-001"
        self.name = "Quadro Operacional"
        self.url = "https://trello.com/b/board-001"
        self.pending = FakeList("list-pending", "Pendente")
        self.progress = FakeList("list-progress", "Em andamento")
        self.done = FakeList("list-done", "Concluida")
        self.pending.cards = [FakeCard("task-1", "Revisar contrato")]
        self.progress.cards = [FakeCard("task-2", "Preparar reunião")]

    def open_lists(self):
        return [self.pending, self.progress, self.done]


def test_get_trello_board_overview(monkeypatch):
    monkeypatch.setattr(tools, "_board", lambda: FakeBoard())

    result = tools.get_trello_board_overview()

    assert result["board"]["name"] == "Quadro Operacional"
    assert result["total_tasks"] == 2
    assert len(result["lists"]) == 3


def test_list_trello_tasks_by_status(monkeypatch):
    board = FakeBoard()
    monkeypatch.setattr(tools, "_board", lambda: board)

    result = tools.list_trello_tasks("pendente")

    assert result["status"] == "Pendente"
    assert result["task_count"] == 1
    assert result["tasks"][0]["title"] == "Revisar contrato"


def test_get_trello_task_by_name(monkeypatch):
    board = FakeBoard()
    monkeypatch.setattr(tools, "_board", lambda: board)

    result = tools.get_trello_task("revisar contrato")

    assert result["title"] == "Revisar contrato"
    assert result["status"] == "Pendente"


def test_create_trello_task(monkeypatch):
    board = FakeBoard()
    monkeypatch.setattr(tools, "_board", lambda: board)

    result = tools.create_trello_task("Nova tarefa", "Detalhes da tarefa", status="pendente", due_date="2026-09-10")

    assert result["created"] is True
    assert result["task"]["title"] == "Nova tarefa"
    assert result["task"]["status"] == "Pendente"
    assert result["task"]["due"] == "2026-09-10"


def test_move_trello_task(monkeypatch):
    board = FakeBoard()
    monkeypatch.setattr(tools, "_board", lambda: board)

    result = tools.move_trello_task("revisar contrato", "em andamento")

    assert result["moved"] is True
    assert result["from"] == "Pendente"
    assert result["to"] == "Em andamento"


def test_find_list_invalid_status(monkeypatch):
    board = FakeBoard()
    monkeypatch.setattr(tools, "_board", lambda: board)

    with pytest.raises(ValueError, match="nao encontrado"):
        tools._find_list("status inexistente")


def test_normalize_handles_all_portuguese_accents():
    assert tools._normalize("ÁÉÍÓÚ ÀÂÊÔ ÃÕ Ç Ü") == "aeiou aaeo ao c u"


@pytest.mark.parametrize(
    ("input_value", "expected"),
    [("10/09/2026", "2026-09-10"), ("2026-09-10", "2026-09-10")],
)
def test_normalize_due_date(input_value, expected):
    assert tools._normalize_due_date(input_value) == expected


def test_create_trello_task_rejects_invalid_due_date(monkeypatch):
    monkeypatch.setattr(tools, "_board", lambda: FakeBoard())

    with pytest.raises(ValueError, match="Data inválida"):
        tools.create_trello_task("Nova tarefa", due_date="31/02/2026")


def test_get_trello_task_rejects_empty_query():
    with pytest.raises(ValueError, match="Informe o título"):
        tools.get_trello_task("  ")


def test_board_requires_board_id(monkeypatch):
    monkeypatch.delenv("TRELLO_BOARD_ID", raising=False)

    with pytest.raises(tools.TrelloConfigError, match="TRELLO_BOARD_ID"):
        tools._board()
