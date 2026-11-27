# PULSO — Service Desk Insights

**Uma leitura operacional de chamados, sem servidor e sem enviar dados para a nuvem.**

Pulso é uma ferramenta local em Python que valida um arquivo CSV de service desk, calcula indicadores de volume, fila e SLA e gera um relatório HTML independente, pronto para abrir no navegador.

## O que demonstra

- Python aplicado a um problema real de suporte e operações.
- Leitura e validação de dados tabulares com `csv`.
- Modelagem de regras de SLA por prioridade.
- Métricas operacionais reproduzíveis e exportação JSON.
- Geração segura de HTML com escape de dados de origem.
- Testes automatizados com `unittest`, sem dependências externas.

## Funcionalidades

- Valida cabeçalhos, campos obrigatórios, IDs duplicados, prioridades, datas e ordem cronológica.
- Interpreta timestamps ISO 8601; valores sem fuso horário são tratados como UTC.
- Calcula chamados resolvidos e em aberto, chamados abertos fora do SLA, percentual de resolução dentro do SLA e mediana/média de tempo de resolução.
- Apresenta distribuição por categoria, prioridade, equipe e canal.
- Gera `index.html` e `summary.json` numa pasta de saída.
- Permite definir `--as-of` para reproduzir o cálculo do backlog em uma data/hora específica.
- Processa os dados localmente; não envia arquivos para serviços externos.

## Regras de SLA demonstrativas

| Prioridade | Prazo de resolução |
|---|---:|
| P1 — Crítica | 4 horas |
| P2 — Alta | 8 horas |
| P3 — Normal | 24 horas |
| P4 — Baixa | 72 horas |

Esses limites são parâmetros ilustrativos do projeto, não uma recomendação universal nem uma política oficial de qualquer empresa. Ajuste `SLA_HOURS` em `pulso/analyzer.py` para o contrato ou operação analisada.

## Requisitos

- Python 3.11 ou superior.
- Nenhuma biblioteca de terceiros é necessária.

## Executar

Na raiz do projeto:

```bash
python -m pulso analyze sample-data/chamados-demo.csv --output build
```

Para obter um recorte reprodutível do backlog:

```bash
python -m pulso analyze sample-data/chamados-demo.csv --output build --as-of 2026-11-27T12:00:00-03:00
```

Abra `build/index.html` no navegador. Os indicadores também ficam em `build/summary.json`. Uma amostra pronta do relatório está em `sample-output/index.html`.

## Publicar em um repositório independente

O script `publish-to-github.ps1` foi preparado para a conta `eudessm`. Ele verifica a autenticação, interrompe se o repositório já existir, inicializa o Git, cria um repositório público novo, envia os arquivos e abre o GitHub Desktop quando encontrado. Execute-o somente depois de revisar os arquivos e os testes:

```powershell
.\publish-to-github.ps1
```

Requisitos: Git, GitHub CLI autenticado na conta `eudessm` e `git user.name`/`git user.email` configurados. O script não publica em repositórios existentes.

## Executar os testes

```bash
python -m unittest discover -s tests -v
```

A suíte cobre validação de CSV, timestamps, IDs duplicados, prioridades, ordem das datas, cálculo de SLA, fila em atraso, mediana de resolução e escape de conteúdo HTML. Consulte o resultado efetivo da execução no ambiente em que os testes forem rodados.

## Formato do CSV

O arquivo precisa conter estas colunas:

```csv
ticket_id,opened_at,resolved_at,priority,category,team,channel
INC-1001,2026-11-27T09:00:00-03:00,2026-11-27T10:30:00-03:00,P2,Acesso,N1,Portal
INC-1002,2026-11-27T09:15:00-03:00,,P1,Rede,N2,Telefone
```

`resolved_at` vazio indica chamado em aberto. Use IDs únicos e prioridades `P1`, `P2`, `P3` ou `P4`. Datas devem seguir ISO 8601.

## Estrutura

```text
.
├── pulso/
│   ├── __init__.py
│   ├── __main__.py
│   ├── analyzer.py
│   └── report.py
├── sample-data/
│   └── chamados-demo.csv
├── sample-output/
│   ├── index.html
│   └── summary.json
├── tests/
│   ├── test_analyzer.py
│   └── test_report.py
├── DESIGN-NOTES.md
├── LICENSE
├── README.md
├── pyproject.toml
└── publish-to-github.ps1
```

## Segurança e privacidade

