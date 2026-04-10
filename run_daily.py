"""
LifeOS - Execução Diária
Orquestra scraping, matching e notificações.
Pode ser agendado via Task Scheduler (Windows) ou cron (Linux/Mac).
"""

import json
import sys
from pathlib import Path
from datetime import datetime

DIR_BASE = Path(__file__).parent
sys.path.insert(0, str(DIR_BASE))

from scraper.main import scrape_unesco
from notifications.central import alert_novas_vagas, send_telegram, send_email, format_daily_report


def run_daily():
    """Executa o ciclo diário completo"""
    print(f"\n{'='*60}")
    print(f"🔄 LifeOS - Execução Diária")
    print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")

    # 1. Scraping
    print("🔍 Fase 1: Scraping...")
    result, novas, atualizadas = scrape_unesco(headless=True)

    # 2. Notificações
    print("\n🔔 Fase 2: Notificações...")
    if novas:
        print(f"🆕 {len(novas)} nova(s) vaga(s) - enviando alertas...")
        alert_novas_vagas(novas)
    else:
        print("✅ Nenhuma nova vaga encontrada")

    # 3. Resumo diário por email
    print("\n📧 Fase 3: Relatório diário...")
    total = result.get("total_vagas", 0)
    subject = f"📊 LifeOS Daily: {total} vagas | {len(novas)} novas | {len(atualizadas)} atualizadas"
    body = format_daily_report(result, novas, atualizadas)
    send_email(subject, body)

    # 4. Telegram resumo
    summary = f"""
📊 *LifeOS Daily Report*
📅 {datetime.now().strftime('%d/%m/%Y')}

📋 Total: {total} vagas
🆕 Novas: {len(novas)}
🔄 Atualizadas: {len(atualizadas)}
    """.strip()
    send_telegram(summary)

    print(f"\n{'='*60}")
    print(f"✅ Ciclo diário concluído")
    print(f"{'='*60}")

    return result, novas, atualizadas


if __name__ == "__main__":
    run_daily()
