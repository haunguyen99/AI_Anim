---
name: frolvy-additive-layer-jerky-delete-crash
description: "RPG2 hero hammer idle (2026-11-30): additive anim layer made rotate controls lag/jerk, and delete_layer on it crashed Frolvy (segfault); never create layers, never delete nodes you did not create"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 20c05aa4-d3ac-48e4-b798-eeda2affb298
  modified: 2026-11-30T10:20:31.196Z
---

On Hero_Hammer_Idle_pose.fv I put the pose on an additive layer `HammerIdle`. The user then found rotating controls "giật cục". Proof: `api.rotate(node, x, y, z)` (absolute Euler) did NOT land on the target in one call on that layer (Wrist_R went 110 -> 13 -> 1 -> -7... over many calls, never reached 0,2,0); on Chest/Shoulder it took 2 calls. Same cause as [[frolvy-additive-layer-euler-coupling]]: layer composes rotations, not per-channel sums. Also `merge_layer_down` refuses additive layers (returns False).

**Why:** user rule 2026-11-10 ([[feedback-edit-on-layer]]): no new anim layers in RPG2 Hero files; edit Base, keys on new frames. A subsession brief saying "layer additive" does not override it.

**How to apply:**
- RPG2 hero: key straight on Base, no layer, even for a first pose.
- Do NOT call `delete_layer` on a populated layer while the user's session is live: Frolvy 0.9.x segfaulted (kernel log 17:19:53) and the user's unsaved edits were lost. To get rid of a layer, rebuild the pose in a fresh scene from the original file instead; dump values/keys to /tmp first.
- Before deleting any node, check the user did not create it: `Hero_Rig_V2:camera1` (with namespace) was the user's shot camera, I deleted it by mistake. Only delete names I created and remember by name.
- Test scripts that change attributes must be one `execute_code` call so MCP `undo` reverts them; sequential `set_attr` on rx/ry/rz can land on another equivalent Euler triple, so restore by `undo`, not by writing values back.