- A execução é local e não realiza chamadas de rede.
- A base demonstrativa contém dados fictícios.
- O relatório escapa os valores recebidos do CSV antes de incluí-los no HTML.
- Não inclua nomes, e-mails, telefones, descrições sensíveis ou identificadores reais de usuários em arquivos públicos.
- Antes de analisar dados de trabalho, confirme autorização e remova ou anonimize informações pessoais.

## Limitações conhecidas

- O tempo de resolução é calculado em horas corridas, não em horas úteis ou calendário de feriados.
- O cálculo de SLA usa a data de abertura e a data de resolução; não considera pausas, reclassificações ou tempo de espera pelo solicitante.
- A aplicação não é um ITSM, não altera chamados e não possui integração com ferramentas de atendimento.
- O relatório é um artefato estático; cada execução gera uma nova leitura a partir do CSV fornecido.

## Licença

MIT. Consulte `LICENSE`.

---

# PULSO — Service Desk Insights (English)

**An operational view of service tickets, without a server or cloud upload.**

Pulso is a local Python tool that validates a service-desk CSV file, calculates volume, backlog and SLA indicators, and creates a standalone HTML report for a browser.

## What it demonstrates

- Python applied to support and operations analytics.
- Tabular data parsing and validation with the standard-library `csv` module.
- Priority-based SLA rules and reproducible operational metrics.
- JSON summary generation and safe HTML rendering.
- Automated tests with `unittest`, with no third-party runtime dependencies.

## Features

- Validates required columns, empty fields, duplicate IDs, priority values, timestamps and chronological order.
- Parses ISO 8601 timestamps; timezone-naive values are interpreted as UTC.
- Calculates resolved and open tickets, open tickets beyond SLA, resolution SLA compliance, and median/average resolution time.
- Breaks down ticket volume by category, priority, team and channel.
- Writes `index.html` and `summary.json` to an output directory.
- Supports `--as-of` for reproducible backlog calculations.
- Processes files locally and makes no external network requests.

## Demonstration SLA rules

| Priority | Resolution target |
|---|---:|
| P1 — Critical | 4 hours |
| P2 — High | 8 hours |
| P3 — Normal | 24 hours |
| P4 — Low | 72 hours |

These are illustrative project defaults, not a universal recommendation or an organization's official policy. Edit `SLA_HOURS` in `pulso/analyzer.py` to match the service contract being analyzed.

## Requirements

- Python 3.11 or newer.
- No third-party packages required.

## Run

```bash
python -m pulso analyze sample-data/chamados-demo.csv --output build
```

For a reproducible backlog cut-off:

```bash
python -m pulso analyze sample-data/chamados-demo.csv --output build --as-of 2026-11-27T12:00:00-03:00
```

Open `build/index.html` in a browser. Machine-readable metrics are also written to `build/summary.json`.

## Publish to a standalone repository

The `publish-to-github.ps1` script is prepared for the `eudessm` account. It checks authentication, stops if the repository already exists, initializes Git, creates a new public repository, pushes the project and opens GitHub Desktop when available. Review the files and test suite before running it:

```powershell
.\publish-to-github.ps1
```

Requirements: Git, GitHub CLI authenticated as `eudessm`, and configured `git user.name`/`git user.email`. The script will not publish into an existing repository.

## Tests

```bash
python -m unittest discover -s tests -v
```

The suite covers CSV validation, timestamps, duplicate IDs, priority values, chronology, SLA calculations, overdue backlog, median resolution time and HTML escaping. Check the actual test output in the environment where the suite is executed.

## CSV format

Required columns: `ticket_id`, `opened_at`, `resolved_at`, `priority`, `category`, `team`, and `channel`. An empty `resolved_at` means the ticket is still open. Use unique IDs, priorities `P1` through `P4`, and ISO 8601 timestamps.

## Security and privacy

- Runs locally and does not make network requests.
- Demo records are fictional.
- CSV values are HTML-escaped before rendering.
- Do not publish real names, email addresses, phone numbers, sensitive descriptions or user identifiers.
- Confirm authorization and anonymize personal information before processing workplace data.

## Known limitations

- Resolution time uses elapsed clock hours, not business hours or holiday calendars.
- SLA calculations do not account for paused clocks, priority changes or requester waiting time.
- Pulso is not an ITSM platform: it does not update tickets or integrate with service-management systems.
- The report is static and is regenerated from the supplied CSV on each run.

## License

MIT. See `LICENSE`.
