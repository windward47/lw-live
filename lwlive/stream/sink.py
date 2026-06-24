"""FFmpeg pipe 推流器。

Spec: T18
"""
from __future__ import annotations

import logging
import subprocess
from typing import BinaryIO

import numpy as np

log = logging.getLogger(__name__)


class StreamSink:
    """视频帧 → FFmpeg → RTMP 推流。"""

    def __init__(
        self,
        rtmp_url: str,
        fps: int = 30,
        width: int = 832,
        height: int = 480,
        codec: str = "h264",
        bitrate: str = "4M",
    ):
        self._rtmp_url = rtmp_url
        self._fps = fps
        self._width = width
        self._height = height
        self._codec = codec
        self._bitrate = bitrate
        self._process: subprocess.Popen | None = None

    def start(self) -> None:
        """启动 FFmpeg 推流进程。"""
        # TODO T18: 构建 FFmpeg 命令并启动子进程
        # ffmpeg -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS}
        #        -i pipe:0 -c:v libx264 -b:v {BITRATE}
        #        -f flv {RTMP_URL}
        log.info(f"推流启动: {self._rtmp_url}")
        raise NotImplementedError("T18 待实现")

    def push_frame(self, frame: np.ndarray) -> None:
        """推送一帧 (H, W, 3) uint8 RGB。"""
        if self._process and self._process.stdin:
            self._process.stdin.write(frame.tobytes())

    def stop(self) -> None:
        """停止推流。"""
        if self._process:
            self._process.stdin.close()  # type: ignore[union-attr]
            self._process.wait()
            self._process = None
