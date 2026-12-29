# 持久化参考实现（level-3 benchmark harness）——生态规范 mars-hpcc-github §6A.19（发布级）参考脚本。
# 快照来源：2026-12-29 会话附件 test-none.py-vllm0.36；逻辑未改，仅添加本注释块。
# 用法：先拉起 vllm OpenAI 兼容服务（本地地址），配置 GPU_COUNTS（1/2/4/8）等参数后运行
#       python3 <本脚本>；模型名动态取自服务 /v1/models；per-case detail log + summary csv
#       产出 logs/；数据与报告归档 mars-hpcc-data。
import os
import re
import signal
import subprocess
import threading
import time
from pathlib import Path

import requests


# ===================== 核心配置 =====================
VLLM_HOST = "127.0.0.1"
VLLM_PORT = "8000"
VLLM_SERVER = f"http://{VLLM_HOST}:{VLLM_PORT}"

GPU_COUNTS = "1"

CONCURRENCY_LIST = [1, 2, 3, 4, 8, 16, 32, 40, 64, 128]
TEST_CASES = [
    (3072, 1024, "3K1K"),
    (1024, 1024, "1K1K"),
    (256, 256, "256X256"),
]
BENCH_BASE_ARGS = [
    "--host", f"{VLLM_HOST}",
    "--port", f"{VLLM_PORT}",
    "--trust-remote-code",
    "--backend", "openai-chat",
    "--dataset-name", "random",
    "--endpoint", "/v1/chat/completions",
    "--ignore-eos",
]
LOG_DIR = Path("./logs")

# 单轮最大等待时间（秒）：
#   - 在此时限内一旦解析到完整的性能数据块，立即结束本轮（kill 残留进程）
#   - 超过此时限仍未拿到性能数据，强制终止进程组并标记 TIMEOUT，进入下一轮
MAX_WAIT_SEC = 600  # 10 分钟

# 超时后等待 vLLM 服务恢复健康的最长时间（秒）
HEALTH_WAIT_SEC = 90

# 拿到性能数据后，额外等待服务端清理的秒数（避免立刻下一轮撞上清理中的队列申请）
POST_SUCCESS_SLEEP_SEC = 2
# ====================================================


def check_dependencies():
    try:
        subprocess.run(["vllm", "--version"], check=True, capture_output=True)
    except FileNotFoundError:
        raise RuntimeError("未找到 vllm 命令！")
    try:
        import requests  # noqa: F401
    except ImportError:
        raise RuntimeError("未安装 requests：pip install requests")


def get_vllm_model() -> str:
    print(f"正在连接 vLLM 服务：{VLLM_SERVER}")
    try:
        resp = requests.get(f"{VLLM_SERVER}/v1/models", timeout=5)
        resp.raise_for_status()
        models = resp.json()
        model_id = models["data"][0]["id"]
        if not model_id:
            raise ValueError("未获取到有效模型信息")
        print(f"✅ 获取模型成功：{model_id}")
        return model_id
    except Exception as e:
        raise RuntimeError(f"连接vLLM服务失败：{str(e)}")


def wait_vllm_ready(timeout_sec: int = HEALTH_WAIT_SEC) -> bool:
    print(f"⏳ 等待 vLLM 服务恢复健康（最多 {timeout_sec}s）...")
    start = time.time()
    while time.time() - start < timeout_sec:
        try:
            r = requests.get(f"{VLLM_SERVER}/v1/models", timeout=5)
            if r.status_code == 200:
                print("✅ vLLM 服务已恢复")
                return True
        except Exception:
            pass
        time.sleep(5)
    print("⚠️ vLLM 服务在等待时间内未恢复，请检查服务端/驱动状态")
    return False


def parse_bench_metrics(output: str) -> dict:
    metrics = {}
    patterns = {
        "concurrency": r"Maximum request concurrency:\s+(\d+)",
        "output_token": r"Output token throughput \(tok/s\):\s+([\d.]+)",
        "peak_output_token": r"Peak output token throughput \(tok/s\):\s+([\d.]+)",
        "total_token": r"Total token throughput \(tok/s\):\s+([\d.]+)",
        "ttft": r"Mean TTFT \(ms\):\s+([\d.]+)",
        "tpot": r"Mean TPOT \(ms\):\s+([\d.]+)",
        "itl": r"Mean ITL \(ms\):\s+([\d.]+)",
    }
    for key, pattern in patterns.items():
        match = re.search(pattern, output)
        metrics[key] = match.group(1) if match else "0.0"
    return metrics


