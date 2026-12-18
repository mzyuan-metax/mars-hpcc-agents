#!/bin/bash
# build_offline.sh —— 在【离线机】运行：编译 HPCC 栈包（make kernel + setup.py bdist_wheel）
# 这是 flash-attention 式模板（make kernel 全量 GPU kernel + setup.py 出 wheel）；
# 换包时按 AGENTS.md §7 调整构建目标（PKG_SRC 必改，make 目标/kernel 目录视包而定）。
#
# 用法（离线机）：
#   PKG_SRC=~/fa-build/flash-attn VENV=~/fa-venv MHA_NUM_JOBS=64 bash build_offline.sh
# 长构建建议 nohup detach + watch_build.sh 轮询：
#   nohup setsid bash build_offline.sh > ~/fa-build/build.log 2>&1 </dev/null &
set -u

PKG_SRC=${PKG_SRC:-$HOME/fa-build/flash-attn}   # 源码目录（必按包改）
VENV=${VENV:-$HOME/fa-venv}                       # venv（含 torch2.13+cmake+ninja）
HPCC=${HPCC_PATH:-/opt/hpcc}
MHA_NUM_JOBS=${MHA_NUM_JOBS:-64}                  # make kernel 并行（大内存机可高；小内存调低）
MAX_JOBS=${MAX_JOBS:-32}                          # setup.py/ninja 并行
FACUDIR=${FACUDIR:-$HOME/fa-cudir}

cd "$PKG_SRC" || { echo "ERROR: 进不去 $PKG_SRC"; exit 1; }

# ---- 编译环境（底座，换包不变）----
export HPCC_PATH=$HPCC
export CUCC_PATH=$HPCC/tools/cu-bridge
export CUCC_CMAKE_ENTRY=2
export HPCC_CLANG_PATH=$HPCC/htgpu_llvm/bin
export CUDA_PATH=$FACUDIR
export PATH=$FACUDIR/bin:$VENV/bin:$HPCC/htgpu_llvm/bin:$HPCC/bin:$HPCC/tools/cu-bridge/tools:$HPCC/tools/cu-bridge/bin:$PATH
export LD_LIBRARY_PATH=$HPCC/lib:$HPCC/htgpu_llvm/lib:$HPCC/ompi/lib:$VENV/lib/python3.12/site-packages/torch/lib:${LD_LIBRARY_PATH:-}
export HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=3   # 防 htcc 探测 GPU 挂起
export MAX_JOBS=$MAX_JOBS

echo "=== START $(date +%H:%M:%S) PKG=$PKG_SRC ==="
echo "python=$($VENV/bin/python --version 2>&1)  cmake=$(command -v cmake)  nvcc=$(command -v nvcc)  ninja=$(command -v ninja)"

# ---- lib_dir 兜底：setup.py 的 lib_dir=Path(CUDA_HOME).parent.parent/lib，链接直接引用其下 libhcblas.so ----
LIBDIR="$(cd "$FACUDIR/../.." 2>/dev/null && pwd)/lib"   # ≈ CUDA_PATH.parent.parent/lib
if [ ! -e "$LIBDIR/libhcblas.so" ]; then
  echo "!! 预期 libhcblas.so 在 $LIBDIR/libhcblas.so（不存在）——按 AGENTS.md §5 软链到 /opt/hpcc/lib"
fi

# ---- 构建 ----
echo "=== make kernel MHA_NUM_JOBS=$MHA_NUM_JOBS $(date +%H:%M:%S) ==="
make kernel MHA_NUM_JOBS=$MHA_NUM_JOBS 2>&1
echo "KERNEL_EXIT=$? $(date +%H:%M:%S)"
ls -la build_kernel/*.a 2>&1

echo "=== setup.py bdist_wheel $(date +%H:%M:%S) ==="
$VENV/bin/python setup.py bdist_wheel 2>&1
echo "WHEEL_EXIT=$? $(date +%H:%M:%S)"

echo "=== dist ==="; ls -la dist/*.whl 2>&1
echo "=== ALLDONE $(date +%H:%M:%S) ==="   # watch_build.sh 据此标记判完成