"""B站弹幕采集器 — blivedm 封装。

Spec: T11
依赖: pip install blivedm
"""
from __future__ import annotations

import asyncio
import logging
from typing import AsyncIterator

from lwlive.core.models import ViewerMessage

log = logging.getLogger(__name__)


class BilibiliCollector:
    """B站弹幕采集器。"""

    def __init__(self, room_id: int, cookie_file: str | None = None):
        self._room_id = room_id
        self._cookie_file = cookie_file
        self._queue: asyncio.Queue[ViewerMessage] = asyncio.Queue()

    async def start(self) -> None:
        """连接 B站弹幕服务器，开始接收弹幕。"""
        # TODO T11: 使用 blivedm 连接直播间
        # 1. 读取 cookie
        # 2. 创建 BLiveClient
        # 3. 注册弹幕回调 → self._queue.put()
        # 4. 自动重连
        log.info(f"连接 B站直播间: {self._room_id}")
        raise NotImplementedError("T11 待实现")

    async def messages(self) -> AsyncIterator[ViewerMessage]:
        """异步迭代器，持续产出标准化弹幕。"""
        while True:
            msg = await self._queue.get()
            yield msg

    async def stop(self) -> None:
        """断开连接。"""
        pass
