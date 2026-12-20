#!/usr/bin/env python3
"""remote_run.py —— 离线真卡机 paramiko SSH 运行器（在【本地机】跑）。

凭据走环境变量（勿写死进仓库文件）：
    RH=host  RU=user  RP=password      # 默认指向已知离线真卡机
依赖 paramiko（本环境：PYTHONPATH=/home/yuanmingzhuo/dsh-space/pylibs）。

用法：
    remote_run.py --setup-key                 # 把本地公钥追加到离线机 authorized_keys（免密，一次）
    remote_run.py --cmd 'ht-smi | tail -22'   # 跑命令并打印输出
    remote_run.py --cmd 'ls ~/fa-offline' --timeout 60
    remote_run.py --put LOCAL_FILE REMOTE_PATH # 上传单个文件
    remote_run.py --put-file script.sh ~/x.sh --run ~/x.sh   # 上传并执行

大文件传输请用 rsync/scp（配 $SSHOPT="-F /dev/null ..."），本脚本走 SFTP 适合中小文件/命令。
"""
import os, sys, argparse

try:
    import paramiko
except ImportError:
    sys.exit("需要 paramiko：PYTHONPATH=/home/yuanmingzhuo/dsh-space/pylibs python3 remote_run.py ...")

RH = os.environ.get("RH", "<真机IP>")
RU = os.environ.get("RU", "test")
RP = os.environ.get("RP", "<离线机密码>")   # 本地技能默认值；共享/外发前请移除或轮换


def conn():
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(RH, username=RU, password=RP, timeout=25, look_for_keys=False, allow_agent=False)
    return c


def run(c, cmd, t=120):
    _, o, e = c.exec_command(cmd, timeout=t)
    return o.read().decode(errors="replace"), e.read().decode(errors="replace")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cmd", help="在离线机执行命令并打印输出")
    ap.add_argument("--setup-key", action="store_true", help="追加本地公钥到离线机 authorized_keys")
    ap.add_argument("--put", nargs=2, metavar=("LOCAL", "REMOTE"), help="SFTP 上传文件")
    ap.add_argument("--timeout", type=int, default=120)
    a = ap.parse_args()

    c = conn()
    try:
        if a.setup_key:
            pub = open(os.path.expanduser("~/.ssh/id_ed25519.pub")).read().strip()
            run(c, "mkdir -p ~/.ssh && chmod 700 ~/.ssh && touch ~/.ssh/authorized_keys")
            run(c, f"grep -qxF \"{pub}\" ~/.ssh/authorized_keys 2>/dev/null || printf '%s\\n' \"{pub}\" >> ~/.ssh/authorized_keys")
            run(c, "chmod 600 ~/.ssh/authorized_keys")
            n = run(c, f"grep -cF '{pub.split()[1][:16]}' ~/.ssh/authorized_keys")[0].strip()
            print("公钥已就位（匹配数 %s）。之后用 rsync/scp 配 %s" % (n, "$SSHOPT"))
        elif a.put:
            sftp = c.open_sftp(); sftp.put(a.put[0], a.put[1]); sftp.close()
            print("put %s -> %s:%s" % (a.put[0], RU, a.put[1]))
        elif a.cmd:
            out, err = run(c, a.cmd, a.timeout)
            sys.stdout.write(out)
            if err.strip():
                sys.stderr.write("[stderr] " + err + "\n")
        else:
            ap.print_help()
    finally:
        c.close()


if __name__ == "__main__":
    main()