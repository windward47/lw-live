# LWLive — LingBot-World Live

> 观众驱动的世界模型直播系统。观众通过 B站弹幕发送 prompt / WASD 操控指令，系统调用 LingBot-World 生成视频并实时推流。RIFE 过渡帧保证 <100ms 视觉反馈。

## Project

- **Spec**: `SPEC_LWLive.md` — 完整规格书 (架构/模块/任务/配置)，所有决策以此为准
- **上游模型源码**: `lingbot-world/` — Robbyant 的 LingBot-World 克隆 (只读参考，不直接修改)
- **本项目源码**: `lwlive/` — LWLive 应用层代码
- **目标硬件**: AMD Ryzen AI Max+ 395, 128GB 统一内存, Ubuntu 26 Wayland
- **关键约束**: 上游代码 100% CUDA 专属，需通过 `lwlive/core/compat.py` 适配 ROCm (gfx1151)
- **LLM 架构**: 本地 Qwen2.5-1.5B (95% 简单指令, 毫秒级) + DeepSeek API (5% 复杂指令, 异步)
- **首发平台**: B站 (blivedm)
- **输出模式**: 准连续 (RIFE 过渡帧 80ms 反馈 + LingBot-World 高质量生成 + xfade 转场)
- **超分辨率**: Real-ESRGAN 2x (480→960P, pad 到 1080P)
- **合规**: 砍掉观众上传图片 → 主播预设图库投票

## Commands

```bash
# 环境初始化
bash scripts/setup_rocm.sh          # ROCm 驱动安装
pip install -r requirements.txt     # Python 依赖

# 启动直播 (开发)
python -m lwlive.run_live --config config/local.yaml --mode explore --debug

# 启动直播 (生产)
python -m lwlive.run_live --config config/local.yaml --mode explore

# 主播控制台
uvicorn lwlive.web.app:app --host 0.0.0.0 --port 8080

# 性能测试
python -m lwlive.benchmark --resolution 480*832 --chunks 10 --output bench_report.json

# 单元测试
pytest tests/unit/ -v

# 集成测试
pytest tests/integration/ -v
```

## Architecture

```
lwlive/
├── core/
│   ├── compat.py          # ROCm/CUDA 设备抽象层 (gfx1151 适配)
│   ├── world_engine.py    # 封装 LingBot-World 推理调用
│   ├── orchestrator.py    # 交互编排：弹幕→LLM→调度→生成
│   └── world_state.py     # 持续世界状态管理
├── llm/
│   ├── llm_client.py      # DeepSeek API 统一客户端 (async, 仅 5% 复杂指令)
│   ├── local_llm.py       # 本地 Qwen2.5-1.5B (95% 简单指令, 毫秒级)
│   ├── prompt_enhancer.py # 中文→英文电影级 prompt
│   ├── content_moderator.py # 三级审核 (关键词/本地LLM/本地NSFW)
│   └── command_parser.py  # 弹幕→结构化指令 (本地粗筛 + 云端精析)
├── collector/
│   ├── base.py            # ViewerMessage 标准化 (无图片字段)
│   ├── bilibili.py        # B站弹幕 (blivedm)  ← 首发
│   └── websocket.py       # 通用 WebSocket 面板 (兜底)
├── stream/
│   ├── sink.py            # FFmpeg pipe 推流
│   ├── rife_interp.py     # RIFE 过渡帧生成 (80ms 内反馈)
│   ├── super_res.py       # Real-ESRGAN 超分辨率 (480→960P)
│   └── waiting_screen.py  # 等待画面/过渡动画
├── web/
│   ├── app.py             # FastAPI 控制台后端
│   └── api.py             # REST + WebSocket API
└── run_live.py            # 主入口
```

## Conventions

- **Spec-driven**: 所有实现必须对照 `SPEC_LWLive.md` 中的验收标准
- **任务编号**: 按 SPEC 附录 D 的 T01-T25 顺序推进，每完成一个在 spec 中打勾
- **设备调用**: 禁止直接 `import torch.cuda` — 经 `core/compat.py` 统一抽象
- **LLM 分层**: 95% 简单指令走本地 Qwen2.5-1.5B (零 API 成本)，5% 复杂指令才调 DeepSeek
- **延迟伪装**: 观众操作后 <100ms 必须有视觉反馈 (RIFE 过渡帧)，高质量画面异步跟上
- **图片交互**: 禁止观众直接上传图片 → 改为主播预设图库投票 (合规)
- **审核前置**: 所有观众输入必须先过审核再进世界模型，宁可静默替换不可中断推流
- **异步优先**: I/O 密集 (LLM/弹幕/推流) 用 asyncio，CPU 密集用 ProcessPoolExecutor
- **代码风格**: black (line-length=88) + isort + ruff; Conventional Commits (feat:/fix:/docs:)
- **测试**: pytest; 核心逻辑 ≥ 90% 覆盖; LLM/弹幕 API 调用必须 mock

## Notes

- 上游 `wan/modules/attention.py` L163-178 已有 SDPA fallback，是 AMD 平台的生命线
- 上游 `wan/utils/wasd_ijkl_to_c2ws.py` 定义了 action_string DSL 语法
- 上游 `wan/utils/system_prompt.py` 有完整的 Prompt 增强 system prompt 可参考
- `--allow_act2cam` 模式可同时接受 prompt + action_string + image
- model 权重需单独下载 (~28GB)，不纳入 git
