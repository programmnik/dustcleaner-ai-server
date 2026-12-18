#!/usr/bin/env bash
cd "$(dirname "$0")"
IP=$(ip -4 addr show | grep -oP '(?<=inet\s)\d+(\.\d+){3}' | grep -v '^127\.' | head -n 1)
echo "Сервер запущен: http://${IP:-127.0.0.1}:8199"
nix-shell shell.nix --run "python src/app.py"
