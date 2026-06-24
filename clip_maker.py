#!/usr/bin/env python3
"""
Clip Maker
  python3 clip_maker.py videos/ [--music music.mp3]
"""

import subprocess
import os
import random
import tempfile
import shutil
import json
from pathlib import Path

CLIP_DURATION = 1.1
TARGET_DURATION = 22
OUT_W, OUT_H = 1080, 1920


def get_duration(path: str) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", path],
        capture_output=True, text=True,
    )
    try:
        return float(json.loads(r.stdout)["format"]["duration"])
    except Exception:
        return 0.0


def make_moments(videos: list[str]) -> list[dict]:
    moments = []
    for path in videos:
        duration = get_duration(path)
        if duration < CLIP_DURATION:
            continue
        max_start = duration - CLIP_DURATION
        n_clips = max(1, int(max_start / 2))
        starts = random.sample(
            [i * (max_start / n_clips) for i in range(n_clips)],
            k=min(n_clips, 8),
        )
        for start in starts:
            moments.append({"path": path, "start": round(start, 2)})
    random.shuffle(moments)
    return moments


def render_clip(
    moments: list,
    overlay_path: str = None,
    music_path: str = None,
    output_path: str = "result_clip.mp4",
    music_start: float = 0,
    first_video_path: str = None,
) -> bool:
    if first_video_path:
        first = [m for m in moments if m["path"] == first_video_path]
        rest = [m for m in moments if m["path"] != first_video_path]
        random.shuffle(rest)
        moments = (first[:1] + rest) if first else moments

    music_ss = ["-ss", str(music_start)] if music_start and music_start > 0 else []
    tmp_dir = tempfile.mkdtemp(prefix="cm_render_")
    tmp_clips = []

    for i, m in enumerate(moments):
        tmp = os.path.join(tmp_dir, f"clip_{i:03d}.mp4")
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(m["start"]),
            "-i", m["path"],
            "-t", str(CLIP_DURATION),
            "-vf", (
                f"scale={OUT_W}:{OUT_H}:force_original_aspect_ratio=increase,"
                f"crop={OUT_W}:{OUT_H},setsar=1"
            ),
            "-r", "30",
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "23",
            "-an", tmp,
        ]
        r = subprocess.run(cmd, capture_output=True)
        if r.returncode == 0:
            tmp_clips.append(tmp)

    if not tmp_clips:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        return False

    list_file = os.path.join(tmp_dir, "concat.txt")
    with open(list_file, "w") as f:
        for c in tmp_clips:
            f.write(f"file '{c}'\n")

    concat_tmp = os.path.join(tmp_dir, "concat.mp4")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0",
         "-i", list_file, "-t", str(TARGET_DURATION), "-c", "copy", concat_tmp],
        capture_output=True,
    )

    final_cmd = ["ffmpeg", "-y", "-i", concat_tmp]

    if overlay_path and os.path.exists(overlay_path):
        final_cmd += ["-i", overlay_path]
        if music_path and os.path.exists(music_path):
            final_cmd += music_ss + ["-i", music_path]
            final_cmd += [
                "-filter_complex", "[0:v][1:v]overlay=0:0[v]",
                "-map", "[v]", "-map", "2:a",
                "-c:a", "aac", "-b:a", "192k",
            ]
        else:
            final_cmd += [
                "-filter_complex", "[0:v][1:v]overlay=0:0[v]",
                "-map", "[v]", "-an",
            ]
    elif music_path and os.path.exists(music_path):
        final_cmd += music_ss + [
            "-i", music_path,
            "-map", "0:v", "-map", "1:a",
            "-c:a", "aac", "-b:a", "192k",
        ]
    else:
        final_cmd += ["-map", "0:v", "-an"]

    final_cmd += ["-t", str(TARGET_DURATION), "-c:v", "libx264", "-preset", "fast", "-crf", "18", output_path]

    r = subprocess.run(final_cmd, capture_output=True, text=True)
    shutil.rmtree(tmp_dir, ignore_errors=True)

    if r.returncode != 0:
        print(f"Ошибка рендера:\n{r.stderr[-600:]}")
        return False
    return True


def make_clip(video_folder: str, music_path: str = None):
    from overlay_generator import generate_overlay

    print("\n🎬 Clip Maker\n")
    exts = {".mp4", ".mov", ".avi", ".m4v", ".mkv"}
    videos = [str(p) for p in Path(video_folder).iterdir() if p.suffix.lower() in exts]

    if not videos:
        print(f"Видосы не найдены в: {video_folder}")
        return

    print(f"Видосов: {len(videos)}")
    moments = make_moments(videos)
    overlay_path = generate_overlay()
    ok = render_clip(moments, overlay_path=overlay_path, music_path=music_path)
    if ok:
        print("Готово! → result_clip.mp4")
    if os.path.exists(overlay_path):
        os.remove(overlay_path)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", help="Папка с видосами")
    parser.add_argument("--music", "-m", default=None)
    args = parser.parse_args()
    make_clip(args.folder, args.music)