def _is_separator_line(line: str) -> bool:
    """判断是否为纯等号分隔线（Serving Benchmark Result 块的结束标志）"""
    stripped = line.strip()
    return len(stripped) >= 10 and set(stripped) == {"="}


def run_bench(
    model: str,
    concurrency: int,
    input_len: int,
    output_len: int,
    max_wait_sec: int = MAX_WAIT_SEC,
) -> tuple[str, str, bool]:
    """
    执行一次 vllm bench serve。
    实时监听 stdout：
      - 解析到完整的 Serving Benchmark Result 块 → 立即判定成功并结束本轮
      - 超过 max_wait_sec 仍未拿到性能数据 → 强制终止进程组，判定失败
    返回 (命令字符串, 执行输出, 是否成功拿到性能数据)
    """
    cmd = [
        "vllm", "bench", "serve",
        "--max-concurrency", str(concurrency),
        "--num-prompts", str(concurrency),
        "--random-input-len", str(input_len),
        "--random-output-len", str(output_len),
        "--model", model,
        "--tokenizer", model,
        *BENCH_BASE_ARGS,
    ]
    cmd_str = " ".join(cmd)
    print(f"执行命令：{cmd_str}")
    print(f"最大等待：{max_wait_sec}s（拿到性能数据立即结束本轮）")

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        bufsize=1,
        start_new_session=True,
    )

    output_lines: list[str] = []
    state = {"in_result_block": False, "result_complete": False}
    result_event = threading.Event()

    def reader():
        try:
            for line in proc.stdout:
                output_lines.append(line)
                if not state["in_result_block"]:
                    if "Serving Benchmark Result" in line:
                        state["in_result_block"] = True
                    continue
                # 已在结果块内，等待纯等号分隔线作为结束
                if _is_separator_line(line):
                    state["result_complete"] = True
                    result_event.set()
                    return
        except Exception:
            pass
        finally:
            # 进程退出（EOF）或异常时，也唤醒主线程
            result_event.set()

    reader_thread = threading.Thread(target=reader, daemon=True)
    reader_thread.start()

    start_time = time.time()
    result_event.wait(timeout=max_wait_sec)
    elapsed = time.time() - start_time

    success = state["result_complete"]
    if success:
        print(f"✅ 已解析到性能数据（耗时 {elapsed:.1f}s），主动结束本轮")
    else:
        print(f"⚠️ 超过 {max_wait_sec}s 未拿到性能数据（已等待 {elapsed:.1f}s），强制终止进程组")

    # 无论成功还是超时，都主动杀掉进程组：
    # - 成功时：bench 进程可能卡在收尾清理阶段（如驱动队列申请），杀掉避免阻塞下一轮
    # - 超时时：必须杀掉避免无限等待
    try:
        os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
    except ProcessLookupError:
        pass
    except Exception as e:
        print(f"⚠️ kill 进程组失败：{e}")

    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        pass
    reader_thread.join(timeout=5)

    bench_output = "".join(output_lines)

    if success:
        # 给服务端一点清理时间，避免立刻下一轮撞上收尾阶段的队列申请
        if POST_SUCCESS_SLEEP_SEC > 0:
            time.sleep(POST_SUCCESS_SLEEP_SEC)
        return cmd_str, bench_output, True
    else:
        bench_output += (
            f"\n\n[脚本强制终止] 超过 {max_wait_sec}s 未解析到完整的性能数据。\n"
        )
        wait_vllm_ready(HEALTH_WAIT_SEC)
        return cmd_str, bench_output, False


def clean_model_logs(model_name: str, gpu_count: int):
    cleaned = False
    patterns = [
        LOG_DIR / f"{model_name}_X{gpu_count}.log",
        LOG_DIR / f"{model_name}_*_X{gpu_count}.log",
    ]
    seen = set()
    for pattern in patterns:
        for log_file in LOG_DIR.glob(pattern.name):
            if log_file in seen:
                continue
            seen.add(log_file)
            if log_file.exists():
                log_file.unlink()
                print(f"🗑️  已清理旧日志：{log_file}")
                cleaned = True
    if not cleaned:
        print("📝 未检测到旧日志，将全新生成日志")


