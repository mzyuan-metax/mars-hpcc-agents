#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
acr-migrate —— 阿里云服务器 Docker 镜像迁移 CLI

子命令：
  config                     交互式初始化配置（SSH / ACR / 私有仓库凭据）
  test-conn                  测试 SSH 连接、Docker 可用性、仓库登录（不迁移）
  migrate  <源镜像> <目标镜像>  迁移单个镜像（pull -> tag -> push -> 清理 -> 写日志）
  batch   --list <映射文件>   批量迁移（内部仍逐镜像执行，每个之间清理）
  dry-run  <源镜像> <目标镜像>  只打印命令序列，不执行

约束（来自业务规则）：
  - 服务器存储仅约 45GB，每次只迁移一个镜像；
  - 每个镜像迁移完成后删除本地镜像以释放空间；
  - 每步结果写入 /root/works.log（时间/源链接/推送链接/状态）。

依赖：paramiko（pip install paramiko）
"""

import argparse
import getpass
import json
import os
import sys
from datetime import datetime

try:
    import paramiko
except ImportError:
    print("[ERROR] 缺少 paramiko 库，请先执行: pip install paramiko")
    sys.exit(1)


def _to_win_path(p):
    """把 Git Bash 风格的 POSIX 路径（/c/Users/...）转为 Windows 路径（C:\\Users\\...）"""
    if os.name == "nt" and p.startswith("/") and len(p) > 2 and p[2] == "/":
        drive = p[1]
        rest = p[2:]
        p = f"{drive}:{rest}"
    return p


SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = _to_win_path(SKILL_DIR)
DEFAULT_CONFIG = os.path.join(SKILL_DIR, "config.json")
WORK_LOG = "/root/works.log"


def log(msg, level="INFO"):
    tag = {"INFO": "[*]", "OK": "[+]", "WARN": "[!]", "ERR": "[-]"}.get(level, "[*]")
    print(f"{tag} {msg}", flush=True)


def _ts():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ---------------------------------------------------------------- 配置

def load_config(path):
    if not os.path.exists(path):
        log(f"配置文件不存在: {path}", "ERR")
        log("请先运行: acr-migrate config", "WARN")
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_config(path, cfg):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    log(f"配置已写入: {path}", "OK")


def _ask(prompt, default=None, secret=False):
    if secret:
        val = getpass.getpass(f"  {prompt}: ").strip()
        return val if val else default
    val = input(f"  {prompt}" + (f" [{default}]" if default else "") + ": ").strip()
    return val if val else default


def cmd_config(args):
    path = args.config or DEFAULT_CONFIG
    log("=== 交互式初始化配置 ===", "OK")
    if os.path.exists(path):
        log(f"已存在 {path}，将覆盖。Ctrl+C 取消。", "WARN")

    server = {}
    log("--- 1. 阿里云云服务器 ---")
    server["host"] = _ask("公网 IP")
    server["port"] = int(_ask("SSH 端口", "22") or "22")
    server["username"] = _ask("SSH 用户", "root") or "root"
    server["password"] = _ask("SSH 密码", secret=True)
    server["key_file"] = _ask("私钥路径(可选，留空用密码)", "") or ""
    server["timeout"] = 30

    acr = {}
    log("--- 2. 阿里云镜像仓库 ACR ---")
    acr["registry_public"] = _ask("公网地址", "registry.cn-shanghai.aliyuncs.com")
    acr["registry_vpc"] = _ask("内网地址", "registry-vpc.cn-shanghai.aliyuncs.com")
    acr["namespace"] = _ask("命名空间", "insi-tech")
    acr["username"] = _ask("账户")
    acr["password"] = _ask("密码", secret=True)

    priv = {}
    log("--- 3. 私有仓库(源) ---")
    priv["registry"] = _ask("私有仓库地址(不带 https://)", "pub-registry1.metax-tech.com")
    priv["username"] = _ask("账户")
    priv["password"] = _ask("密码", secret=True)

    cfg = {"server": server, "acr": acr, "private": priv}
    save_config(path, cfg)
    log("初始化完成。用 'acr-migrate test-conn' 测试。", "OK")


# ---------------------------------------------------------------- SSH / Docker

def build_ssh_client(cfg):
    host = cfg.get("host")
    port = cfg.get("port", 22)
    user = cfg.get("username")
    password = cfg.get("password")
    key_file = cfg.get("key_file")

    if not host or not user:
        log("配置缺少 host 或 username", "ERR")
        sys.exit(1)

    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    try:
        if key_file and os.path.exists(key_file):
            log(f"使用密钥登录 {user}@{host}:{port}")
            client.connect(host, port=port, username=user, key_filename=key_file,
                           timeout=cfg.get("timeout", 30), look_for_keys=False)
        elif password:
            log(f"使用密码登录 {user}@{host}:{port}")
            client.connect(host, port=port, username=user, password=password,
                           timeout=cfg.get("timeout", 30), look_for_keys=False)
        else:
            log("配置缺少 password 或 key_file", "ERR")
            sys.exit(1)
    except Exception as e:
        log(f"SSH 连接失败: {e}", "ERR")
        sys.exit(1)
    return client


def run_remote(client, command, check=True, timeout=None, echo=True):
    """在远端执行命令，返回 (exit_code, stdout, stderr)"""
    if echo:
        log(f">>> {command}")
    try:
        _, stdout, stderr = client.exec_command(command, timeout=timeout, get_pty=False)
        out = stdout.read().decode("utf-8", errors="replace")
        err = stderr.read().decode("utf-8", errors="replace")
        code = stdout.channel.recv_exit_status()
        if echo:
            for line in (out + err).strip().splitlines():
                log(f"    {line}")
        if check and code != 0:
            raise RuntimeError(f"远端命令失败 (exit {code}): {command}")
        return code, out, err
    except RuntimeError:
        raise
    except Exception as e:
        log(f"命令执行异常: {e}", "ERR")
        if check:
            raise
        return -1, "", str(e)


def shell_quote(s):
    """安全引用 shell 字符串（防特殊字符破坏命令）"""
    return "'" + s.replace("'", "'\\''") + "'"


def write_works_log(client, source, target, status, extra=""):
    """写入 /root/works.log"""
    line = f"[{_ts()}] source={source} target={target} status={status}"
    if extra:
        line += f" ({extra})"
    cmd = f"echo {shell_quote(line)} >> {WORK_LOG}"
    run_remote(client, cmd, check=False, echo=False)


def docker_login(client, registry, username, password):
    """用 --password-stdin 登录某个 registry"""
    if not username or not password:
        log(f"缺少 {registry} 的登录凭据", "ERR")
        return False
    cmd = f"printf %s {shell_quote(password)} | docker login --username {shell_quote(username)} --password-stdin {registry}"
    code, out, err = run_remote(client, cmd, check=False)
    ok = code == 0 and ("Login Succeeded" in out + err)
    log(f"{'登录成功' if ok else '登录失败'}: {registry}", "OK" if ok else "ERR")
    return ok


def check_docker(client):
    code, out, _ = run_remote(client, "docker version --format '{{.Server.Version}}'", check=False, echo=False)
    if code != 0:
        log("远端 Docker 不可用", "ERR")
        return False
    log(f"远端 Docker 版本: {out.strip()}", "OK")
    return True


def docker_cleanup(client):
    """删除所有本地镜像，释放存储空间"""
    log("清理本地所有镜像以释放空间 ...")
    code, out, _ = run_remote(client, "docker images -q", check=False, echo=False)
    ids = [x for x in out.strip().splitlines() if x]
    if not ids:
        log("无镜像需要清理", "INFO")
        return True
    id_list = " ".join(ids)
    run_remote(client, f"docker rmi -f {id_list}", check=False)
    run_remote(client, "docker image prune -f", check=False, echo=False)
    log("清理完成", "OK")
    return True


# ---------------------------------------------------------------- 迁移

def migrate_one(client, source, target, dry=False):
    """
    迁移单个镜像：pull -> tag -> push -> 清理 -> 日志
    返回 True/False
    """
    status = "失败"

    if dry:
        log(f"[DRY-RUN] docker pull {source}")
        log(f"[DRY-RUN] docker tag {source} {target}")
        log(f"[DRY-RUN] docker push {target}")
        log(f"[DRY-RUN] 清理镜像")
        log(f"[DRY-RUN] 写日志 {WORK_LOG}")
        return True

    try:
        log(f"拉取源镜像 {source} ...")
        run_remote(client, f"docker pull {source}", timeout=3600)

        log(f"打标签 {target} ...")
        run_remote(client, f"docker tag {source} {target}")

        log(f"推送 {target} ...")
        run_remote(client, f"docker push {target}", timeout=3600)

        status = "成功"
        log(f"迁移成功: {target}", "OK")
        return True
    except Exception as e:
        log(f"迁移失败: {e}", "ERR")
        return False
    finally:
        try:
            write_works_log(client, source, target, status)
        except Exception as e:
            log(f"写日志失败: {e}", "WARN")
        try:
            docker_cleanup(client)
        except Exception as e:
            log(f"清理失败: {e}", "WARN")


def _ensure_logins(client, acr, priv, source):
    """按需登录 ACR 与源私有仓库"""
    for reg in [acr.get("registry_vpc"), acr.get("registry_public")]:
        if reg and docker_login(client, reg, acr.get("username"), acr.get("password")):
            break
    priv_reg = priv.get("registry", "")
    if priv_reg and priv_reg in source:
        docker_login(client, priv_reg, priv.get("username"), priv.get("password"))


def cmd_migrate(args):
    cfg = load_config(args.config or DEFAULT_CONFIG)
    server = cfg.get("server", {})
    acr = cfg.get("acr", {})
    priv = cfg.get("private", {})
    source = args.source
    target = args.target

    if args.dry_run:
        log("=== DRY-RUN 模式，仅打印命令 ===", "WARN")
        log(f"源镜像:   {source}")
        log(f"目标镜像: {target}")
        migrate_one(None, source, target, dry=True)
        return

    client = build_ssh_client(server)
    try:
        if not check_docker(client):
            sys.exit(1)
        _ensure_logins(client, acr, priv, source)
        docker_cleanup(client)
        ok = migrate_one(client, source, target)
        if ok:
            public_reg = acr.get("registry_public", "")
            ns = acr.get("namespace", "")
            log(f"=== 公网链接: {public_reg}/{ns}/{target.split('/')[-1]} ===", "OK")
    finally:
        client.close()
        log("SSH 连接已关闭")


def cmd_batch(args):
    cfg = load_config(args.config or DEFAULT_CONFIG)
    server = cfg.get("server", {})
    acr = cfg.get("acr", {})
    priv = cfg.get("private", {})

    with open(args.list, "r", encoding="utf-8") as f:
        tasks = json.load(f)

    client = build_ssh_client(server)
    try:
        check_docker(client)
        success = 0
        failed = 0
        for i, t in enumerate(tasks, 1):
            src = t.get("source")
            dst = t.get("target")
            if not src or not dst:
                log(f"任务 {i} 缺少 source/target，跳过", "WARN")
                continue
            log(f"[{i}/{len(tasks)}] {src} -> {dst}")
            _ensure_logins(client, acr, priv, src)
            docker_cleanup(client)
            if migrate_one(client, src, dst):
                success += 1
            else:
                failed += 1
        log(f"=== 汇总: 成功 {success} / 失败 {failed} / 共 {len(tasks)} ===",
            "OK" if failed == 0 else "WARN")
    finally:
        client.close()
        log("SSH 连接已关闭")


def cmd_test_conn(args):
    cfg = load_config(args.config or DEFAULT_CONFIG)
    server = cfg.get("server", {})
    acr = cfg.get("acr", {})
    priv = cfg.get("private", {})

    client = build_ssh_client(server)
    try:
        log("测试 Docker ...")
        if not check_docker(client):
            sys.exit(1)
        log("测试 ACR 登录 ...")
        for reg in [acr.get("registry_vpc"), acr.get("registry_public")]:
            if reg:
                docker_login(client, reg, acr.get("username"), acr.get("password"))
                break
        log("测试私有仓库登录 ...")
        priv_reg = priv.get("registry", "")
        if priv_reg:
            docker_login(client, priv_reg, priv.get("username"), priv.get("password"))
        log("=== 连接测试完成 ===", "OK")
    finally:
        client.close()


# ---------------------------------------------------------------- 入口

def main():
    p = argparse.ArgumentParser(prog="acr-migrate",
                                description="阿里云服务器 Docker 镜像迁移 CLI")
    p.add_argument("--config", help="配置文件路径（默认 skill 目录下 config.json）")

    sub = p.add_subparsers(dest="cmd")

    sub.add_parser("config", help="交互式初始化配置")

    sp = sub.add_parser("test-conn", help="测试 SSH/Docker/仓库登录")
    sp.set_defaults(func=cmd_test_conn)

    mp = sub.add_parser("migrate", help="迁移单个镜像")
    mp.add_argument("source", help="源镜像地址")
    mp.add_argument("target", help="目标镜像地址（阿里云 ACR）")
    mp.add_argument("--dry-run", action="store_true", help="只打印命令不执行")
    mp.set_defaults(func=cmd_migrate)

    bp = sub.add_parser("batch", help="批量迁移")
    bp.add_argument("--list", required=True, help="映射文件 JSON")
    bp.set_defaults(func=cmd_batch)

    args = p.parse_args()
    if not args.cmd:
        p.print_help()
        return

    if args.cmd == "config":
        cmd_config(args)
        return

    args.func(args)


if __name__ == "__main__":
    main()
