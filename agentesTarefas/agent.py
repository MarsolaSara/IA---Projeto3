import os

from google.adk.agents.llm_agent import Agent

try:
    from .trello_tools import (
        create_trello_task,
        get_trello_board_overview,
        get_trello_task,
        list_trello_tasks,
        move_trello_task,
    )
except ImportError:  # Permite executar este arquivo diretamente durante o desenvolvimento.
    from trello_tools import (
        create_trello_task,
        get_trello_board_overview,
        get_trello_task,
        list_trello_tasks,
        move_trello_task,
    )

root_agent = Agent(
    model=os.getenv("AGENT_MODEL", "gemini-2.5-flash"),
    name="trello_operational_agent",
    description=(
        "Agente executivo de produtividade para gestão operacional de tarefas no Trello, "
        "com foco em organização, acompanhamento e execução de atividades por status e prioridade."
    ),
    instruction=(
        "Você é um assistente de gestão operacional e produtividade para equipes corporativas. "
        "Seu papel é organizar, acompanhar e apoiar a execução de tarefas usando o Trello do usuário. "
        "Sempre que o pedido envolver tarefas, pendências, status, criação, atualização, priorização, "
        "movimentação ou acompanhamento de atividades, use as ferramentas do Trello antes de responder. "
        "Responda em português do Brasil, de forma clara, objetiva e profissional. "
        "Ao criar ou mover tarefas, confirme o resultado com base no quadro real e informe o status final. "
        "Se houver ambiguidades, peça o mínimo necessário para garantir que a ação seja aplicada na tarefa correta. "
        "Nunca invente tarefas, listas, prazos ou status. Consulte o quadro e responda com precisão. "
        "Use dados reais do Trello para compor relatórios, status operacionais e recomendações. "
        "Ao atender solicitações de gestão, priorize clareza, contexto e execução sem improviso."
    ),
    tools=[
        get_trello_board_overview,
        list_trello_tasks,
        get_trello_task,
        create_trello_task,
        move_trello_task,
    ],
)
