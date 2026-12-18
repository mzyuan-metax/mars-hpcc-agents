#!/bin/bash
# setup_cubridge.sh —— 在【离线机】运行：搭建 cu-bridge 编译链 ~/fa-cudir
#   · bin/nvcc、bin/gnu  ->  exec cucc（SDK 的 gnu 坏/缺 nvcc，必须包装）
#   · include           ->  软链到含 __macro_htcc.h + cuda_fp16.h 的 cu-bridge 头目录
# 用法： bash setup_cubridge.sh        （可设 HPCC_PATH / FACUDIR 覆盖默认）
set -e

HPCC=${HPCC_PATH:-/opt/hpcc}
CUDBRIDGE=$HPCC/tools/cu-bridge
FACUDIR=${FACUDIR:-$HOME/fa-cudir}

[ -x "$CUDBRIDGE/bin/cucc" ] || { echo "ERROR: 找不到 $CUDBRIDGE/bin/cucc"; exit 1; }

mkdir -p "$FACUDIR/bin"

# 包装器（nvcc 与 gnu 内容一致，都指向 cucc）；heredoc 内 \$ 转义=运行期展开，$HPCC 等=搭建期展开
cat > "$FACUDIR/bin/nvcc" <<WRAP
#!/bin/bash
export HPCC_PATH="\${HPCC_PATH:-$HPCC}"
export CUCC_PATH="\${CUCC_PATH:-$CUDBRIDGE}"
export HPCC_CLANG_PATH="\${HPCC_CLANG_PATH:-$HPCC/htgpu_llvm/bin}"
export CUDA_PATH="\${CUDA_PATH:-$FACUDIR}"
exec $CUDBRIDGE/bin/cucc "\$@"
WRAP
cp "$FACUDIR/bin/nvcc" "$FACUDIR/bin/gnu"
chmod +x "$FACUDIR/bin/nvcc" "$FACUDIR/bin/gnu"

# include -> 选一个同时含 __macro_htcc.h 与 cuda_fp16.h 的目录
INC=""
for cand in "$HOME/cu-bridge/CUDA_DIR/include" "$CUDBRIDGE/include"; do
  if [ -e "$cand/__macro_htcc.h" ] && [ -e "$cand/cuda_fp16.h" ]; then INC="$cand"; break; fi
done
[ -n "$INC" ] || { echo "ERROR: 未找到 cu-bridge 头（__macro_htcc.h / cuda_fp16.h）"; exit 1; }
rm -f "$FACUDIR/include"
ln -s "$INC" "$FACUDIR/include"

echo "== fa-cudir 就绪 =="
echo "   包装器: $FACUDIR/bin/{nvcc,gnu} -> $CUDBRIDGE/bin/cucc"
echo "   include: $FACUDIR/include -> $INC"
ls -la "$FACUDIR" | sed 's/^/   /'

# 自检：编译一个最小 .cu
TMP=$(mktemp /tmp/ct XXXXXX.cu)
printf '#include <cuda_fp16.h>\n__global__ void k(half*x){x[0]=__float2half(1.f);}\n' > "$TMP"
if HPCC_PATH=$HPCC CUCC_PATH=$CUDBRIDGE CUCC_CMAKE_ENTRY=2 HPCC_CLANG_PATH=$HPCC/htgpu_llvm/bin \
   CUDA_PATH=$FACUDIR HTCC_TOOLCHAIN_PROGRAM_TIMEOUT=5 "$FACUDIR/bin/nvcc" -c "$TMP" -o "$TMP.o" 2>/tmp/cterr; then
  echo "   自检编译: OK（nvcc->cucc->htcc 通）"
else
  echo "   自检编译: 失败（看 /tmp/cterr）"; grep -viE 'MarS|offload-arch|HTCC_TOOLCHAIN|cannot determine' /tmp/cterr | head -5
fi
rm -f "$TMP" "$TMP.o"