# 🏠 LifeOS - Opportunity Monitoring System

Sistema centralizado de monitoramento de oportunidades (editais, consultas, concursos) com scraping automático, alertas e painel de notificações.

---

## 📁 Estrutura do Projeto

```
lifeos-opportunities/
├── scraper/                    # Scripts de scraping
│   ├── main.py                 # Scraper principal UNESCO Roster
│   ├── download_docs.py        # Download de documentos
│   └── monitors/               # Monitores de diferentes fontes
│       ├── unesco_monitor.py   # Monitor UNESCO
│       └── gov_monitor.py      # Monitor Gov.br
│
├── notifications/              # Sistema de notificações
│   ├── central.py              # Hub central de notificações
│   ├── email_alert.py          # Alertas por email
│   └── telegram_alert.py       # Alertas por Telegram
│
├── config/                     # Configurações
│   ├── settings.json           # Configurações gerais
│   ├── sources.json            # Fontes de dados monitoradas
│   └── keywords.json           # Palavras-chave para matching
│
├── data/                       # Dados extraídos
│   ├── vagas/                  # Pastas individuais por vaga
│   ├── oportunidades.json      # Índice de todas as oportunidades
│   └── historico/              # Histórico de execuções
│
├── docs/                       # Documentação
│   ├── RASTREABILIDADE.md      # Relatório de decisões
│   ├── ARQUITETURA.md          # Arquitetura do sistema
│   └── GUIA.md                 # Guia de uso
│
├── logs/                       # Logs de execução
├── requirements.txt            # Dependências Python
├── .env.example                # Variáveis de ambiente exemplo
├── .gitignore
├── run_daily.py                # Script de execução diária
└── README.md
```

---

## 🚀 Quick Start

```bash
# Instalar dependências
pip install -r requirements.txt
playwright install chromium

# Configurar credenciais
cp .env.example .env
# Editar .env com suas credenciais de email e Telegram

# Executar scraping manual
python scraper/main.py

# Executar monitoramento diário
python run_daily.py

# Enviar alerta de teste
python notifications/telegram_alert.py --test
```

---

## 📊 Fontes Monitoradas

| Fonte | URL | Frequência | Status |
|-------|-----|------------|--------|
| UNESCO Roster | roster.brasilia.unesco.org | Diária | ✅ Ativo |
| Gov.br Editais | gov.br (diversos) | Diária | 🔄 Planned |
| LinkedIn | linkedin.com | Manual | 🔄 Planned |

---

## 🔔 Canais de Notificação

| Canal | Uso | Configuração |
|-------|-----|-------------|
| **Email** | Alertas detalhados | SMTP no `.env` |
| **Telegram** | Alertas rápidos | Bot token + chat ID no `.env` |
| **Linear** | Tasks e updates | MCP integrado |
| **JSON/Log** | Rastreabilidade | Automático |

---

## 📋 Monitoramento Diário

O sistema executa diariamente:
1. **Scraper** - Busca novas oportunidades
2. **Comparator** - Compara com histórico anterior
3. **Matcher** - Filtra por palavras-chave do perfil
4. **Notifier** - Envia alertas por email/Telegram
5. **Logger** - Registra execução no histórico

---

## 🔧 Configuração de Alertas

### Telegram
1. Crie um bot com @BotFather
2. Obtenha o TOKEN
3. Envie /start para o bot e obtenha o CHAT_ID
4. Adicione ao `.env`

### Email
1. Use uma conta Gmail ou similar
2. Crie uma App Password
3. Adicione ao `.env`

---

## 📄 Relatórios

- **RASTREABILIDADE.md** - Histórico completo de decisões
- **oportunidades.json** - Índice atualizado de todas as vagas
- **logs/** - Logs de cada execução
