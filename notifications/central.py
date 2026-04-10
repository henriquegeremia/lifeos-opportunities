"""
LifeOS - Sistema Central de Notificações
Envia alertas por Telegram, Email e registra no Linear.
"""

import json
import os
import smtplib
import requests
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

DIR_BASE = Path(__file__).parent.parent
CONFIG_FILE = DIR_BASE / "config" / "settings.json"


def load_config():
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def load_env():
    env_file = DIR_BASE / ".env"
    env = {}
    if env_file.exists():
        with open(env_file, "r") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    env[key.strip()] = val.strip()
    return env


def send_telegram(message, config=None):
    """Envia mensagem por Telegram"""
    if config is None:
        config = load_config()
    env = load_env()

    if not config["notifications"]["telegram"]["enabled"]:
        print("⏭️ Telegram desabilitado")
        return False

    token = env.get(config["notifications"]["telegram"]["token_env"], "")
    chat_id = env.get(config["notifications"]["telegram"]["chat_id_env"], "")

    if not token or not chat_id:
        print("⚠️ Telegram: TOKEN ou CHAT_ID não configurados")
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "Markdown",
        "disable_web_page_preview": True
    }

    try:
        resp = requests.post(url, json=payload, timeout=10)
        if resp.status_code == 200:
            print("✅ Telegram enviado")
            return True
        else:
            print(f"❌ Telegram falhou: {resp.status_code} - {resp.text}")
            return False
    except Exception as e:
        print(f"❌ Telegram erro: {e}")
        return False


def send_email(subject, body, config=None):
    """Envia email com alerta"""
    if config is None:
        config = load_config()
    env = load_env()

    if not config["notifications"]["email"]["enabled"]:
        print("⏭️ Email desabilitado")
        return False

    smtp_server = config["notifications"]["email"]["smtp_server"]
    smtp_port = config["notifications"]["email"]["smtp_port"]
    from_email = env.get(config["notifications"]["email"]["from_env"], "")
    password = env.get(config["notifications"]["email"]["password_env"], "")
    to_email = env.get(config["notifications"]["email"]["to_env"], from_email)

    if not from_email or not password:
        print("⚠️ Email: credenciais não configuradas")
        return False

    msg = MIMEMultipart()
    msg["From"] = from_email
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "html", "utf-8"))

    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(from_email, password)
        server.send_message(msg)
        server.quit()
        print("✅ Email enviado")
        return True
    except Exception as e:
        print(f"❌ Email erro: {e}")
        return False


def format_vaga_alert(vaga):
    """Formata alerta de nova vaga"""
    score = vaga.get("match_score", 0)
    emoji = "🟢" if score >= 0.5 else "🟡" if score >= 0.3 else "🔴"

    return f"""
{emoji} *Nova Oportunidade Detectada!*

*{vaga.get('titulo', 'Sem título')}*

📋 *Projeto:* {vaga.get('projeto', '-')}
📄 *Edital:* {vaga.get('edital', '-')}
⏰ *Prazo:* {vaga.get('prazo', '-')}
🎯 *Match:* {score:.0%}

*Posição:*
{vaga.get('posicao', '-')[:300]}

📎 *Documentos:* {len(vaga.get('documentos', []))}
🔗 *URL:* https://roster.brasilia.unesco.org/app/selection-process-list
    """.strip()


def format_daily_report(result, novas, atualizadas):
    """Formata relatório diário"""
    total = result.get("total_vagas", 0)
    novas_count = len(novas)
    atualizadas_count = len(atualizadas)

    body = f"""
<h2>📊 LifeOS - Relatório Diário de Oportunidades</h2>
<p><strong>Data:</strong> {datetime.now().strftime('%d/%m/%Y %H:%M')}</p>

<h3>Resumo</h3>
<ul>
    <li>Total de vagas monitoradas: <strong>{total}</strong></li>
    <li>Novas vagas: <strong>{novas_count}</strong></li>
    <li>Vagas atualizadas: <strong>{atualizadas_count}</strong></li>
</ul>
"""

    if novas:
        body += "<h3>🆕 Novas Vagas</h3><ul>"
        for v in novas:
            score = v.get('match_score', 0)
            color = "green" if score >= 0.5 else "orange" if score >= 0.3 else "red"
            body += f"""<li style="color:{color}">
                <strong>{v.get('titulo', '-')[:80]}</strong><br/>
                Prazo: {v.get('prazo', '-')} | Match: {score:.0%}
            </li>"""
        body += "</ul>"

    body += f"""
<hr/>
<p><em>LifeOS Opportunity Monitor - Gerado automaticamente</em></p>
"""
    return body


def alert_novas_vagas(novas_vagas):
    """Envia alertas para novas vagas"""
    config = load_config()

    for vaga in novas_vagas:
        msg = format_vaga_alert(vaga)
        send_telegram(msg, config)

    # Relatório email consolidado
    if novas_vagas:
        subject = f"🆕 LifeOS: {len(novas_vagas)} nova(s) oportunidade(s)"
        body = format_daily_report({"total_vagas": 0}, novas_vagas, [])
        send_email(subject, body, config)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--test", action="store_true", help="Envia mensagem de teste")
    args = parser.parse_args()

    if args.test:
        send_telegram("🧪 *LifeOS Test*\nSistema de notificações funcionando!")
        send_email("LifeOS Test", "<h2>Teste LifeOS</h2><p>Sistema funcionando!</p>")
    else:
        print("Use --test para enviar mensagem de teste")
