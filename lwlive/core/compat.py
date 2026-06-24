"""设备兼容层 — 统一 CUDA/ROCm 设备调用。

所有 torch 设备相关操作必须经过此模块，禁止在业务代码中直接调用 torch.cuda.*。
ROCm 下 torch.cuda.* 大部分函数通过 HIP 兼容层映射可用，此模块处理不兼容部分。

Spec: T03
"""
from __future__ import annotations

import logging
import torch

log = logging.getLogger(__name__)

IS_ROCM: bool = getattr(torch.version, "hip", None) is not None
"""True when running on AMD ROCm (HIP backend)."""


def get_device(rank: int = 0) -> torch.device:
    """获取计算设备 (CUDA/ROCm 统一)。"""
    return torch.device(f"cuda:{rank}")


def empty_cache() -> None:
    """释放 GPU 显存缓存。"""
    if torch.cuda.is_available():
        torch.cuda.empty_cache()


def synchronize() -> None:
    """等待 GPU 所有操作完成。"""
    if torch.cuda.is_available():
        torch.cuda.synchronize()


def get_backend() -> str:
    """分布式通信后端: NCCL (NVIDIA) / RCCL (AMD)。

    ROCm 的 torch.distributed 通过 HIP 映射使 'nccl' 可用，
    但实际使用的是 RCCL。此函数目前统一返回 'nccl'。
    """
    return "nccl"


def get_attention_backend() -> str:
    """注意力后端选择。

    Returns:
        "flash_attn_3" | "flash_attn_2" | "sdpa"
        AMD 平台返回 "sdpa" (torch.nn.functional.scaled_dot_product_attention)
    """
    if IS_ROCM:
        return "sdpa"
    try:
        import flash_attn_interface  # noqa: F401
        return "flash_attn_3"
    except ImportError:
        pass
    try:
        import flash_attn  # noqa: F401
        return "flash_attn_2"
    except ImportError:
        pass
    return "sdpa"


def device_info() -> dict:
    """返回当前设备信息摘要，用于日志和调试。"""
    info: dict = {
        "is_rocm": IS_ROCM,
        "cuda_available": torch.cuda.is_available(),
        "attention_backend": get_attention_backend(),
    }
    if torch.cuda.is_available():
        info["device_name"] = torch.cuda.get_device_name(0)
        info["device_count"] = torch.cuda.device_count()
        props = torch.cuda.get_device_properties(0)
        info["total_memory_gb"] = round(props.total_mem / (1024**3), 1)
    return info
