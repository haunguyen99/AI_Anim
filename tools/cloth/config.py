"""Cấu hình đường dẫn cục bộ cho tools/cloth/ (tránh ghi cứng đường dẫn máy cá nhân).

Đọc ưu tiên theo thứ tự:
1. Biến môi trường: AI_ANIM_REPO, CLOTH_HERO_RIG, CLOTH_REF_DIR
2. File cục bộ (không commit vào git): tools/cloth/config.local.json
3. Mặc định tự suy repo root từ vị trí file hiện tại.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
LOCAL_CFG = os.path.join(HERE, "config.local.json")


def load():
    data = {}
    if os.path.isfile(LOCAL_CFG):
        try:
            with open(LOCAL_CFG, encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = {}
    return {
        "repo": os.environ.get("AI_ANIM_REPO") or data.get("repo") or REPO,
        "hero_rig": os.environ.get("CLOTH_HERO_RIG") or data.get("hero_rig") or "",
        "ref_dir": os.environ.get("CLOTH_REF_DIR") or data.get("ref_dir") or "",
    }
