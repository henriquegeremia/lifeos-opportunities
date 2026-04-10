"""
LifeOS - Scraper Principal
Monitor de oportunidades UNESCO Roster
"""

import json
import os
import re
import time
import hashlib
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout

DIR_BASE = Path(__file__).parent.parent
DIR_DATA = DIR_BASE / "data"
DIR_VAGAS = DIR_DATA / "vagas"
DIR_HISTORY = DIR_DATA / "historico"
CONFIG_FILE = DIR_BASE / "config" / "settings.json"


def load_config():
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def limpar_nome(texto):
    import unicodedata
    texto = unicodedata.normalize('NFKD', texto)
    texto = ''.join(c for c in texto if not unicodedata.combining(c))
    texto = re.sub(r'[<>:"/\\|?*]', '', texto)
    texto = re.sub(r'[^\w\s\-]', '', texto)
    texto = re.sub(r'\s+', '_', texto).strip()
    return texto[:60].strip('_')


def extrair_info_modal(conteudo):
    info = {}
    def extrair(padrao, texto, grupo=1):
        m = re.search(padrao, texto, re.IGNORECASE | re.DOTALL)
        return m.group(grupo).strip() if m else None

    info['projeto'] = extrair(r'(914BRZ\d+|570BRZ\d+)', conteudo)
    info['edital'] = extrair(r'(Edital\s*(?:N[ºo]?)?\s*\d+/\d+)', conteudo)
    info['prazo'] = extrair(r'Estimated End Date\s*\n?\s*\n?(\d{2}/\d{2}/\d{4})', conteudo)
    info['titulo'] = extrair(r'Title\s*\n?\s*\n?(.+?)\n?\s*Position', conteudo)
    info['posicao'] = extrair(r'Position\s*\n?\s*\n?(.+?)\n?\s*Estimated', conteudo)

    arquivos = re.findall(r'([\w\-\s]+\.(?:pdf|docx?|xlsx?))', conteudo)
    docs = []
    for a in arquivos:
        nome = a.strip()
        if any(kw in nome.lower() for kw in ['files', 'name', 'description', 'options']):
            continue
        if len(nome) > 5:
            docs.append(nome)
    info['documentos'] = docs
    return info


def calcular_hash(dados):
    return hashlib.md5(json.dumps(dados, sort_keys=True).encode()).hexdigest()[:8]


