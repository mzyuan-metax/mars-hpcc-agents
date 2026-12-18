# vLLM 系仓库编译测试配方（无 GPU 机器 + hpcc/maca SDK）

2026-12-15 实测：在本机（无 MarS/MacA GPU、conda py312 + mars torch 2.10.0+mars3.10.2.6、
/opt/hpcc 与 /opt/maca SDK 已装）完成 **vllm-mars 0.35.0 全量编译**（42 .cu + 5 .cpp → 3 个原生扩展 → wheel），
并定位 **vllm-metax 0.35.0 编译阻塞原因**。本配方可复用于其他 vLLM 系仓库（vllm-metax 等）在同款机器上的编译测试。

## 结果速览

| 仓库 | 结果 | 说明 |
|---|---|---|
| vllm-mars 0.35.0 | ✅ 全量编译成功 | wheel `vllm_mars-0.35.0+hpcc3.10.2.6.torch2.10.0-cp312`（27.6MB，724 entries）；`_C_stable_libtorch.abi3.so`、`_moe_C_stable_libtorch.abi3.so`、`cumem_allocator.abi3.so` 全部生成且 ctypes 加载通过 |
| vllm-metax 0.35.0 | ⛔ 本机阻塞 | 缺 MACA 版 torch（setup.py 需 `torch.utils.cpp_extension.MACA_HOME`）；且本机 MACA SDK clang include 缺 `__clang_maca_common_define.h`（mxcc 设备编译不可用）。已验证打包层：`setup.py --version` → `0.35.0+gf1ff4b.d20261215.maca3.10.2.6.torch2.10.0`（正确读取 MACA SDK 版本） |

## 编译链全景（hpcc 侧）

```
cmake → nvcc(shim) → cucc(cu-bridge 参数转换) → gohtccbin → htcc(htgpu_llvm)
主机代码 → /usr/bin/gcc (gnu wrapper 亦可用)
```

cu-bridge 关键文件（/opt/hpcc/tools/cu-bridge/）：
- `bin/cucc`：1200+ 行 nvcc 参数转换脚本（→ htcc 参数），conf.json 在同目录
- `bin/gohtccbin`：Go 二进制，执行转换后的编译脚本
- `tools/mock/mock_nvcc.py`：cmake 探测协议模拟（--version / -v __cmake_determine_cuda /
  CMakeCUDACompilerId / CMakeCUDACompilerABI），**不编译真实代码**（未识别命令静默 rc=0）
- `tools/link.json`：虚拟工具包清单（CUDA 库名 → hpcc 库名映射）
- `tools/cmake_hpcc`（=cmake_maca，两者相同）：CUCC_CMAKE_ENTRY=2 → cmake_mock（mock nvcc）；
  否则 cmake_assist（按 which nvcc/CUDA_PATH 暂存真实工具包）
- `tools/multi_target.sh`、`pre_make`：暂存辅助

## 配方步骤

### 1. 搭虚拟 CUDA 工具包（work/cuda-toolkit，记 $TKIT）

cmake 需要一个"真" CUDA 工具包目录做检测；用 cu-bridge 资源拼出来：

```bash
TKIT=.../cuda-toolkit; HP=/opt/hpcc; CU=$HP/tools/cu-bridge; MOCK=$CU/tools/mock
mkdir -p $TKIT/{bin,lib64/stubs,extras/CUPTI,nvvm/libdevice,targets/x86_64-linux}

# nvcc shim：探测协议委托 mock_nvcc.py，真实编译透传 cucc（见下）
# include：cu-bridge 的 CUDA 兼容头（含 __macro_htcc.h、cuda_runtime.h 等）
ln -s $CU/include $TKIT/include
ln -s $CU/extras/CUPTI/include $TKIT/extras/CUPTI/include

# lib64：CUDA 库名 -> hpcc 库（link.json 口径；libcudart_static.a 也要！指向 libhcruntime.so）
ln -s $HP/lib/libhcruntime.so $TKIT/lib64/libcudart.so          # 及 .so.11.0/.so.11.7.60
ln -s $HP/lib/libhcruntime.so $TKIT/lib64/libcudart_static.a    # ← 缺它 TryCompile 链接失败
ln -s $HP/lib/libhcruntime.so $TKIT/lib64/libcudadevrt.a
ln -s $HP/lib/libsymbol_cu.so $TKIT/lib64/libcuda.so            # 及 .so.1、stubs/
ln -s $HP/lib/libhcblas.so $TKIT/lib64/libcublas.so  # Lt/curand/cusolver/cufft/nccl/sparse/pti/jpeg/ToolsExt/nvrtc 同理
ln -s $HP/lib/libhccl.so $TKIT/lib64/libnccl.so

# bin：mock 探测所需文件 + 主机编译器
ln -s $MOCK/a.out $TKIT/bin/a.out                              # ← 缺它编译器 ID 检测失败
ln -s $MOCK/CMakeCUDACompilerABI.cpp $TKIT/bin/
ln -s $MOCK/CMakeCompilerABI.h $TKIT/bin/
ln -s $CU/bin/conf.json $TKIT/bin/
for t in cc c++ gcc g++ gfortran; do ln -s /usr/bin/$t $TKIT/bin/$t; done
touch $TKIT/nvvm/libdevice/libdevice.bc                        # cmake 要求存在（占位即可）
ln -s $TKIT/lib64 $TKIT/targets/x86_64-linux/lib
ln -s $TKIT/include $TKIT/targets/x86_64-linux/include
```

### 2. nvcc shim（$TKIT/bin/nvcc）

