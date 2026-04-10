# 📘 Guia de Uso - LifeOS Opportunity Monitor

## Instalação

```bash
cd lifeos-opportunities
pip install -r requirements.txt
playwright install chromium
```

## Configuração

### 1. Credenciais
```bash
cp .env.example .env
```

Edite o `.env`:
```
TELEGRAM_BOT_TOKEN=123456:ABC-xxx
TELEGRAM_CHAT_ID=987654321
EMAIL_FROM=seu_email@gmail.com
EMAIL_APP_PASSWORD=senha_app_16chars
EMAIL_TO=seu_email@gmail.com
```

### 2. Obter Token do Telegram
1. Abra o Telegram e busque por `@BotFather`
2. Envie `/newbot` e siga as instruções
3. Copie o TOKEN fornecido
4. Busque seu bot e envie `/start`
5. Acesse `https://api.telegram.org/bot<TOKEN>/getUpdates` para obter o `chat_id`

### 3. App Password do Gmail
1. Acesse https://myaccount.google.com/apppasswords
2. Crie uma App Password para "Mail"
3. Use a senha de 16 caracteres no `.env`

## Uso

### Scraping Manual
```bash
python scraper/main.py          # Modo headless
python scraper/main.py --headed # Com browser visível
```

### Testar Notificações
```bash
python notifications/central.py --test
```

### Execução Diária Completa
```bash
python run_daily.py
```

### Agendar no Windows
```powershell
schtasks /Create /TN "LifeOS Monitor" /TR "python C:\path\to\run_daily.py" /SC DAILY /ST 08:00
```

## Estrutura de Dados

### `data/oportunidades.json`
Índice de todas as vagas monitoradas:
```json
{
  "ultima_atualizacao": "2026-04-09T08:00:00",
  "total_vagas": 15,
  "novas": 2,
  "atualizadas": 1,
  "vagas": [...]
}
```

### `data/vagas/{id}_{projeto}_{edital}/`
Cada vaga tem sua pasta com:
- `detalhes.json` - Dados estruturados
- `conteudo_modal.txt` - Texto completo do modal

### `data/historico/run_{data}.json`
Snapshot de cada execução para rastreabilidade.

## Configurar Palavras-Chave

Edite `config/settings.json`:
```json
"matching": {
  "profile_keywords": ["storytelling", "dados", "gestão de projetos"],
  "exclude_keywords": ["arquitetura", "engenharia civil"]
}
```