def scrape_unesco(headless=True):
    config = load_config()
    src = config["scraping"]["sources"][0]
    url = src["url"]
    
    DIR_VAGAS.mkdir(parents=True, exist_ok=True)
    DIR_HISTORY.mkdir(parents=True, exist_ok=True)

    vagas = []
    novas_vagas = []
    vagas_atualizadas = []

    # Carrega histórico anterior
    index_file = DIR_DATA / "oportunidades.json"
    vagas_anteriores = {}
    if index_file.exists():
        with open(index_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            for v in data.get("vagas", []):
                vagas_anteriores[v.get("id_processo", v.get("index", ""))] = v

    print(f"🌐 LifeOS Scraper - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"📊 Vagas no histórico: {len(vagas_anteriores)}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            accept_downloads=True,
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = context.new_page()

        print(f"🌐 Acessando: {url}")
        page.goto(url, wait_until="networkidle", timeout=60000)
        try:
            page.wait_for_selector("tbody", timeout=30000)
        except PlaywrightTimeout:
            page.wait_for_timeout(10000)

        rows = page.query_selector_all("tbody tr")
        print(f"📋 {len(rows)} linhas encontradas")

        for idx, row in enumerate(rows):
            try:
                row_text = row.inner_text()
            except:
                continue

            if "Id" in row_text and "AFP" in row_text:
                continue

            vaga = {
                "index": idx,
                "texto_resumo": row_text[:500],
                "raw_html": row.inner_html()[:3000]
            }

            try:
                btn = row.query_selector("button.btn-info, button[title='View']")
                if not btn:
                    for b in row.query_selector_all("button"):
                        if b.is_visible():
                            btn = b
                            break

                if btn:
                    btn.click()
                    page.wait_for_timeout(2000)

                    modal = page.query_selector(".modal.show") or page.query_selector(".modal-dialog")
                    if modal:
                        modal_text = modal.inner_text()
                        vaga["conteudo_modal"] = modal_text
                        info = extrair_info_modal(modal_text)
                        vaga.update(info)

                        # IDs
                        vaga["id_processo"] = row_text.split()[0] if row_text.split() else str(idx)
                        vaga["id"] = f"{vaga.get('projeto', 'unknown')}_{vaga.get('edital', 'unknown')}"
                        vaga["hash"] = calcular_hash({"titulo": vaga.get("titulo"), "prazo": vaga.get("prazo")})
                        vaga["data_extracao"] = datetime.now().isoformat()

                        # Matching
                        texto_completo = f"{vaga.get('titulo', '')} {vaga.get('posicao', '')} {vaga.get('conteudo_modal', '')}".lower()
                        score = sum(1 for kw in config["matching"]["profile_keywords"] if kw.lower() in texto_completo)
                        total_kws = len(config["matching"]["profile_keywords"])
                        vaga["match_score"] = round(score / total_kws, 2) if total_kws > 0 else 0

                        # Verifica se é nova ou atualizada
                        old = vagas_anteriores.get(vaga["id_processo"])
                        if not old:
                            novas_vagas.append(vaga)
                            vaga["status"] = "nova"
                        elif old.get("hash") != vaga["hash"]:
                            vagas_atualizadas.append(vaga)
                            vaga["status"] = "atualizada"
                        else:
                            vaga["status"] = "existente"

                        # Salva pasta individual
                        nome_pasta = f"{vaga['id_processo']}_{limpar_nome(vaga.get('projeto', ''))}_{limpar_nome(vaga.get('edital', ''))}"
                        dir_vaga = DIR_VAGAS / nome_pasta
                        dir_vaga.mkdir(parents=True, exist_ok=True)

                        with open(dir_vaga / "detalhes.json", "w", encoding="utf-8") as f:
                            json.dump(vaga, f, ensure_ascii=False, indent=2)
                        with open(dir_vaga / "conteudo_modal.txt", "w", encoding="utf-8") as f:
                            f.write(modal_text)

                        print(f"  ✅ [{vaga['id_processo']}] {vaga.get('titulo', '')[:60]}... (match: {vaga['match_score']:.0%})")

                    page.keyboard.press("Escape")
                    page.wait_for_timeout(500)
            except Exception as e:
                print(f"  ❌ Erro linha {idx}: {e}")
                try:
                    page.keyboard.press("Escape")
                except:
                    pass

            time.sleep(config["scraping"].get("delay_between_requests_ms", 1500) / 1000)

        browser.close()

    # Salva índice consolidado
    todas_vagas = {**vagas_anteriores}
    for v in vagas:
        todas_vagas[v["id_processo"]] = v

    output = {
        "ultima_atualizacao": datetime.now().isoformat(),
        "total_vagas": len(todas_vagas),
        "novas": len(novas_vagas),
        "atualizadas": len(vagas_atualizadas),
        "vagas": list(todas_vagas.values())
    }

    with open(index_file, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    # Salva no histórico
    hist_file = DIR_HISTORY / f"run_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(hist_file, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"\n{'='*50}")
    print(f"✅ Scraping concluído")
    print(f"📊 Total: {len(todas_vagas)} vagas")
    print(f"🆕 Novas: {len(novas_vagas)}")
    print(f"🔄 Atualizadas: {len(vagas_atualizadas)}")
    print(f"💾 {index_file}")

    return output, novas_vagas, vagas_atualizadas


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--headed", action="store_true")
    args = parser.parse_args()
    scrape_unesco(headless=args.headless or not args.headed)
