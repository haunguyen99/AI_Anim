---
name: project-pyromancer-newmesh
description: Pyromancer mesh update 2026-11-26 - new game/shop FBX (goc/) bound into Rig/HERO_PYROMANCER_rig_v2.fv (game) and Rig/HERO_PYROMANCER_rig_v2_shop.fv (shop); FBX comes in metres (x100 + freeze)
metadata:
  node_type: memory
  type: project
  originSessionId: d1129448-b9b7-4709-9521-46d10579e443
  modified: 2026-11-26T07:04:59.727Z
---

User gave new Hero_Pyromancer_game.fbx / _shop.fbx (copied to HERO_PYROMANCER/goc/). Done in a 2nd Frolvy (port 9879, Linux launch with DCC_MCP_PORT, no ibus): import_file -> mesh arrives in METRES (scale 100 + freeze_transform), weights copied from old mesh by position (skin_shop.py, dup name can be `body.001`), body identical -> index copy. Game mesh new = same points, only retriangulated (1779 vs 1642 faces) so 1559/1560 verts copied exactly; shop 358/1821 verts blended (max 2.2 cm).
Result: Rig/HERO_PYROMANCER_rig_v2.fv (game, backup *_before_newmesh.fv) + Rig/HERO_PYROMANCER_rig_v2_shop.fv. Open scene HERO_PYROMANCER_game.fv on 9877 (Ranger skeleton, unskinned) was NOT touched.
**Why:** user said "update mesh ở file rig thôi; bản game vào file game, bản shop tạo file riêng". **How to apply:** anims / FBX Base still use old rig files until re-exported; open_scene refuses while the scene is dirty (save to /tmp first). Related [[project-runner6-pyromancer]].

**Export 2026-11-26:** Base FBX game + shop written to HERO_PYROMANCER/export/Hero_Pyromancer_game.fbx + _shop.fbx (same names as the unrigged goc/ meshes). Steps in 9879: dump `api.rest_matrix` of DEF_* to /tmp/pyro_rest.json, `export_scene(fmt fbx_ascii, frame 0..0)` to /tmp, then `~/.venvs/ai_anim/bin/python -I work/runner6/pyro_export.py base raw rest out MESH...`. The Linux tools/fbx_add_root.py has no text-mode add_root, so pyro_export.py now carries `_add_root_base` fallback. Check: reload both -> 58 DEF joints, worst 0.19 cm (knee, bind vs rest, same as 11-16). Old anim FBX in export/ (IdleGame, IdleShop, Showcase, Attack, Cast, Demo_*) are untouched.
