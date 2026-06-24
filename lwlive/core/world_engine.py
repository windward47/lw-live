"""世界模型引擎 — 封装 LingBot-World 推理调用。

Spec: T06 (端到端验证), 参考 SPEC 5.4 节
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path

import numpy as np

# 将上游 lingbot-world 加入 Python 路径
_UPSTREAM = Path(__file__).resolve().parents[2] / "lingbot-world"
if str(_UPSTREAM) not in sys.path:
    sys.path.insert(0, str(_UPSTREAM))

from lwlive.core.compat import get_device, empty_cache, IS_ROCM

log = logging.getLogger(__name__)


class WorldEngine:
    """LingBot-World 推理引擎封装。"""

    def __init__(
        self,
        checkpoint_dir: str,
        resolution: str = "480*832",
        use_fast: bool = True,
        t5_cpu: bool = True,
        sample_steps: int = 20,
        chunk_frames: int = 17,
    ):
        self._ckpt_dir = checkpoint_dir
        self._resolution = resolution
        self._use_fast = use_fast
        self._t5_cpu = t5_cpu
        self._sample_steps = sample_steps
        self._chunk_frames = chunk_frames
        self._pipe = None  # WanI2V or WanI2VFast 实例

    def load(self) -> None:
        """加载模型权重 (冷启动，耗时较长)。"""
        # TODO T05/T06: 实例化 WanI2V 或 WanI2VFast
        # 需要在 compat 层适配完成后实现
        log.info(f"加载模型: {self._ckpt_dir} (fast={self._use_fast})")
        raise NotImplementedError("T06 待实现")

    def generate_chunk(
        self,
        prompt: str,
        image: np.ndarray | None = None,
        action_string: str | None = None,
        seed: int = 42,
    ) -> np.ndarray:
        """生成一个视频 chunk。

        Args:
            prompt: 增强后的英文 prompt
            image: 起始帧 (H, W, 3) uint8 RGB，None 则用上一帧
            action_string: WASD/IJKL 控制，如 "w-10,a-5"
            seed: 随机种子

        Returns:
            frames: (T, H, W, 3) uint8 RGB
        """
        raise NotImplementedError("T06 待实现")

    @property
    def is_loaded(self) -> bool:
        return self._pipe is not None
