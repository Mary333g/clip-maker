#!/bin/bash
# Установка всего нужного для Clip Maker на Mac

echo "🚀 Устанавливаю Clip Maker..."
echo ""

# Проверяем Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не найден. Установи с https://python.org"
    exit 1
fi

echo "✅ Python: $(python3 --version)"

# Создаём виртуальное окружение
echo ""
echo "📦 Создаю виртуальное окружение..."
python3 -m venv venv
source venv/bin/activate

# Устанавливаем библиотеки
echo ""
echo "📥 Устанавливаю библиотеки (это займёт 1-2 мин)..."
pip install --upgrade pip -q
pip install -r requirements.txt -q

echo ""
echo "✅ Готово! Все библиотеки установлены."
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Как пользоваться:"
echo ""
echo "── Веб-интерфейс ─────────────────────"
echo "   ./run_gui.sh"
echo "   Откроется http://127.0.0.1:7860"
echo ""
echo "── CLI ───────────────────────────────"
echo "   source venv/bin/activate"
echo "   python3 clip_maker.py videos/ [--music music.mp3]"
echo ""
echo "Результат: result_clip.mp4 в этой же папке"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
