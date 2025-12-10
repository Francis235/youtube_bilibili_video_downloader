#!/usr/bin/env python3
import argparse
import os
import sys
import shutil

from yt_dlp import YoutubeDL


def build_format_selector(max_height: str | None) -> str:
    """构建yt-dlp格式选择器，限制最大分辨率。

    Args:
        max_height: 最大高度，如 '1080' 或 '1080p'，None表示最佳质量

    Returns:
        yt-dlp格式字符串
    """
    if not max_height:
        return "bv+ba/b"
    try:
        height = int(str(max_height).rstrip("pP"))
    except ValueError:
        return "bv+ba/b"
    return f"bv[height<={height}]+ba/b[height<={height}]"


def is_bilibili_url(url: str) -> bool:
    """判断是否为Bilibili链接。"""
    return "bilibili.com" in url or "b23.tv" in url


def get_ydl_opts(args, is_bilibili: bool) -> dict:
    """根据视频平台构建yt-dlp配置。

    Args:
        args: 命令行参数
        is_bilibili: 是否为Bilibili视频

    Returns:
        yt-dlp配置字典
    """
    fmt = build_format_selector(args.quality)
    
    ydl_opts = {
        "outtmpl": os.path.join(args.out_dir, "%(title)s.%(ext)s"),
        "merge_output_format": "mp4",
        "format": fmt,
        "noplaylist": True,
        "retries": 10,
    }

    # Bilibili特定配置
    if is_bilibili:
        ydl_opts["http_headers"] = {
            "User-Agent": (
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            ),
            "Referer": "https://www.bilibili.com/",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate, br",
            "Origin": "https://www.bilibili.com",
        }
        ydl_opts["concurrent_fragment_downloads"] = 5
        # 添加额外的反爬措施
        ydl_opts["extractor_args"] = {
            "bilibili": {
                "download_dash_segments": ["concurrent"]
            }
        }

    # 处理cookies
    if args.cookies:
        if not os.path.isfile(args.cookies):
            print(f"错误：未找到cookies文件：{args.cookies}", file=sys.stderr)
            sys.exit(2)
        ydl_opts["cookiefile"] = args.cookies

    # 处理字幕
    if args.subtitles:
        ydl_opts.update({
            "writesubtitles": True,
            "writeautomaticsub": True,
            "subtitleslangs": ["zh-CN", "zh-Hans", "zh-Hant", "ja", "en"],
            "subtitlesformat": "srt/best",
        })

    # 调试模式
    if args.debug:
        ydl_opts["verbose"] = True

    return ydl_opts


def main() -> int:
    parser = argparse.ArgumentParser(
        description="从YouTube或Bilibili下载视频",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  # 下载YouTube视频
  %(prog)s "https://www.youtube.com/watch?v=xxxxx"
  
  # 下载Bilibili视频，限制720p
  %(prog)s "https://www.bilibili.com/video/BVxxxxxxx" -q 720
  
  # 使用cookies下载需要登录的视频
  %(prog)s "https://www.bilibili.com/video/BVxxxxxxx" -c cookies.txt
        """,
    )
    
    parser.add_argument("url", help="视频链接（支持YouTube和Bilibili）")
    parser.add_argument(
        "-o",
        "--out-dir",
        default="downloads",
        help="输出目录（默认：downloads）",
    )
    parser.add_argument(
        "-q",
        "--quality",
        default=None,
        help="最高分辨率，如 720 / 1080 / 1080p（默认最佳质量）",
    )
    parser.add_argument(
        "-c",
        "--cookies",
        default=None,
        help="cookies.txt 路径（下载需要登录的视频时使用）",
    )
    parser.add_argument(
        "-s",
        "--subtitles",
        action="store_true",
        help="下载字幕（包括自动生成的字幕）",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="显示详细调试信息",
    )
    
    args = parser.parse_args()

    # 创建输出目录
    os.makedirs(args.out_dir, exist_ok=True)

    # 检查ffmpeg
    if shutil.which("ffmpeg") is None:
        print(
            "提示：未检测到ffmpeg，可能无法合并视频与音频。建议先安装ffmpeg。",
            file=sys.stderr,
        )

    # 判断视频平台
    is_bilibili = is_bilibili_url(args.url)
    platform = "Bilibili" if is_bilibili else "YouTube"
    print(f"检测到 {platform} 链接")
    
    # Bilibili提示
    if is_bilibili and not args.cookies:
        print("提示：如果下载失败，建议使用 -c 参数提供cookies.txt文件")

    # 获取配置并下载
    ydl_opts = get_ydl_opts(args, is_bilibili)
    
    try:
        with YoutubeDL(ydl_opts) as ydl:
            print(f"开始下载...")
            code = ydl.download([args.url])
        print(f"下载完成！文件保存在：{args.out_dir}")
        return int(code or 0)
    except Exception as exc:
        print(f"下载失败：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())

