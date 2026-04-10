# 🏗️ Arquitetura do Sistema LifeOS

## Visão Geral

```
┌─────────────────────────────────────────────────────────────┐
│                    LifeOS Opportunity Monitor                │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐              │
│  │  Fontes  │───▶│ Scraper  │───▶│  Dados   │              │
│  │  (Web)   │    │(Playwright)│   │  (JSON)  │              │
│  └──────────┘    └──────────┘    └────┬─────┘              │
│                                       │                     │
│                              ┌────────▼────────┐           │
│                              │    Matching      │           │
│                              │ (keywords+score) │           │
│                              └────────┬────────┘           │
│                                       │                     │
│                    ┌──────────────────┼──────────────┐      │
│                    ▼                  ▼              ▼      │
│              ┌──────────┐    ┌──────────┐    ┌──────────┐  │
│              │ Telegram  │    │  Email   │    │  Linear  │  │
│              │ (alertas) │    │(relatório)│   │ (tasks)  │  │
│              └──────────┘    └──────────┘    └──────────┘  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

## Componentes

### 1. Scraper (`scraper/main.py`)
- Acessa UNESCO Roster via Playwright (SPA Vue.js)
- Extrai dados de cada vaga (modal)
- Compara com histórico anterior
- Salva JSON + pasta individual por vaga

### 2. Matching
- Compara conteúdo da vaga com palavras-chave do perfil
- Calcula score de compatibilidade (0-100%)
- Filtra por palavras-chave de exclusão

### 3. Notificações (`notifications/central.py`)
- **Telegram:** Alertas rápidos para novas vagas
- **Email:** Relatório diário consolidado em HTML
- **Linear:** Cria issues automaticamente (via MCP)

### 4. Execução Diária (`run_daily.py`)
Orquestra o ciclo completo:
1. Scraping
2. Matching
3. Notificações (Telegram + Email)
4. Log no histórico

## Agendamento

### Windows Task Scheduler
```powershell
# Criar tarefa agendada (diária às 8h)
schtasks /Create /TN "LifeOS Opportunity Monitor" /TR "python run_daily.py" /SC DAILY /ST 08:00
```

### Linux/Mac cron
```bash
# Editar crontab
crontab -e

# Adicionar linha (diária às 8h)
0 8 * * * cd /path/to/lifeos-opportunities && python run_daily.py
```
