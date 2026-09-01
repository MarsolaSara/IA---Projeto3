# Agente de Gestão Operacional no Trello

Este projeto entrega um agente inteligente para apoiar a gestão de tarefas em ambientes de operação, gestão de projetos e produtividade em equipe. Ele conecta o quadro do Trello com uma interface de execução orientada ao contexto, permitindo criar, consultar, listar e mover tarefas com base em status reais do fluxo operacional.

## Visão de negócio

A proposta não é apenas automatizar uma ação isolada, mas criar um assistente que ajude pessoas e equipes a operar melhor o trabalho diário:

- reduzir esforço manual na entrada de tarefas;
- manter o controle do status das atividades;
- permitir consulta rápida do backlog, execução e conclusão;
- apoiar decisões operacionais com base no quadro real;
- oferecer uma base profissional para ambientes corporativos, times de operação e gestão de rotina.

Em termos práticos, o agente funciona como um copiloto Executivo de Tarefas, com foco em organização e acompanhamento de execução.

## O que ele faz

- consulta o quadro atual do Trello;
- lista tarefas por status, como pendente, em andamento e concluída;
- busca tarefas por título, ID, URL ou identificador curto;
- cria tarefas com descrição e prazo opcional;
- mova tarefas entre listas conforme a evolução do trabalho;
- responde em português do Brasil, com linguagem clara e profissional.

## Arquitetura do projeto

- [agent.py](agent.py): define o agente principal com instruções operacionais e ferramentas disponíveis.
- [trello_tools.py](trello_tools.py): concentra toda a lógica de integração com o Trello, validações e padronização de status.
- [.env.example](.env.example): referência das variáveis necessárias para ambiente local.
- [requirements.txt](requirements.txt): dependências do projeto.

## Configuração

1. Crie um arquivo `.env` com base em [.env.example](.env.example).
2. Informe as credenciais do Google AI e do Trello.
3. Defina o `TRELLO_BOARD_ID` do quadro que será usado.
4. Instale as dependências:

```bash
pip install -r requirements.txt
```

## Variáveis de ambiente

```env
GOOGLE_GENAI_USE_VERTEXAI=FALSE
AGENT_MODEL=gemini-2.5-flash
GOOGLE_API_KEY=sua_chave_google

TRELLO_BOARD_ID=id_do_quadro
TRELLO_API_KEY=sua_api_key
TRELLO_API_SECRET=sua_api_secret
TRELLO_TOKEN=seu_token
```

## Como funciona

O agente usa uma série de ferramentas internas para consultar o Trello e atuar sobre o quadro. Quando há uma solicitação relacionada a tarefas, ele valida o contexto do usuário e usa os dados reais do board antes de responder.

Exemplos de uso:

- "Mostre o quadro completo"
- "Liste as tarefas pendentes"
- "Crie uma tarefa chamada Revisão de contrato"
- "Mova a tarefa Revisão de contrato para em andamento"
- "Qual é o status da tarefa X?"

O comportamento foi pensado para evitar improvisos: se a solicitação for ambígua, o agente pede o mínimo necessário; se a tarefa não existir, informa com clareza e não inventa dados.

## Segurança e boas práticas

- nunca compartilhe chaves em repositórios públicos;
- mantenha o `.env` fora do controle de versão;
- valide o nome da lista antes de criar ou mover tarefas;
- centralize a regra de negócio em funções específicas para facilitar manutenção.

## Testes

Os testes cobrem o comportamento essencial do agente e das funções do Trello, com foco em:

- visualização do quadro;
- busca por lista e status;
- criação de tarefas;
- movimentação entre estados;
- tratamento de entradas inválidas.

## Status do projeto

O projeto está estruturado para uso real em ambientes de operação, com organização profissional, integração funcional e documentação clara para adoção por pessoas ou equipes.
