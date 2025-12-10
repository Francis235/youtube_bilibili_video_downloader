# 视频下载工具

从YouTube和Bilibili下载视频的命令行工具。

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 基本用法

```bash
# 下载YouTube视频
python download_video.py "https://www.youtube.com/watch?v=xxxxx"

# 下载Bilibili视频
python download_video.py "https://www.bilibili.com/video/BVxxxxxxx"
```

### 高级选项

```bash
# 限制分辨率为720p
python download_video.py "视频链接" -q 720

# 指定输出目录
python download_video.py "视频链接" -o 我的视频

# 下载字幕
python download_video.py "视频链接" -s

# 使用cookies（下载需要登录的视频）
python download_video.py "视频链接" -c cookies.txt

# 查看详细日志
python download_video.py "视频链接" --debug
```

### 获取cookies

如果需要下载需要登录才能观看的视频（如大会员内容），需要提供cookies文件：

1. 安装浏览器扩展：Get cookies.txt LOCALLY
2. 登录对应网站
3. 导出cookies.txt文件
4. 使用 `-c cookies.txt` 参数

## 依赖

- Python 3.9+
- yt-dlp
- ffmpeg（用于合并音视频流）

### 安装ffmpeg

```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg

# Windows
# 从 https://ffmpeg.org/download.html 下载
```

## 提起音频
可以使用ffmpeg提取.wav音频
```bash
ffmpeg -y -i input.mp4 -vn -acodec pcm_s16le -ar 16000 -ac 1 -loglevel error output.wav
ffmpeg -y -i input.mp4 -vn -acodec pcm_s16le -ar 16000 -ac 1 -loglevel error output.wav
```