```bash
#!/bin/bash
# cmake 探测查询委托 mock_nvcc.py（输出可解析）；真实编译透传 cucc
joined="$*"
case "$joined" in
  *CMakeCUDACompilerId.cu*|*CMakeCUDACompilerABI.cu*|*__cmake_determine_cuda*)
    exec python3 /opt/hpcc/tools/cu-bridge/tools/mock/mock_nvcc.py "$@" ;;
esac
if [ "$1" = "--version" ] || [ "$1" = "-V" ]; then
  exec python3 /opt/hpcc/tools/cu-bridge/tools/mock/mock_nvcc.py "$@"
fi
exec /opt/hpcc/tools/cu-bridge/bin/cucc "$@"
```

### 3. 构建环境

```bash
export HPCC_PATH=/opt/hpcc
export CUBRIDGE_HOME=<workspace>/cubridge-home   # cu-bridge 日志/临时脚本目录（需可写）
export CUDA_PATH=$TKIT                          # torch cpp_extension 会把它当 CUDA_HOME
export CUCC_PATH=$HPCC_PATH/tools/cu-bridge
export CPATH=$TKIT/include                      # htcc 内建头 __macro_htcc.h（ABI 检测不带 -I）
export PATH=$TKIT/bin:$HPCC_PATH/htgpu_llvm/bin:$HPCC_PATH/bin:$CUCC_PATH/tools:$CUCC_PATH/bin:<conda bin>:/usr/bin:/bin
export LD_LIBRARY_PATH=$HPCC_PATH/lib:$HPCC_PATH/ompi/lib:$HPCC_PATH/htgpu_llvm/lib:$LD_LIBRARY_PATH
# 关键：不要设 CUCC_CMAKE_ENTRY=2（那是 mock 模式，.cu 不会真编译）
export USE_PRECOMPILED_KERNEL=0                 # 源码编译 csrc（否则跳过自定义算子）
export MAX_JOBS=4                               # 内存小的机器调低
export VLLM_TARGET_DEVICE=cuda
export SETUPTOOLS_SCM_PRETEND_VERSION=0.35.0    # fork 无 tag 时给版本号
python setup.py bdist_wheel --dist-dir <out>
```

### 4. 转换规则（编译必需项，已入 rules.json）

- `metaxgpu→marsgpu`：CMakeLists 编译标志 `-mllvm -metaxgpu-igroup` → htcc 实测接受 `-marsgpu-igroup`
- `maxmregcount→maxrregcount`：q_gemm.cu 的 `-maxmregcount=128` 在 mxcc 侧无效（仅警告 unused），
  htcc 侧报错并建议 `-maxrregcount=128`
- `mxc→htc`：编译器内建 `__builtin_mxc_*` → `__builtin_htc_*`（htgpu_llvm `__clang_hpcc_mma_functions.h`
  实证；alnum 边界保护 mxcc/mxcd）
- torch 版本门：`csrc/libtorch_stable/cuda_view_compat.cpp` 有 `#if TORCH_VERSION != 2.13 → #error`；
  本机 torch 2.10 做冒烟编译时需本地临时放宽（**不要提交**），或安装 torch 2.13+mars

## 迭代踩坑记录（按遇到顺序）

1. `CUCC_CMAKE_ENTRY=2`（照搬 hcoplib env.sh）→ cmake_mock 模式：nvcc 为 mock，.cu 全部静默不编译
   （ninja 显示 Building 但无 .cu.o 产出，链接报 no such file）。**编译必须用默认 assist 模式**。
2. 未搭工具包 → `Could NOT find CUDA` / `Couldn't find CUDA library root`。
3. cucc `--version` 输出 `htcc version 1.0.0`（非 nvcc 格式）→ cmake 解析失败 → shim 委托 mock。
4. mock 的 ID 处理要 `shutil.copy($CUDA_PATH/bin/a.out)` → 工具包缺 a.out → python 异常 rc=1 →
   "Compiling the CUDA compiler identification source file failed"。
5. TryCompile 链接 `-lcudart_static` → 工具包缺 `libcudart_static.a`（link.json 里映射到 libhcruntime.so）。
6. ABI 检测编译 `$CUDA_PATH/bin/CMakeCUDACompilerABI.cpp` → 需把 mock 目录的 ABI 文件放进工具包 bin/。
7. `-maxmregcount=128` → htcc 报错（见规则）。
8. `__builtin_mxc_*` → undeclared identifier（见规则）。
9. htcc 警告 "No MarS GPU detected… default architecture"：无 GPU 机器正常现象，用默认架构
   （htcore1000）编译，不影响编译测试结论。

## vllm-metax 侧说明

- 打包层可用：`setup.py --version` 正确产出 `0.35.0+g<commit>.d<date>.maca3.10.2.6.torch2.10.0`
  （get_maca_version() 读 `$MACA_PATH/Version.txt`）。
- 原生编译阻塞：(a) 无 MACA 版 torch（`MACA_HOME` 导入失败 → USE_MACA=False，且 csrc 需 torch 2.13 API）；
  (b) 本机 MACA SDK 的 clang include 缺 `__clang_maca_common_define.h`，mxcc 设备编译直接失败
  （`/opt/maca/mxgpu_llvm/lib/clang/19/include/` 有其余 `__clang_maca_*.h`，唯缺此文件——SDK 安装不完整）。
- 完整编译需：MACA 版 torch（2.13.0+metax3.x）+ 完整 MACA SDK（或修复 clang include）+ maca 侧 cu-bridge。
-  metax 源码中的 `__builtin_mxc_*`、`-metaxgpu-*`、`-maxmregcount` 在 MACA 工具链下是原生的，无需转换；
  转换只在产出 mars 侧源码时适用（见 rules.json）。