"""伽尔撒 · 众城之君主 | V13 制作入口。"""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
RELEASE = Path("release")
MASTER = RELEASE / "伽尔撒-晓光颂-v12-晨光圣咏版候选.flac"
PICTURE = RELEASE / "伽尔撒-众城之君主-三维游览-v13-无配乐画面-候选.mp4"
CAPTIONS = RELEASE / "伽尔撒-晓光颂-v10-拉丁唱段导赏候选.srt"
SCENE = Path("scene/Garthra-v12-projection.npz")


def run(script, *args):
    subprocess.run([sys.executable, "-B", "-X", "utf8", str(script), *map(str, args)],
                   cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description="伽尔撒 · 众城之君主 | 3D / 30 fps / 180 秒")
    tasks = parser.add_subparsers(dest="task", required=True)
    tasks.add_parser("scene", help="从建模脚本和部件重建场景到 build/scene")
    tasks.add_parser("music", help="从合唱录音和乐器采样重建配乐到 build/music")
    preview = tasks.add_parser("preview", help="带音乐的原生分辨率试渲染")
    render = tasks.add_parser("render", help="完整渲染 5400 帧无声画面")
    mux = tasks.add_parser("mux", help="合成画面、配乐和可选软字幕，无需重新渲染")
    for task in [preview, render]:
        task.add_argument("--scene", type=Path, default=SCENE, help="场景 NPZ，路径相对项目根目录")
    for task in [preview, mux]:
        task.add_argument("--audio", type=Path, default=MASTER, help="音乐文件，从全片零秒对齐")
    for task in [preview, render, mux]:
        task.add_argument("--out", type=Path, help="输出 MP4，默认写入 build，已有文件不会覆盖")
    preview.add_argument("--start", type=float, default=148, help="片内起点，单位秒")
    preview.add_argument("--seconds", type=float, default=3, help="预览长度，单位秒")
    mux.add_argument("--video", type=Path, default=PICTURE, help="无声画面 MP4")
    mux.add_argument("--subs", type=Path, default=CAPTIONS, help="拉丁文和中文 SRT")
    options = parser.parse_args()
    (ROOT / "build").mkdir(exist_ok=True)
    if options.task in ("scene", "music"):
        (ROOT / "build" / options.task).mkdir(exist_ok=True)
        for stage in sorted((ROOT / "src" / options.task).glob("[0-9][0-9]_*.py")):
            print(stage.name, flush=True)
            run(stage)
    elif options.task == "mux":
        run("src/mux.py", options.video, options.audio, options.subs,
            options.out or "build/Garthra-v13-remux.mp4")
    elif options.task == "preview":
        start = round(options.start * 30)
        count = min(round(options.seconds * 30), 5400 - start)
        if start < 0 or count <= 0:
            parser.error("试渲染范围需在正片 0 至 180 秒内，且至少有一帧")
        out = options.out or f"build/Garthra-v13-preview-{start}-{start+count-1}.mp4"
        run("src/render.py", options.scene, out, start, count, options.audio)
    else:
        run("src/render.py", options.scene, options.out or "build/Garthra-v13-picture.mp4", 0, 5400)


if __name__ == "__main__":
    main()
