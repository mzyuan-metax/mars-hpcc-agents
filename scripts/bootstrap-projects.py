#!/usr/bin/env python3
"""bootstrap-projects.py —— 为每个已发布 mars 仓库建组织 Project（幂等）。

结构：Projects v2 仅组织级 → 每仓库一个组织 Project（以仓库名命名）。
[2027-01-02 机制迁移] 跟踪内容（版本状态/已知问题/待执行计划）已迁至各仓
Project Draft item（原 222 条跟踪 issue 已关闭）；issue 仅 bug/特性。
本脚本原「挂 3 跟踪 issue」步骤已被 Draft item 取代（下方仅挂 open 跟踪
issue=事实 no-op，不再回挂已关闭的跟踪 issue）；项目创建（createProjectV2）
对新仓仍有效。token 经 git credential fill 读取。
"""
import json, subprocess, sys, urllib.request, urllib.error

ORG = "mzyuan-metax"
TITLES = ["版本状态", "已知问题", "待执行计划"]

def get_token():
    out = subprocess.run(["git", "credential", "fill"],
                         input="protocol=https\nhost=github.com\n\n",
                         capture_output=True, text=True).stdout
    for line in out.splitlines():
        if line.startswith("password="):
            return line[9:].strip()
    sys.exit("ERROR: token not found")

TOKEN = get_token()
HDRS = {"Authorization": f"token {TOKEN}", "Content-Type": "application/json",
        "User-Agent": "mars-hpcc-projects-bootstrap"}
GQL_HDRS = {"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json",
            "User-Agent": "mars-hpcc-projects-bootstrap"}

def rest(method, path, data=None):
    url = f"https://api.github.com/{path.lstrip('/')}"
    body = json.dumps(data).encode() if data is not None else None
    req = urllib.request.Request(url, data=body, headers=HDRS, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try: return e.code, json.load(e)
        except Exception: return e.code, {"message": str(e)}
    except Exception as e:
        return 0, {"message": str(e)}

def gql(query, variables=None):
    body = json.dumps({"query": query, "variables": variables or {}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body,
                                 headers=GQL_HDRS, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"GraphQL {e.code}: {e.read()[:300]!r}")
    if "errors" in d:
        raise RuntimeError(f"GraphQL errors: {json.dumps(d['errors'])[:400]}")
    return d["data"]

REPOS = [
 "pytorch-mars","vLLM-mars","vllm-omni-mars","sglang-mars","sglang-omni-mars",
 "llama.cpp-mars","deep-ep-mars","lmcache-mars","mooncake-mars",
 "torchvision-mars","torchaudio-mars","apex-mars","pynvml-mars","ggml-mars",
 "flash-attention-mars","flash-attn-3-mars","flash-prefill-mars","flash-mla-mars",
 "flash-moba-mars","flash-kda-mars","flash-linear-attention-mars","qwen-sparse-attn-mars",
 "mamba-ssm-mars","block-sparse-attn-mars","causal-conv1d-mars",
 "fast-hadamard-transform-mars","spconv-mars","torchcodec-mars","xformers-mars",
 "flashinfer-mars","hstu-attn-mars","deep-gemm-mars","hcoplib","flagtree-mars",
 "tilelang-mars","tileops-mars","tvm-mars","triton-mars",
]

Q_ORG_PROJECTS = """query($login:String!){organization(login:$login){
  projectsV2(first:100){nodes{id title}}}}"""
Q_ITEMS = """query($id:ID!){node(id:$id){...on ProjectV2{
  items(first:100){nodes{content{...on Issue{number}}}}}}}"""
M_ADD_ITEM = """mutation($input:AddProjectV2ItemByIdInput!){
  addProjectV2ItemById(input:$input){item{id}}}"""

def main():
    # 现有组织项目
    d = gql(Q_ORG_PROJECTS, {"login": ORG})
    existing = {n["title"]: n["id"] for n in d["organization"]["projectsV2"]["nodes"]}
    print(f"组织现有项目 {len(existing)} 个")
    org_id = gql('query{organization(login:"mzyuan-metax"){id}}')["organization"]["id"]
    M_CREATE = """mutation($input:CreateProjectV2Input!){
      createProjectV2(input:$input){projectV2{id title}}}"""

    made, items_added, skipped, failed = 0, 0, 0, []
    for repo in REPOS:
        try:
            # 1) 项目（幂等：按标题）
            if repo in existing:
                pid = existing[repo]
                skipped += 1
            else:
                try:
                    r = gql(M_CREATE, {"input": {"ownerId": org_id, "title": repo}})
                    pid = r["createProjectV2"]["projectV2"]["id"]
                except Exception as e:
                    failed.append((repo, f"create project: {str(e)[:150]}"))
                    continue
                existing[repo] = pid
                made += 1
            # 2) 该仓库跟踪 issue（title -> node_id/number）
            # [2027-01-02] 跟踪 issue 已迁 Draft item（原 222 条已关闭）——只挂
            # open 跟踪 issue（事实 no-op）；不回挂已关闭的跟踪 issue。
            st, issues = rest("GET", f"repos/{ORG}/{repo}/issues?state=open&per_page=100")
            if st != 200:
                failed.append((repo, f"issues {st}: {issues.get('message','')}"))
                continue
            tmap = {}
            for i in issues:
                if "pull_request" in i or i["title"] not in TITLES:
                    continue
                tmap[i["title"]] = (i["node_id"], i["number"])
            # 3) 已有 item（防重复）
            have = set()
            try:
                it = gql(Q_ITEMS, {"id": pid})
                nodes = it["node"]["items"]["nodes"]
                have = {n["content"]["number"] for n in nodes if n.get("content")}
            except Exception:
                pass
            # 4) 补缺
            for title in TITLES:
                if title not in tmap:
                    continue
                nid, num = tmap[title]
                if num in have:
                    continue
                gql(M_ADD_ITEM, {"input": {"projectId": pid, "contentId": nid}})
                items_added += 1
            print(f"[{repo}] ok", flush=True)
        except Exception as e:
            failed.append((repo, str(e)[:200]))
            print(f"[{repo}] FAIL {e}", flush=True)

    print(f"\n==== 汇总：新建项目 {made} | 已有项目跳过 {skipped} | 新挂 item {items_added} | 失败 {len(failed)} ====")
    for r, m in failed:
        print(f"FAIL {r}: {m}")

if __name__ == "__main__":
    main()
