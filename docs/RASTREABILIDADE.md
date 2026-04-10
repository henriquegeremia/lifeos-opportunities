# LifeOS - Relatório de Rastreabilidade

**Gerado em:** 09/04/2026
**Projeto:** LifeOS Opportunity Monitor
**Versão:** 1.0.0

---

## 📜 Log de Decisões e Eventos

### Fase 1: Descoberta (02/04/2026)

| # | Data/Hora | Evento | Decisão | Resultado |
|---|-----------|--------|---------|-----------|
| 1 | 02/04 22:27 | Usuário recebe mensagem sobre edital de Storytelling com Dados | Criar tarefa urgente no Linear | Issue LIF-174 criada |
| 2 | 02/04 22:30 | Tarefa principal criada | Delegar subtarefas para Qwen Code | 5 subtarefas criadas (LIF-175 a LIF-179) |
| 3 | 02/04 22:33 | Tentativa de acessar LinkedIn | Link redireciona para UNESCO Roster | Fonte identificada: roster.brasilia.unesco.org |
| 4 | 02/04 22:35 | Busca web confirma edital | Edital 04/2026 encontrado via FNDE | Projeto: 914BRZ1115, 10 vagas, prazo 08/04 |
| 5 | 02/04 22:37 | Requisitos identificados | Graduação + Pós em Gestão Pública + 5 anos exp. | Documentado no Linear |
| 6 | 02/04 22:42 | Valores não encontrados | Estimativa baseada em editais similares | R$ 3.000 - R$ 15.000+ por produto |
| 7 | 02/04 22:43 | Documentação e guia criados | Checklist + passo a passo | Comentados no Linear |
| 8 | 02/04 22:43 | Documento consolidado criado | Guia completo no Linear | URL: /document/edital-042026-storytelling |

**Decisão chave:** Usar web scraping para acessar plataforma SPA (Vue.js) que bloqueia fetch simples.

---

### Fase 2: Exploração Técnica (08/04/2026)

| # | Data/Hora | Evento | Decisão | Resultado |
|---|-----------|--------|---------|-----------|
| 9 | 08/04 11:23 | Tentativa de acessar UNESCO Roster | SPA requer JavaScript | Acesso automático bloqueado |
| 10 | 08/04 14:28 | Pesquisa sobre agentic browsing | Playwright recomendado | Stack definida: Playwright + Python |
| 11 | 08/04 14:28 | Scraping executado com sucesso | 15 vagas encontradas | Dados brutos + estrutura de pastas |
| 12 | 08/04 14:29 | Repositório GitHub criado | henriquegeremia/unesco-roster-scraper | Push concluído via HTTPS |
| 13 | 08/04 20:23 | Downloader de documentos criado | Botões fa-download detectados | 64 documentos baixados |
| 14 | 08/04 20:26 | PDFs extraídos (pdfplumber) | TR da vaga Storytelling analisado | 19 páginas, 38KB texto |

**Decisão chave:** Documentos são baixados via botões `<button>` com ícone `fa-download`, não via links `<a>`. Requer abordagem específica no Playwright.

---

### Fase 3: Análise de Perfil (09/04/2026)

| # | Data/Hora | Evento | Decisão | Resultado |
|---|-----------|--------|---------|-----------|
| 15 | 09/04 00:32 | Currículo localizado | `reference/curriculo.md` analisado | Perfil mapeado vs requisitos |
| 16 | 09/04 00:32 | Vaga Storytelling: 84,5-86,5/100 | Compatibilidade ALTA | Recomendado: INSCREVER |
| 17 | 09/04 00:45 | Vagas 2 e 3 analisadas | Cidades Criativas + Comunicação/DH | MÉDIA-ALTA para 914BRZ5020 |
| 18 | 09/04 17:37 | Análise profunda 914BRZ5020 | 79,5-81/100 | Recomendado: INSCREVER |

**Decisão chave:** 914BRZ5020 (Comunicação e Direitos Humanos) é compatível porque 70% das atividades são gestão de projetos (core do perfil), mesmo o tema não sendo central.

---

### Fase 4: Sistematização (09/04/2026 - Presente)

| # | Data/Hora | Evento | Decisão | Resultado |
|---|-----------|--------|---------|-----------|
| 19 | 09/04 now | Repositório unificado criado | lifeos-opportunities | Estrutura completa |
| 20 | 09/04 now | Relatório de rastreabilidade | Este documento | Auditoria completa |
| 21 | 09/04 now | Monitoramento diário | Script agendável | Ciclo de scraping + alertas |
| 22 | 09/04 now | Sistema de notificações | Email + Telegram | Hub central LifeOS |

---

## 🔗 Chain of Custody - Dados

### Origem dos Dados

```
LinkedIn (mensagem) 
    ↓
UNESCO Roster (roster.brasilia.unesco.org)
    ↓
FNDE (gov.br/fnde) - confirmação
    ↓
Playwright Scraper (automated)
    ↓
JSON + PDFs extraídos
    ↓
Análise de compatibilidade
    ↓
Linear (LIF-174) + GitHub
```

### Integridade dos Dados

| Arquivo | Fonte | Data Extração | Status |
|---------|-------|---------------|--------|
| `vagas_unesco.json` | UNESCO Roster via Playwright | 08/04/2026 20:26 | ✅ Verificado |
| `TR_Edital_05_2026.pdf` | Download via Playwright | 08/04/2026 20:26 | ✅ 223KB |
| `TR_Edital_05_2026_extraido.txt` | pdfplumber | 09/04/2026 | ✅ 38KB, 19 págs |
| `analise_compatibilidade.md` | Análise automatizada | 09/04/2026 | ✅ |
| `analise_profunda_914BRZ5020.md` | Análise manual | 09/04/2026 | ✅ |

---

## 📊 Estado Atual do Produto

### Oportunidades Monitoradas

| ID | Projeto | Edital | Título | Prazo | Compatibilidade | Status |
|----|---------|--------|--------|-------|-----------------|--------|
| 1 | 914BRZ5017 | 05/2026 | Storytelling com Dados | 08/04 ⚠️ | 84,5-86,5/100 | Prazo encerrado |
| 2 | 914BRZ5020 | 01/2026 | Comunicação e Direitos Humanos | 14/04 ✅ | 79,5-81/100 | **INSCREVER** |
| 3 | 914BRZ4025 | 09/2026 | Cidades Criativas Niterói | 12/04 ⚠️ | 42-67/100 | Opcional |

### Sistema

| Componente | Status | Última Execução |
|------------|--------|-----------------|
| Scraper UNESCO | ✅ Funcional | 08/04/2026 20:26 |
| Downloader de Docs | ✅ Funcional | 08/04/2026 20:26 |
| Análise de Perfil | ✅ Funcional | 09/04/2026 |
| Monitoramento Diário | 🔄 A configurar | - |
| Alertas Email | 🔄 A configurar | - |
| Alertas Telegram | 🔄 A configurar | - |

---

## 🎯 Próximos Passos

1. [ ] Configurar credenciais de email e Telegram
2. [ ] Agendar execução diária do scraper
3. [ ] Inscrever-se na vaga 914BRZ5020 (prazo 14/04)
4. [ ] Expandir monitoramento para outras fontes (Gov.br, LinkedIn)
