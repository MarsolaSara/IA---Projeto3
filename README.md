# Agente de Tarefas com Trello

Agente criado com Google ADK para consultar e automatizar tarefas em um quadro do Trello.

## Recursos

- Lista tarefas por status.
- Consulta detalhes de uma tarefa.
- Cria novas tarefas.
- Move tarefas entre listas como pendente, em andamento e concluida.
- Usa o Trello como fonte real antes de responder sobre tarefas.

## Configuracao

1. Crie e ative um ambiente virtual.
2. Instale as dependencias:

```powershell
pip install -r requirements.txt
```

3. Copie `agentesTarefas/.env.example` para `agentesTarefas/.env`.
4. Preencha suas chaves do Google e do Trello no `.env`.

## Executar

```powershell
adk web . --host 127.0.0.1 --port 8000
```

Ou para testar pelo terminal:

```powershell
adk run agentesTarefas "Quais tarefas eu tenho?"
```
