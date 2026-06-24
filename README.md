<div align="center">

# 🌍 LWLive

### LingBot-World Live — 观众驱动的世界模型直播系统

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Based on LingBot-World](https://img.shields.io/badge/Based%20on-LingBot--World-orange.svg)](https://github.com/Robbyant/lingbot-world)

观众通过直播弹幕发送文字 / 图片 / 操控指令 → 世界模型实时生成视频 → 直播画面持续演变

</div>

---

## ✨ 这是什么

LWLive 是一个将**世界模型**与**直播平台**打通的实验性系统。观众不再只是旁观者——每条弹幕都是对虚拟世界的输入：

```
观众 A: "前方出现一座哥特式城堡"        → 场景更新
观众 B: [上传一张赛博朋克街道的图片]     → 场景切换
观众 C: "w-10, a-5, j-10"              → 摄像机前进、左转、俯视
         ↓
    ┌──────────────┐
    │  世界模型引擎  │ → 实时生成视频 → 直播画面
    └──────────────┘
```

## 🎯 核心特性

| 特性 | 说明 |
|---|---|
| 🌐 **世界模型驱动** | 基于 [LingBot-World](https://github.com/Robbyant/lingbot-world) (14B DiT)，生成高保真、物理一致的视频 |
| 🎮 **双模控制** | 支持文字 prompt（场景语义）和 WASD/IJKL（相机操控）同时生效 |
| 💬 **弹幕交互** | B站弹幕实时接入，LLM 解析自然语言为结构化指令 |
| 🤖 **LLM 辅助** | DeepSeek API 驱动 Prompt 增强、内容审核、指令解析 |
| 📺 **准连续推流** | FFmpeg 推流至 B站/抖音/Twitch，chunk 生成 + 过渡动画，画面不中断 |
| 🎨 **多模式** | 开放世界探索 / 创意画布 / 游戏模拟 / 实时竞技 |
| 🛡️ **三级审核** | 关键词 → LLM 审核 → 图片审核，不当内容静默替换 |

## 📐 架构

```
┌─────────────────────────────────────────────────┐
│              直播平台 (B站 / 抖音 / Twitch)         │ ← RTMP 推流
└───────────────────────┬─────────────────────────┘
                        │
┌───────────────────────┴─────────────────────────┐
│                  推流层 (Stream Sink)              │
│  帧缓冲 → FFmpeg 编码 → RTMP/SRT                 │
└───────────────────────┬─────────────────────────┘
                        │
┌───────────────────────┴─────────────────────────┐
│               世界模型引擎 (World Engine)           │
│  LingBot-World Base (Act) / Fast                 │
│  支持 prompt + action_string + image 同时输入      │
└───────────────────────┬─────────────────────────┘
                        │
┌───────────────────────┴─────────────────────────┐
│               交互编排层 (Orchestrator)             │
│  弹幕采集 → LLM 解析/审核 → 投票聚合 → 调度        │
└───────────────────────┬─────────────────────────┘
                        │
┌───────────────────────┴─────────────────────────┐
│                辅助 LLM 层 (DeepSeek API)          │
│  Prompt 增强 / 内容审核 / 指令解析                  │
└─────────────────────────────────────────────────┘
```

## 🗂️ 项目结构

```
lw-live/
├── AGENTS.md                 # AI Agent 项目记忆
├── SPEC_LWLive.md            # 完整项目规格书
├── config/
│   ├── default.yaml          # 默认配置
│   └── local.yaml.example    # 本地开发配置模板
├── lwlive/                   # 应用源码
│   ├── core/
│   │   ├── compat.py         # ROCm/CUDA 设备抽象层
│   │   ├── models.py         # 数据模型
│   │   ├── world_engine.py   # 世界模型引擎封装
│   │   └── orchestrator.py   # 交互编排
│   ├── llm/
│   │   ├── llm_client.py     # DeepSeek API 客户端
│   │   ├── prompt_enhancer.py
│   │   ├── content_moderator.py
│   │   └── command_parser.py
│   ├── collector/
│   │   ├── bilibili.py       # B站弹幕采集
│   │   └── websocket.py      # 通用输入面板
│   ├── stream/
│   │   ├── sink.py           # FFmpeg 推流
│   │   └── waiting_screen.py
│   └── web/
│       ├── app.py            # 主播控制台
│       └── api.py
├── tests/
├── scripts/
└── lingbot-world/            # 上游模型 (只读参考)
```

## 🚀 快速开始

### 环境要求

| 项 | 要求 |
|---|---|
| Python | ≥ 3.10 |
| GPU | NVIDIA (CUDA) 或 AMD (ROCm) |
| 显存 | ≥ 24GB (量化) / ≥ 48GB (BF16) |
| OS | Ubuntu 24.04+ (推荐) / Ubuntu 26 (实验) |

### 安装

```bash
git clone https://github.com/windward47/lw-live.git
cd lw-live
pip install -r requirements.txt

# AMD GPU (TheRock nightly ROCm)
pip install --index-url https://rocm.nightlies.amd.com/v2/gfx1151/ \
    torch torchaudio torchvision

# NVIDIA GPU
pip install flash-attn --no-build-isolation
```

### 配置

```bash
cp config/local.yaml.example config/local.yaml
# 编辑 config/local.yaml，填入：
#   - DeepSeek API key
#   - B站直播间 ID
#   - RTMP 推流地址
```

### 下载模型

```bash
pip install "huggingface_hub[cli]"
huggingface-cli download robbyant/lingbot-world-base-cam \
    --local-dir ./models/lingbot-world-base-cam
```

### 启动

```bash
# 开发模式 (含调试日志)
python -m lwlive.run_live --config config/local.yaml --mode explore --debug

# 主播控制台 (浏览器访问 localhost:8080)
uvicorn lwlive.web.app:app --host 0.0.0.0 --port 8080
```

## 🎮 直播模式

| 模式 | 说明 | 观众操作 |
|---|---|---|
| 🗺️ **探索** | 开放世界持续漫游 | 文字描述场景 + WASD 操控 |
| 🎨 **画布** | 创意自由创作 | 描述风格/场景，prompt 主导 |
| 🎲 **游戏** | 投票决策分支 | 投票选择路径/行动 |
| ⚔️ **竞技** | 实时操控对战 | WASD/IJKL 加权投票 |

## 📊 竞品对比

| | LWLive | Oasis | Genie 2 | Open-Sora | MuseV |
|---|---|---|---|---|---|
| 世界模型 | ✅ | ✅ | ✅ | ❌ | ❌ |
| 实时生成 | ✅ (目标) | ✅ 20fps | 未知 | ❌ | ⚠️ |
| 直播推流 | ✅ | ❌ | ❌ | ❌ | ❌ |
| 多观众交互 | ✅ | ❌ | ❌ | ❌ | ❌ |
| LLM 集成 | ✅ | ❌ | ❌ | ❌ | ❌ |
| 开源 | ✅ | ✅ (500M) | ❌ | ✅ | ✅ |

> **LWLive 占据独特定位**: 世界模型 × 直播 × 观众交互 × LLM 语义理解，目前无直接竞品。

## ⚠️ 已知限制

- **AMD ROCm**: gfx1151 (RDNA 3.5) 仅 TheRock nightly 支持，非生产就绪
- **推理性能**: iGPU 算力有限，480P 目标 2-5s/chunk，需持续优化
- **DeepSeek 不支持图片输入**: 图片审核需额外多模态 API
- **模型权重**: ~28GB，需单独下载，不纳入 git

## 📄 License

本项目采用 [MIT License](LICENSE) 开源。

上游模型 [LingBot-World](https://github.com/Robbyant/lingbot-world) 采用 Apache 2.0 License。

## 🙏 致谢

- [LingBot-World](https://github.com/Robbyant/lingbot-world) — Robbyant 团队的世界模型
- [Wan2.2](https://github.com/Wan-Video/Wan2.2) — 基础视频生成框架
- [DeepSeek](https://platform.deepseek.com/) — LLM API
- [blivedm](https://github.com/xfgryujk/blivedm) — B站弹幕采集库

## 📖 参考

- [LingBot-World Paper](https://arxiv.org/abs/2601.20540)
- [TheRock (AMD ROCm nightly)](https://github.com/ROCm/TheRock)
