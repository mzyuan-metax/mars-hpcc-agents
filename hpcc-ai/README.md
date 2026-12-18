# hpcc-ai/ —— Mars HTHPCC AI 框架迭代历史与经验

按框架分子目录，记录每个框架的**迭代进展、适配规则、测试规则、编译发包规则与约定规则**。

| 文件/目录 | 内容 |
|---|---|
| `frameworks-status.md` | **已完成移植框架总表**（dsh-space 工作区，2026-12-18 核查）：20+ 框架的移植/编译/测试/发布状态 + 产物清单 + 待办 |
| `vllm-mars/iteration-history.md` | vLLM → Mars：分支一览、迁移管线约定、规则演进、已知坑 |
| `pytorch-mars/iteration-history.md` | PyTorch → Mars：版本线（六版本已发布）、S1~S7 方法论、坑 Top-10、缺口案例 |
| `pytorch-mars/iteration-status.md` | dsh-space-torch 工作区全貌：目录地图、产物、测试结论、发布、下轮待办 |

新框架（如 sglang-mars、flash-attention-mars、triton-mars）的状态已收录在
`frameworks-status.md` 总表；需要独立迭代历史时再建子目录。

## 记录规范

每个框架目录至少包含 `iteration-history.md`，按以下结构更新：

1. **版本线表格**：版本号 | 状态（✅完成/🔄进行/⏸阻塞）| 关键产物与日期；
2. **本轮迭代记录**：源版本、规则变更、验证结论、遗留问题；
3. **规则沉淀**：新增映射规则/DNR 项及时回写到对应技能（skills/）并在本目录留痕。