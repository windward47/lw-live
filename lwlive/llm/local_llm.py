"""本地 Qwen2.5-1.5B — 95% 简单指令的毫秒级处理。

Spec: 5.2 LLM 混合架构 (本地粗筛 + 云端精析)
依赖: pip install llama-cpp-python  或  pip install transformers

策略:
- 所有弹幕先经过本地小模型粗筛
- 简单 WASD 指令 (如 "w-10,a-5") → 直接解析，零 API 成本
- 简单场景描述 (如 "一座城堡") → 本地提取关键词
- 复杂长难句 / 触发特殊事件 → 标记为 "需要云端"，异步调用 DeepSeek
"""
from __future__ import annotations

import json
import logging
import re

from lwlive.core.models import ParsedCommand, LiveMode

log = logging.getLogger(__name__)

# WASD/IJKL 指令正则 (无需 LLM，直接匹配)
_ACTION_PATTERN = re.compile(
    r"^[wasdijkl]+-\d+(?:,[wasdijkl]+-\d+)*(?:,none-\d+)?$",
    re.IGNORECASE,
)


class LocalLLM:
    """本地 Qwen2.5-1.5B 指令解析器。"""

    def __init__(self, model_path: str = "Qwen/Qwen2.5-1.5B-Instruct"):
        self._model_path = model_path
        self._model = None

    def load(self) -> None:
        """加载本地模型。"""
        # TODO: 使用 llama-cpp-python 或 transformers 加载
        log.info(f"加载本地 LLM: {self._model_path}")
        raise NotImplementedError("本地 LLM 加载待实现")

    def parse_fast(self, text: str) -> ParsedCommand:
        """快速解析 (不调用模型，纯规则匹配)。

        用于:
        - 纯 WASD 指令 (如 "w-10,a-5")
        - 模式切换命令 (如 "/mode canvas")

        Returns:
            ParsedCommand, confidence > 0.8 表示确定匹配
        """
        text = text.strip()

        # 1. 纯动作指令
        if _ACTION_PATTERN.match(text.lower().replace(" ", "")):
            return ParsedCommand(
                action_string=text.lower().replace(" ", ""),
                confidence=0.95,
            )

        # 2. 主播命令
        if text.startswith("/mode "):
            mode_str = text[6:].strip().lower()
            try:
                mode = LiveMode(mode_str)
                return ParsedCommand(mode_hint=mode, confidence=1.0)
            except ValueError:
                pass

        # 3. 无法快速解析，需要 LLM
        return ParsedCommand(confidence=0.0)

    def parse_with_llm(self, text: str) -> ParsedCommand:
        """使用本地小模型解析 (毫秒级)。

        用于:
        - 自然语言场景描述 (如 "前方出现一座城堡")
        - 混合指令 (如 "前进然后左转看瀑布")
        """
        if self._model is None:
            self.load()
        # TODO: 调用本地模型推理
        # prompt = PARSE_SYSTEM + text
        # response = self._model.generate(prompt)
        # return json.loads(response)
        raise NotImplementedError("本地 LLM 推理待实现")

    def needs_cloud(self, text: str) -> bool:
        """判断是否需要调用云端 DeepSeek。

        需要云端的场景:
        - 文本超过 50 字 (复杂描述)
        - 包含多个子句
        - 触发特殊投票事件
        """
        if len(text) > 50:
            return True
        if text.count("，") + text.count(",") > 2:
            return True
        return False
