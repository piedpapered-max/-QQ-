# -*- coding: utf-8 -*-
"""
转换表情为 QQ 支持的格式(自动压缩到 QQ 可用尺寸):
  动画 webp  → GIF(缩放到 160px、抽帧、128 色,控制体积)
  静态 webp  → PNG(缩放到 160px)
输出到「QQ表情包」文件夹
"""
import sys
from pathlib import Path

from PIL import Image, ImageSequence

SRC_DIR = Path(__file__).parent / "抖音收藏表情包"
DST_DIR = Path(__file__).parent / "QQ表情包"

MAX_EDGE = 160        # 表情长边目标尺寸(px),QQ 表情常用尺寸
MAX_FRAMES = 40       # 动图最多保留帧数(QQ 表情不追求高帧率)
GIF_COLORS = 128      # GIF 调色板颜色数
TARGET_KB = 400       # 期望体积上限(QQ 限制约 500KB,留余量)

Image.MAX_IMAGE_PIXELS = None  # 防止大图警告


def _resize_keep_alpha(img: Image.Image) -> Image.Image:
    """缩放图像,长边不超过 MAX_EDGE,保留透明通道"""
    w, h = img.size
    longest = max(w, h)
    if longest <= MAX_EDGE:
        return img
    scale = MAX_EDGE / longest
    new_size = (max(1, int(w * scale)), max(1, int(h * scale)))
    return img.resize(new_size, Image.Resampling.LANCZOS)


def _quantize_gif_frame(fr: Image.Image) -> Image.Image:
    """RGBA 帧 → 索引色(P 模式),Pillow 自动处理透明像素"""
    return fr.quantize(colors=GIF_COLORS, method=Image.Quantize.FASTOCTREE,
                       dither=Image.Dither.FLOYDSTEINBERG)


def webp_to_gif(src: Path, dst: Path) -> tuple[int, int]:
    """动画 WebP → GIF:缩放 + 抽帧 + 降色"""
    img = Image.open(src)
    frames: list[Image.Image] = []
    durations: list[int] = []
    for frame in ImageSequence.Iterator(img):
        f = frame.convert("RGBA")
        f = _resize_keep_alpha(f)
        durations.append(max(20, frame.info.get("duration", 80) or 80))
        frames.append(f)

    # 抽帧:超过 MAX_FRAMES 时均匀取样
    if len(frames) > MAX_FRAMES:
        step = len(frames) / MAX_FRAMES
        idx = [int(i * step) for i in range(MAX_FRAMES)]
        idx = sorted(set(idx))
        frames = [frames[i] for i in idx]
        durations = [durations[i] for i in idx]

    quantized = [_quantize_gif_frame(fr) for fr in frames]
    quantized[0].save(
        dst, save_all=True, append_images=quantized[1:],
        duration=durations, loop=0, disposal=2,
    )
    img.close()
    return len(frames), dst.stat().st_size


def webp_to_png(src: Path, dst: Path) -> int:
    """静态 WebP → PNG(缩放 + 保留透明)"""
    img = Image.open(src).convert("RGBA")
    img = _resize_keep_alpha(img)
    img.save(dst, "PNG", optimize=True)
    img.close()
    return dst.stat().st_size


def main():
    if not SRC_DIR.is_dir():
        print(f"❌ 找不到目录: {SRC_DIR}")
        print("   请先运行 douyin_emoji_downloader.py 下载表情。")
        return

    files = sorted(SRC_DIR.iterdir())
    if not files:
        print("❌ 表情目录是空的")
        return

    DST_DIR.mkdir(parents=True, exist_ok=True)

    ok = fail = anim_cnt = static_cnt = 0
    too_big: list[str] = []

    for f in files:
        if not f.is_file() or f.suffix.lower() != ".webp":
            continue
        try:
            if "_动图" in f.stem:
                dst = DST_DIR / f"{f.stem.replace('_动图', '')}_动图.gif"
                frames, size = webp_to_gif(f, dst)
                print(f"🎞️ {f.name} → {dst.name} ({size/1024:.0f} KB, {frames} 帧)")
                anim_cnt += 1
            else:
                dst = DST_DIR / f"{f.stem.replace('_静态图', '')}_静态图.png"
                size = webp_to_png(f, dst)
                print(f"🖼️ {f.name} → {dst.name} ({size/1024:.0f} KB)")
                static_cnt += 1
            ok += 1
            if size > TARGET_KB * 1024:
                too_big.append(f"{dst.name} ({size/1024:.0f} KB)")
        except Exception as e:
            print(f"❌ {f.name}: {type(e).__name__}: {e}")
            fail += 1

    total_kb = (sum(x.stat().st_size for x in DST_DIR.iterdir()
                    if x.is_file()) / 1024) if DST_DIR.exists() else 0

    print(f"\n{'=' * 50}")
    print(f"转换完成: 成功 {ok} 个, 失败 {fail} 个")
    print(f"  动图(GIF): {anim_cnt} 个,  静态图(PNG): {static_cnt} 个")
    print(f"  输出目录: {DST_DIR}  (共 {total_kb/1024:.1f} MB)")

    if too_big:
        print(f"\n⚠️  以下文件仍超过 {TARGET_KB} KB,QQ 添加可能受限:")
        for name in too_big:
            print(f"    - {name}")
    else:
        print(f"\n✅ 所有文件都在 {TARGET_KB} KB 以内,可直接添加")


if __name__ == "__main__":
    main()