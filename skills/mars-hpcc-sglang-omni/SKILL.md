---
name: mars-hpcc-sglang-omni
description: 维护 sglang-omni-mars 仓库（SGLang-Omni 多阶段 omni/语音/TTS 服务运行时 v0.3.0 → Mars HTHPCC，官方源码直移纯 Python）：上游中立源码无批量符号替换、platforms 包装 sglang.srt.platforms CUDA 兼容面、relay 传输后端取舍（nixl/mooncake 休眠）。触发词：sglang-omni-mars 维护、SGLang-Omni Mars、omni 语音 TTS 运行时、sglang_omni 移植。
---

# mars-hpcc-sglang-omni —— sglang-omni-mars 仓库维护

> 维护 `mzyuan-metax/sglang-omni-mars`（tag v0.3.0）——SGLang-Omni（多阶段 omni/语音/TTS
> 服务运行时）的 Mars HTHPCC 移植。**官方源码直移，无厂商 patch 树**。

## 仓库与发布约定

| 项 | 约定 |
|---|---|
| 仓库 | mzyuan-metax/sglang-omni-mars（main 基线 + 0.3.0 版本分支；孤儿单提交，tag v0.3.0） |
| 上游 | sgl-project/sglang-omni v0.3.0（官方 tag，commit 178efb5） |
| Mars 版本标识 | `sglang-omni0.3.0-hpcc3.10.2.6`（载体 `sglang_omni/__init__.py` 的 `__version__`） |
| wheel | 纯 Python（sglang_omni 包），无设备端编译产物 |
| 测试记录 | mars-hpcc-ops 仓库 sglang-omni 目录 |

## 依赖关系

**运行依赖**：sglang（sglang-mars 栈）、Mars 版 torch、SDK 3.10.2.6、Python 3.12。
**上游特殊性**：官方中立源码——全树厂商标识扫描仅 1 处子串误报，**无批量符号替换需求**；
移植工作量集中在依赖适配与发布规范。
**技能依赖**：

| 技能 | 角色 |
|---|---|
| `mars-hpcc-sglang` | 宿主 sglang 栈（platforms 包装其 srt.platforms） |
| `mars-hpcc-convert` | 命名转换规则参照（本包基本用不到） |
| `mars-hpcc-github` | 发布规范（commit/README/Release/红线审计） |

## 移植经验

1. **目录形态**：`sglang_omni/`（pipeline/scheduling/relay/serve/models/platforms）；
   `platforms/` 包装 `sglang.srt.platforms`（Mars 上经 CUDA 兼容面解析）；
   `relay/` stage 间传输后端——shm/nccl/cuda_ipc 保留，**nixl/mooncake 可选休眠**；
   `vendor/` 对 flashinfer/sglang 上游模块的轻量包装（非第三方源码搬运）。
2. **不打包组件**：`sglang_omni_router/`（Rust 路由，独立二进制）、`sglang_omni_mlx/`
   （Apple Silicon MLX 后端，含 CI golden 数据）、各非 CUDA 后端变体 pyproject
   （cpu/musa/npu/rocm/xpu）——均不随 wheel 打包/不构建。
3. **移除项**：`.github/`（零 CI 铁律）、`_secbot-gate.yml`、`Voxt/`（macOS 桌面应用
   53MB 含 third_party 预编译二进制，与 Mars Linux GPU 栈无关）。
4. **上游测试与文档原样保留**（tests/examples/benchmarks/playground/docs/docker）。

## 编译

纯 Python 构建（pyproject 主配置）；无设备编译。

## 测试与验证

- 上游测试原样保留；真机验证聚焦依赖适配面（platforms 解析、relay 后端激活）。
- 测试记录入 mars-hpcc-ops 仓库。

## SDK 兼容

随宿主 sglang 栈版本走；升级 sglang 时同步核对 platforms 包装面与 relay 后端可用性。

## 待验证 / 已知缺口

- [ ] <本技能待真机验证的适配/性能结论>：现象/假设 + 验证条件 + 涉及版本（真卡实测后勾选并写结论）
- [ ] <跨项目复现后拟晋升为平台技能的候选经验>：来源项目 + 复现计数（≥2 项目晋升，见 `mars-hpcc-github` §0.11）
