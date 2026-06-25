"""RIFE 实时帧插值 — 过渡帧垫底，保证 <100ms 视觉反馈。

Spec: 5.6.3 分层混合推流策略
依赖: pip install rife-ncnn-vulkan  或  pip install rife-pytorch
"""
from __future__ import annotations

import logging

import numpy as np

log = logging.getLogger(__name__)


class RIFEInterpolator:
    """RIFE (Real-time Intermediate Flow Estimation) 帧插值器。

    用途: 观众操作后，立刻从最后一帧生成 2-3 个过渡帧，
    制造"画面立刻动了"的错觉，为后台高质量生成争取时间。
    目标延迟: ~30-80ms。
    """

    def __init__(self, model_path: str | None = None, device: str = "cuda"):
        self._model_path = model_path
        self._device = device
        self._model = None

    def load(self) -> None:
        """加载 RIFE 模型。"""
        # TODO: 加载 rife-ncnn-vulkan 或 rife-pytorch 模型
        log.info("加载 RIFE 帧插值模型")
        raise NotImplementedError("RIFE 模型加载待实现")

    def interpolate(
        self, frame_prev: np.ndarray, n_frames: int = 2
    ) -> list[np.ndarray]:
        """从上一帧生成 n_frames 个过渡帧。

        Args:
            frame_prev: 上一 chunk 的最后一帧 (H, W, 3) uint8
            n_frames: 过渡帧数量 (2-3 帧足够)

        Returns:
            过渡帧列表, 每帧 (H, W, 3) uint8
        """
        if self._model is None:
            self.load()
        # TODO: RIFE 插值实现
        # 简单实现: 复制最后一帧 + 轻微模糊渐变作为"伪过渡"
        frames = []
        for i in range(n_frames):
            alpha = (i + 1) / (n_frames + 1)
            # 简单淡入淡出效果 (占位，后续替换为真正的 RIFE)
            frame = (frame_prev * (1 - alpha * 0.1)).astype(np.uint8)
            frames.append(frame)
        return frames

    @property
    def is_loaded(self) -> bool:
        return self._model is not None
