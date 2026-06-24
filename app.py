#!/usr/bin/env python3
"""
Clip Maker — веб-интерфейс.
Запуск:  ./run_gui.sh   (или venv/bin/python app.py)
Откроется http://127.0.0.1:7860
"""

import os
from pathlib import Path

import gradio as gr

from clip_maker import make_moments, render_clip
from overlay_generator import generate_overlay

VIDEO_EXTS = {".mp4", ".mov", ".avi", ".m4v", ".mkv"}
RANDOM_LABEL = "🎲 Случайно"
OUTPUT_PATH = str(Path(__file__).parent / "result_clip.mp4")


def _video_paths(files) -> list[str]:
    if not files:
        return []
    paths = [f if isinstance(f, str) else f.name for f in files]
    return [p for p in paths if Path(p).suffix.lower() in VIDEO_EXTS]


def on_videos_change(files):
    paths = _video_paths(files)
    choices = [RANDOM_LABEL] + [Path(p).name for p in paths]
    return gr.update(choices=choices, value=RANDOM_LABEL)


def build_clip(files, first_choice, music_file, music_start, event_date, text_position, progress=gr.Progress()):
    videos = _video_paths(files)
    if not videos:
        raise gr.Error("Загрузи хотя бы одно видео.")

    music_path = None
    if music_file:
        music_path = music_file if isinstance(music_file, str) else music_file.name
    music_start = float(music_start or 0)

    first_video_path = None
    if first_choice and first_choice != RANDOM_LABEL:
        first_video_path = next(
            (p for p in videos if Path(p).name == first_choice), None
        )

    progress(0.1, desc="Собираю моменты…")
    moments = make_moments(videos)

    if not moments:
        raise gr.Error("Не удалось получить отрезки из видео.")

    progress(0.4, desc="Генерирую оверлей…")
    overlay_path = generate_overlay(date=event_date, position=text_position or "bottom")

    progress(0.5, desc="Рендерю клип…")
    ok = render_clip(
        moments,
        overlay_path=overlay_path,
        music_path=music_path,
        output_path=OUTPUT_PATH,
        music_start=music_start,
        first_video_path=first_video_path,
    )
    if os.path.exists(overlay_path):
        os.remove(overlay_path)

    if not ok:
        raise gr.Error("Не удалось отрендерить клип. Смотри лог в терминале.")

    progress(1.0, desc="Готово!")
    return OUTPUT_PATH


with gr.Blocks(title="Clip Maker", css="footer {display: none !important;}") as demo:
    gr.Markdown("# 🎬 Clip Maker\nЗагрузи видео — получи вертикальный клип.")

    with gr.Row():
        with gr.Column():
            videos_in = gr.File(
                label="Видео (можно несколько)",
                file_count="multiple",
                file_types=["video/*"] + list(VIDEO_EXTS),
            )
            first_in = gr.Dropdown(
                label="Первое видео в клипе",
                choices=[RANDOM_LABEL],
                value=RANDOM_LABEL,
            )
            music_in = gr.Audio(
                label="Музыка (необязательно) — послушай и найди нужный момент ▶️",
                type="filepath",
                sources=["upload"],
                editable=False,
                interactive=True,
            )
            music_start_in = gr.Number(
                label="Начало музыки (сек) — с какой секунды играть. Напр. 52 = 0:52",
                value=0,
                minimum=0,
                step=1,
            )
            date_in = gr.DateTime(
                label="Дата ивента для оверлея (пусто = сегодня)",
                include_time=False,
                type="datetime",
                value=None,
            )
            position_in = gr.Radio(
                label="Положение текста на видео",
                choices=[("Снизу", "bottom"), ("Сверху", "top")],
                value="bottom",
            )
            go_btn = gr.Button("✂️  Сделать клип", variant="primary")

        with gr.Column():
            result_out = gr.Video(label="Результат", interactive=False)

    videos_in.change(on_videos_change, inputs=videos_in, outputs=first_in)
    go_btn.click(
        build_clip,
        inputs=[videos_in, first_in, music_in, music_start_in, date_in, position_in],
        outputs=result_out,
    )


if __name__ == "__main__":
    demo.queue().launch(inbrowser=True)
