"""核心数据模型 — 全系统共享的数据结构。

Spec: T12
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

import numpy as np


class LiveMode(str, Enum):
    """直播模式。"""
    EXPLORE = "explore"      # 开放世界探索
    CANVAS = "canvas"        # 创意画布 / 梦境
    GAME = "game"            # 游戏模拟 (投票分支)
    CONTROL = "control"      # 实时操控 (竞技模式)


@dataclass
class ViewerMessage:
    """标准化的观众消息 (所有平台统一格式)。"""
    user_id: str
    username: str
    content: str
    timestamp: float
    platform: str                            # "bilibili" | "websocket" | ...
    image_url: str | None = None
    image_bytes: bytes | None = None         # 上传的图片原始数据


@dataclass
class ParsedCommand:
    """指令解析器的输出。"""
    action_string: str | None = None         # "w-10,a-5,j-10"
    prompt: str | None = None                # 场景描述 (中文, 待增强)
    preset_image_id: int | None = None       # 主播预设图库编号 (替代观众上传)
    mode_hint: LiveMode | None = None
    confidence: float = 0.0
    needs_cloud: bool = False                # True = 需要调用 DeepSeek 精析


@dataclass
class ModerationResult:
    """内容审核结果。"""
    safe: bool = True
    action: str = "pass"                     # "pass" | "replace" | "block"
    replacement: str | None = None           # 替换后的内容
    reason: str | None = None


@dataclass
class GenerationRequest:
    """世界模型的单次生成请求。"""
    prompt: str                              # 增强后的英文 prompt
    image: np.ndarray | None = None          # (H, W, 3) uint8 RGB
    action_string: str | None = None
    frame_num: int = 17                      # 4n+1
    seed: int = 42
    resolution: str = "480*832"


@dataclass
class WorldState:
    """持续世界的状态快照。"""
    session_id: str = ""
    current_scene_prompt: str = ""
    current_image: np.ndarray | None = None  # 最后一帧
    current_poses: np.ndarray | None = None
    current_intrinsics: np.ndarray | None = None
    chunk_count: int = 0
    total_frames: int = 0
    mode: LiveMode = LiveMode.EXPLORE
    scene_history: list[str] = field(default_factory=list)
