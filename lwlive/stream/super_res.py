"""超分辨率后处理 — Real-ESRGAN 480P → 1080P。

Spec: 5.6.4 超分辨率后处理
依赖: pip install realesrgan
"""
from __future__ import annotations

import logging

import numpy as np

log = logging.getLogger(__name__)


class SuperResProcessor:
    """Real-ESRGAN 超分辨率处理器。

    策略: 默认 2x 超分 (480→960P)，在推流编码时 pad 到 1080P。
    高端观众可选 4x。
    """

    def __init__(
        self,
        scale: int = 2,
        model_name: str = "realesrgan-x4plus",
        device: str = "cuda",
        half_precision: bool = True,
    ):
        self._scale = scale
        self._model_name = model_name
        self._device = device
        self._half = half_precision
        self._model = None

    def load(self) -> None:
        """加载超分模型。"""
        # TODO: 加载 Real-ESRGAN 模型
        # from realesrgan import RealESRGANer
        # self._model = RealESRGANer(...)
        log.info(f"加载超分模型: {self._model_name} (scale={self._scale})")
        raise NotImplementedError("超分模型加载待实现")

    def upscale(self, frame: np.ndarray) -> np.ndarray:
        """超分辨率处理。

        Args:
            frame: 输入帧 (H, W, 3) uint8, 如 480x832

        Returns:
            超分后帧 (H*scale, W*scale, 3) uint8, 如 960x1664
        """
        if self._model is None:
            self.load()
        # TODO: Real-ESRGAN 超分实现
        # 占位: 简单 bicubic 上采样
        import cv2

        h, w = frame.shape[:2]
        return cv2.resize(
            frame, (w * self._scale, h * self._scale), interpolation=cv2.INTER_CUBIC
        )

    @property
    def is_loaded(self) -> bool:
        return self._model is not None
