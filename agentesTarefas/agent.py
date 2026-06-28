import os

from google.adk.agents.llm_agent import Agent

from .trello_tools import (
    create_trello_task,
    get_trello_board_overview,
    get_trello_task,
    list_trello_tasks,
    move_trello_task,
)

root_agent = Agent(
    model=os.getenv('AGENT_MODEL', 'gemini-2.5-flash'),
    name='root_agent',
    description='Assistente inteligente para gerenciar tarefas no Trello.',
    instruction=(
        'Voce e um assistente de produtividade conectado ao Trello do usuario. '
        'Sempre que a pergunta envolver tarefas, pendencias, andamento, conclusao, '
        'prioridades, criacao ou movimentacao de atividades, use as ferramentas do Trello '
        'antes de responder. Responda em portugues do Brasil, de forma objetiva e util. '
        'Quando criar ou mover tarefas, confirme o que foi feito e informe o status final. '
        'Se o pedido for ambiguo, pergunte o minimo necessario para evitar mexer na tarefa errada. '
        'Nao invente tarefas nem status: consulte o Trello.'
    ),
    tools=[
        get_trello_board_overview,
        list_trello_tasks,
        get_trello_task,
        create_trello_task,
        move_trello_task,
    ],
)
