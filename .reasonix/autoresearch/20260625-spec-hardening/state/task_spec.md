# Task Spec: Spec Hardening Based on DeepSeek V4 Feedback

## Goal
Update SPEC_LWLive.md, AGENTS.md, and project scaffolding to address three critical issues
identified by DeepSeek V4 review, plus integrate the RIFE transition-frame strategy.

## Scope
1. **Latency**: Add RIFE-based transition frame layer (分层混合策略) to spec and architecture
2. **Cost**: Redesign LLM layer — local Qwen2.5-1.5B for 95% simple commands, DeepSeek for 5% complex
3. **Compliance**: Remove "viewer image upload" → replace with "host preset image library voting"
4. **Super Resolution**: Add Real-ESRGAN/upscale post-processing pipeline to spec
5. **Monetization**: Add "算力众筹" tiered experience mechanism to spec

## Non-Goals
- Implementing RIFE/Qwen integration (spec + scaffolding only)
- Changing upstream LingBot-World code
- Production deployment

## Success Criteria
- [ ] SPEC_LWLive.md updated with all 5 items above
- [ ] AGENTS.md reflects new architecture decisions
- [ ] Key stub files updated (orchestrator, stream/sink, llm layer)
- [ ] Config templates updated
- [ ] All changes committed and pushed

## Verification Gates
1. SPEC sections read back and confirmed consistent
2. No contradictions between SPEC, AGENTS.md, and code stubs
3. Git push succeeds
