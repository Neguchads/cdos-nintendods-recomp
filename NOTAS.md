# Notas de Sessão (Consolidação Pós-`v1.4.0`)

## Feito
- **Sincronização GitHub e PRs abertas (`development`):**
  - PR `#89` (`audit/v1.4.0-distribution` -> `development`, `#73`): auditada, revisada e mergeada (`855334b`). SHA-256 do ZIP `v1.4.0` confirmado (`7e236f6c...`).
  - PR `#87` (`fix/81-controller-map-switch` -> `development`, `#81`): `ndsrecomp` sincronizado com `#88` + `#81`, compilado e verificado no Windows (`nds_runner.exe` + `8/8` CTest), conflitos markdown resolvidos, CI verde e mergeado (`03f49c4`).
- **Correção `#80` (Prólogo Widescreen):**
  - Causa raiz confirmada ao vivo (`NDS_DOS_WIDE_DIAG=1`): texto do prólogo usa `BG2` (`0x4E08`, prioridade `0 < prio3d=1`) dentro de `WIN0` e não pode ser decodificado em 342px.
  - Adicionado filtro `nds_gpu2d_adaptive_wide_bg_eligible` em `gpu2d_window.h`/`gpu2d.cpp`, teste unitário em `gpu2d_window_test.cpp` e prova visual pós-correção em `342x192` (`scratch/after_fix_crawl_342.png` e `after_fix_street_342.png`).
- **Conclusão `#65` (UI em Cards nas 8 abas do `F1`):**
  - Migradas todas as 20 seções restantes (`Gráficos HD`, `Áudio`, `Controles`, `Mods & Campanhas`, `Desempenho & Dev`) para `dos_ui_begin_card`/`dos_ui_end_card` (`29` cards balanceados, `0` `begin_section` restantes) com quebra responsiva (`same_line_if_fits` / `responsive_w`) para `480x320` e `640x480`.
- **Dashboard, Documentação & Release `v1.4.1`:**
  - `quality/features.json` atualizado para `baseline_release: "v1.4.1"`, metadados PE/Manifest/`CHANGELOG` para `1.4.1`, SVGs regenerados (`assets/dashboard/`), e textos sincronizados em `README.en.md`, `README.pt-BR.md` (`8 tabs/abas`), `docs/UI_DESIGN_SYSTEM.md`, `ROADMAP.md`, `HANDOFF.md` e `NOTAS.md`.
  - Patch atualizado em `patches/ndsrecomp-local.patch` (`1.969.338` B < `2.097.152` B).

## Falta / Pendente
- **A. QA manual no Windows / Hardware / Campanha:**
  - `#72` (`DISPLAY-004` Beta): investigar spawn inicial de Skeletons e Peeping Eyes na Lost Village + playtest completo até os créditos (USA + PT-BR, DX12/Vulkan, diálogos `.sav`/`.dsv`).
  - `#73`: testar instalação limpa, saves e atualização/rollback no app externo **RecompLauncher**.
  - `#81`: testar controle físico (Xbox/PS/Nintendo) em jogo real e hotplug.
  - `#80` / `#65` / `#67`: confirmação visual em janela DX12/Vulkan do prólogo, inspeção interativa das 8 abas `F1` em `480x320` e `640x480`, e pilha real de mods de terceiros.
- **B. Médio prazo:** `#38` (Música), `#36` (Texturas HD), `#40` (Idiomas EU), `#70` (CI/Qualidade), `#43` (aguardando `@OerstedLAL`) e folga do patch (`~128 KB` restantes).
- **C. Longo prazo:** `#63` (Linux/Steam Deck) e `#52` (Android ARM64).
- **D. Limpeza local opcional (requer confirmação do usuário):** `logs/`, `performance-20261201-*.jsonl`, 2 JSONs em `..\Roms\`, 14+ branches antigas já mergeadas e worktree `D:/IA/Projects/cdos-playtest-docs` (preservar os `.wma` em `mods/music/`).

## Decisões
- Não alterar opcodes ARM9/`ov000` sem prova exata para spawn inicial (`#72`) nesta entrega; manter `DISPLAY-004` em `beta` com evidência honesta.
- Não tocar no PR `#90` (`docs/cdos-autonomous-maintainer-v1`) nem publicar nova tag/release pública nesta consolidação.
