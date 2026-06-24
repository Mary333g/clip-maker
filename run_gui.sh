#!/bin/bash
# Запуск веб-интерфейса Clip Maker
cd "$(dirname "$0")"
exec venv/bin/python app.py
