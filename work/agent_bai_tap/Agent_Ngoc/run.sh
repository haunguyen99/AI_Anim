#!/usr/bin/env bash
# Chạy service canh Horus Chat (Ctrl+C để dừng)
cd "$(dirname "$0")" && exec python3 service.py "$@"
