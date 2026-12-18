# Dados — caso de referência

`caso.json` é a base versionada do caso CVE-2026-152976 (mcp-atlassian
0.22.0–0.24.0, divulgação em 15/12/2026), curada só da análise de
mercado de 16/12/2026. `caso.meta.json` registra fonte, invariante e
validade. A mesma base viaja no pacote instalado
(`src/jira_sem_injecao_mcp/data/caso.json`) e na demo
(`docs/data/caso.json`); a sincronia é conferida no CI por
`scripts/sync_demo_data.py --check` e o frescor por
`scripts/check_frescor.py`. Vencida a validade, re-curar na fonte e
versionar — nunca esticar a data sem fato novo.
