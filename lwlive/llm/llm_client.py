"""DeepSeek API 统一客户端 — 所有 LLM 调用经过此类。

Spec: T07
"""
from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field

import httpx

log = logging.getLogger(__name__)

# ── 默认 System Prompts ──

ENHANCE_SYSTEM = """你是一位电影导演，旨在为用户输入的原始prompt添加电影元素，改写为优质(英文)Prompt。
规则：
1. 从时间、光源、色调、镜头、构图等维度添加不超过4个电影设定
2. 完善主体特征细节，增加背景元素
3. 输出60-200字英文prompt
4. 不输出"改写后prompt:"等前缀
5. 如存在色情/暴力/政治敏感内容，替换为完全不同的高美感prompt
"""

MODERATE_SYSTEM = """你是一个内容审核器。判断用户输入是否包含以下内容：
- 色情/性暗示
- 暴力/血腥
- 政治敏感
- 仇恨言论
- 违法内容

输出JSON: {"safe": true/false, "action": "pass/replace/block", "replacement": "安全替代内容或null", "reason": "原因"}
"""

PARSE_SYSTEM = """你是一个指令解析器。从用户的弹幕中提取以下信息：
1. 移动指令: w(前进) a(左移) s(后退) d(右移) i(仰视) j(俯视) k(左转) l(右转)
   输出格式: "w-10,a-5" (键-帧数)
2. 场景描述: 用户想要看到的场景、物体、风格
3. 模式切换: explore/canvas/game/control

输出JSON: {"action_string": "...", "prompt": "...", "mode_hint": "...", "confidence": 0.0-1.0}
如果都不是，confidence=0。不要解释。
"""


@dataclass
class DeepSeekConfig:
    """DeepSeek API 配置。"""
    api_key: str = ""
    base_url: str = "https://api.deepseek.com"
    model: str = "deepseek-chat"
    timeout: float = 3.0
    max_retries: int = 1
    temperature: float = 0.3
    max_tokens: int = 512


class DeepSeekClient:
    """DeepSeek API 异步客户端。"""

    def __init__(self, config: DeepSeekConfig):
        self._cfg = config
        self._http: httpx.AsyncClient | None = None

    async def _ensure_client(self) -> httpx.AsyncClient:
        if self._http is None:
            self._http = httpx.AsyncClient(
                base_url=self._cfg.base_url,
                timeout=self._cfg.timeout,
                headers={"Authorization": f"Bearer {self._cfg.api_key}"},
            )
        return self._http

    async def chat(self, system: str, user: str) -> str:
        """单轮对话，返回 assistant 文本。"""
        client = await self._ensure_client()
        resp = await client.post("/v1/chat/completions", json={
            "model": self._cfg.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": self._cfg.temperature,
            "max_tokens": self._cfg.max_tokens,
        })
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]

    async def chat_json(self, system: str, user: str) -> dict:
        """单轮对话，强制 JSON 输出。"""
        client = await self._ensure_client()
        resp = await client.post("/v1/chat/completions", json={
            "model": self._cfg.model,
            "messages": [
                {"role": "system", "content": system + "\n必须以JSON格式输出。"},
                {"role": "user", "content": user},
            ],
            "temperature": 0.1,
            "max_tokens": self._cfg.max_tokens,
            "response_format": {"type": "json_object"},
        })
        resp.raise_for_status()
        return json.loads(resp.json()["choices"][0]["message"]["content"])

    async def close(self) -> None:
        if self._http:
            await self._http.aclose()
            self._http = None