def main():
    # check_dependencies()
    LOG_DIR.mkdir(exist_ok=True)

    model_path = get_vllm_model()
    model_name = Path(model_path).name

    used_gpu_count = GPU_COUNTS
    clean_model_logs(model_name, used_gpu_count)

    summary_log = LOG_DIR / f"{model_name}_X{used_gpu_count}.log"

    for input_len, output_len, case_suffix in TEST_CASES:
        detail_log = LOG_DIR / f"{model_name}_{case_suffix}_X{used_gpu_count}.log"

        print(f"\n{'='*60}")
        print(f"开始测试：{case_suffix} | 输入={input_len} 输出={output_len} | GPU数={used_gpu_count}")
        print(f"详细日志：{detail_log}")
        print(f"汇总日志：{summary_log}")
        print(f"{'='*60}\n")

        with open(summary_log, "a", encoding="utf-8") as f:
            f.write(f"{'='*60}\n")
            f.write(f"测试条件：{case_suffix} | 输入={input_len} | 输出={output_len} | 部署GPU={used_gpu_count}张\n")
            f.write(f"{'='*60}\n")
            f.write("并发数,Output Token,Peak Output Token,Total Token,TTFT,TPOT,ITL\n")

        for concurrency in CONCURRENCY_LIST:
            print(f"\n▶ 测试并发数：{concurrency}")
            try:
                cmd_str, bench_output, ok = run_bench(
                    model_path, concurrency, input_len, output_len, max_wait_sec=MAX_WAIT_SEC
                )

                with open(detail_log, "a", encoding="utf-8") as f:
                    f.write(f"{'='*50} 并发数={concurrency} {'='*50}\n")
                    f.write(f"执行命令：{cmd_str}\n")
                    f.write(f"最大等待：{MAX_WAIT_SEC}s\n")
                    f.write(f"状态：{'SUCCESS' if ok else 'TIMEOUT'}\n\n")
                    f.write(bench_output)
                    f.write("\n\n")

                if not ok:
                    with open(summary_log, "a", encoding="utf-8") as f:
                        f.write(f"TIMEOUT({MAX_WAIT_SEC}s),TIMEOUT,TIMEOUT,TIMEOUT,TIMEOUT,TIMEOUT,TIMEOUT\n")
                    print(f"❌ 并发数 {concurrency} 未拿到性能数据，跳过")
                    continue

                metrics = parse_bench_metrics(bench_output)
                line = (
                    f"{metrics['concurrency']},{metrics['output_token']},{metrics['peak_output_token']},"
                    f"{metrics['total_token']},{metrics['ttft']},{metrics['tpot']},{metrics['itl']}\n"
                )

                with open(summary_log, "a", encoding="utf-8") as f:
                    f.write(line)

                print(f"\n📊 并发数 {concurrency} 性能测试结果：")
                print(f"├─ 并发数：{metrics['concurrency']}")
                print(f"├─ Output Token (tok/s)：{metrics['output_token']}")
                print(f"├─ Peak Output Token (tok/s)：{metrics['peak_output_token']}")
                print(f"├─ Total Token (tok/s)：{metrics['total_token']}")
                print(f"├─ TTFT (ms)：{metrics['ttft']}")
                print(f"├─ TPOT (ms)：{metrics['tpot']}")
                print(f"└─ ITL (ms)：{metrics['itl']}")

                print(f"\n✅ 并发数 {concurrency} 测试完成")
            except Exception as e:
                print(f"❌ 并发数 {concurrency} 测试失败：{str(e)}")
                with open(detail_log, "a", encoding="utf-8") as f:
                    f.write(f"{'='*50} 并发数={concurrency} FAILED {'='*50}\n")
                    f.write(f"{str(e)}\n\n")
                continue

    print(f"\n{'='*60}")
    print("🎉 所有测试任务执行完成！")
    print(f"日志文件均保存在：{LOG_DIR.resolve()}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()