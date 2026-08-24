# -*- coding: utf-8 -*-
"""
整理已下载的表情文件:检测动画并重命名
动图 → emoji_XXXX_动图.webp
静态图 → emoji_XXXX_静态图.webp
"""
import sys
from pathlib import Path

DIR = Path(__file__).parent / "抖音收藏表情包"


def is_animated(data: bytes, ext: str) -> bool:
    """根据文件内容判断是否为动图(动画),与主脚本逻辑一致"""
    # 动画 WebP:容器含 ANIM(时间控制)或 ANMF(动画帧)chunk
    if ext == "webp":
        return (
            data[:4] == b"RIFF"
            and data[8:12] == b"WEBP"
            and (b"ANIM" in data or b"ANMF" in data)
        )
    # 动画 GIF:图像描述符(0x2C)出现两处及以上
    if ext == "gif":
        return data[:3] == b"GIF" and data[13:].count(b"\x2c") > 1
    return False


def main():
    if not DIR.is_dir():
        print(f"❌ 目录不存在: {DIR}")
        return

    files = [f for f in sorted(DIR.iterdir()) if f.is_file()]
    if not files:
        print("❌ 目录中没有文件")
        return

    anim = static = renamed = skipped = 0
    for f in files:
        stem = f.stem
        if "_动图" in stem or "_静态图" in stem:
            skipped += 1  # 已分类,跳过
            continue

        ext = f.suffix.lower().lstrip(".")
        data = f.read_bytes()
        a = is_animated(data, ext)
        tag = "_动图" if a else "_静态图"
        new_name = f"{stem}{tag}.{ext}"
        target = f.with_name(new_name)
        if target.exists():
            target.unlink()  # 防止覆盖冲突

        f.rename(target)
        renamed += 1
        kind = "🎞️ 动图  " if a else "🖼️ 静态图"
        print(f"{kind} {f.name}  →  {new_name}")
        if a:
            anim += 1
        else:
            static += 1

    print(f"\n✅ 完成: 重命名 {renamed} 个, 其中 动图 {anim} 个 / 静态图 {static} 个"
          f"{' (已分类跳过 ' + str(skipped) + ' 个)' if skipped else ''}")


if __name__ == "__main__":
    main()