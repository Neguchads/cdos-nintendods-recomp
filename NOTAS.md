# Notas de Sessão (Estabilização Widescreen 2D & UX do Minimapa — `#62`, `#64`, `#68`, `#69`, `#72`)

## Feito
- **P0 — Estabilização Widescreen `342×192` (`#64`, `#69`, `#72`) em USA e PT-BR v1.1 (`--ptbr-patch cdos_prbr_1.1.xdelta`):**
  - `gpu2d.{h,cpp}` + `title_patches.cpp`: adicionado `nds_gpu2d_set_adaptive_dos_mode`, corrigindo rasgo de `BG1` e painéis de diálogo `OAM[30..63]` (`+86`), posição dos números de dano/drops `OAM[64..127]` no espaço 342px (validado ao vivo em `slot01.nss` e `slot02.nss`) e wrap signed 9-bit `>= 384`.
  - `frontend.cpp` & `dos_imgui_menu.cpp`: proteção contra esticamento/overscan em frames `342×192` e troca automática de `Stretch`/`SmartCrop16x9`/`Balanced16x10`/`Ultrawide21x9` para `Letterbox` ao ativar `LblTrueWidescreen`.
  - `title_patches.cpp`, `GPU3D.cpp` & `native_3d_raster.cpp`: detecção de salas/arenas de chefe com câmera travada em 1 tela (`cam_min_x`/`cam_max_x`) e patches em `ov000` de culling + preenchimento/ondas de água (`0x021A7C9C`, `0x021A94A0`, `0x021AA604`, `0x021BECA8`, `0x021BEDAC`, mais limiar `>= 4 px` para quads atmosféricos/água), validado ao vivo na ponte da Lost Village.
- **P1 — Quick Wins de UX (`#62` e `#68`):**
  - `#62`: opção persistida `dos_auto_hide_top_in_menus` escondendo o inset da tela superior quando `g_state[0x08] == 0x0A` (menus de Pause/Equip).
  - `#68`: opção persistida `dos_minimap_zoom` (`1x..4x`) recortando e ampliando o mapa ao redor do ponto branco do Soma (`0x020C5991 == 3`, `B_OAM[40]` com cache anti-pisca) via GPU shader (`DosGpuShaderState::render_multipass`) e CPU fallback.
- **Testes e sincronização:** corrigido stack overflow pré-existente no `gpu2d_window_test.cpp` no Windows e adicionados stubs ausentes em `video_savestate_test_stubs.cpp` e `title_patches_test.cpp`; adicionados testes unitários para todas as mudanças e regenerado `patches/ndsrecomp-local.patch` (`1.857.978 B`).

## Falta / Próximos passos
- Testar gameplay prolongado interativo em janela GPU/DX12 com diálogo longo da Yoko, lutas contra chefes em salas travadas, portas/blocos de gelo em `ov000` e transição visual ao vivo do zoom `2x..4x` do minimapa.
- Avaliar épicos futuros de roadmap: `#36` (HD Texture Packs), `#37` (Cheat Manager), `#38` (Advanced Music Manager), `#40` (EUR Multi-language), `#52` (Android) e `#63` (Linux).

## Feature Assurance (auditoria documental)
- Catálogo de requisitos, métricas, dashboard SVG e auditoria gerada: [FEATURE_STATUS](docs/FEATURE_STATUS.md).
- Política de evidências e manutenção: [FEATURE_ASSURANCE](docs/FEATURE_ASSURANCE.md). Nenhum novo teste de gameplay foi realizado nesta auditoria.
