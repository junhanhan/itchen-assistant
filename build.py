#!/usr/bin/env python3
"""
厨房助手 · 构建脚本
用法:  python3 build.py
效果:  把菜谱数据嵌入 index.html，双击即可使用
依赖:  git, python3 (标准库)
"""
import json, re, subprocess, sys, hashlib
from pathlib import Path
from datetime import datetime, timezone

# ── 配置 ──────────────────────────────────────────────────────────────
REPO_URL   = "https://github.com/Anduin2017/HowToCook.git"
REPO_DIR   = Path("HowToCook")
JSON_FILE  = Path("recipes.json")
HTML_FILE  = Path("index.html")
DISHES_DIR = REPO_DIR / "dishes"

CATEGORY_MAP = {
    "breakfast":"早餐","meat_dish":"肉类","vegetable_dish":"素菜",
    "soup":"汤类","staple":"主食","drink":"饮品","dessert":"甜品",
    "aquatic":"水产","condiment":"调料","semi-finished":"半成品",
    "sauce":"酱料","hot_dish":"热菜","cold_dish":"冷菜",
    "snack":"小吃","homemade":"家常",
}

# ── 工具函数 ──────────────────────────────────────────────────────────
def run_git(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or "git 命令失败")

def make_id(path):
    return hashlib.md5(str(path).encode()).hexdigest()[:8]

def strip_md(text):
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'\*(.+?)\*',     r'\1', text)
    text = re.sub(r'`(.+?)`',       r'\1', text)
    text = re.sub(r'\[(.+?)\]\(.+?\)', r'\1', text)
    text = re.sub(r'<!--.*?-->',    '', text, flags=re.DOTALL)
    return text.strip()

def extract_duration(text):
    total = 0
    for v in re.findall(r'(\d+(?:\.\d+)?)\s*(?:小时|h)', text): total += int(float(v)*3600)
    for v in re.findall(r'(\d+(?:\.\d+)?)\s*分钟', text): total += int(float(v)*60)
    for v in re.findall(r'(\d+)\s*秒', text): total += int(v)
    if not total:
        for lo, hi in re.findall(r'(\d+)\s*[-~～]\s*(\d+)\s*分钟', text):
            total = (int(lo)+int(hi))//2*60; break
    return total

def extract_heat(text):
    for kw in ["大火","中大火","中火","中小火","小火","微火","关火"]:
        if kw in text: return kw
    return ""

def fmt_time(secs):
    if secs <= 0: return "时间不定"
    m = secs // 60
    if m < 60: return f"约{m}分钟"
    h, r = divmod(m, 60)
    return f"约{h}小时{r}分钟" if r else f"约{h}小时"

def parse_table_row(line):
    return [c.strip() for c in line.strip().strip('|').split('|') if c.strip()]

# ── 拉取仓库 ──────────────────────────────────────────────────────────
def sync_repo():
    if REPO_DIR.exists():
        print("  已有仓库，更新中…", end=" ", flush=True)
        run_git(["git", "-C", str(REPO_DIR), "pull", "--ff-only"])
        print("完成")
    else:
        print("  克隆 HowToCook 仓库（约 50MB）…", flush=True)
        run_git(["git", "clone", "--depth=1", REPO_URL, str(REPO_DIR)])
        print("  克隆完成")

# ── 解析单个菜谱 ──────────────────────────────────────────────────────
TOOL_KEYWORDS = {"锅","铲","刀","板","碗","盆","勺","杯","机","器","模","夹","筷","烤","蒸","压","搅","刨"}

def is_tool(name):
    return any(k in name for k in TOOL_KEYWORDS)

def parse_recipe(md_path, category):
    try:
        text = md_path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return None

    lines = text.split("\n")

    # 标题
    title = md_path.stem
    for line in lines:
        m = re.match(r'^#\s+(.+)', line)
        if m: title = strip_md(m.group(1)).strip(); break

    # 分节
    sections, cur = {}, "__head__"
    for line in lines:
        m = re.match(r'^##\s+(.+)', line)
        if m: cur = m.group(1).strip(); sections.setdefault(cur, [])
        else: sections.setdefault(cur, []).append(line)

    def find_sec(*kws):
        for key in sections:
            if any(k in key for k in kws): return sections[key]
        return []

    ing_lines  = find_sec("原料","食材","材料","工具","必备")
    step_lines = find_sec("操作","步骤","做法","制作","流程")
    note_lines = find_sec("注意","提示","技巧","小贴士","附加","备注","Tips","tips")

    # 食材
    ingredients, tools, skip_names = [], [], {'名称','食材','材料','工具','用量','数量','备注','说明','原料'}
    in_table_body = False
    for line in ing_lines:
        line = line.rstrip()
        if not line: continue
        if '|' in line:
            if re.match(r'^\s*\|[\s\-:]+\|', line):
                in_table_body = True; continue
            cells = parse_table_row(line)
            if not cells: continue
            name   = strip_md(cells[0])
            amount = strip_md(cells[1]) if len(cells) > 1 else ""
            note   = strip_md(cells[2]) if len(cells) > 2 else ""
            if name and name not in skip_names:
                (tools if is_tool(name) else ingredients).append(
                    name if is_tool(name) else {"name":name,"amount":amount,"note":note})
            continue
        in_table_body = False
        m = re.match(r'^[-*+]\s+(.+)', line)
        if not m: continue
        raw = strip_md(m.group(1))
        pm = re.match(r'^(.+?)（(.+?)）', raw)
        am = re.match(r'^(.+?)\s+(\d[\d½¼¾.]*[^\s,，]*|适量|少许|若干|少量|一些|半个|一把)', raw)
        if pm:   name, amount = pm.group(1).strip(), pm.group(2).strip()
        elif am: name, amount = am.group(1).strip(), am.group(2).strip()
        else:    name, amount = raw, ""
        if name:
            (tools if is_tool(name) else ingredients).append(
                name if is_tool(name) else {"name":name,"amount":amount,"note":""})

    # tools 可能混入了 dict，统一为字符串
    tools = [t if isinstance(t, str) else t.get("name","") for t in tools]

    # 步骤
    steps, step_num = [], 0
    for line in step_lines:
        line = line.rstrip()
        m = re.match(r'^\d+[.)]\s+(.+)', line) or re.match(r'^[-*+]\s+(.+)', line)
        if not m: continue
        raw = strip_md(m.group(1))
        if len(raw) < 4: continue
        step_num += 1
        nm = re.match(r'^([^\s，。：:]{2,6})', raw)
        steps.append({
            "num": step_num, "name": nm.group(1) if nm else f"步骤{step_num}",
            "desc": raw, "duration": extract_duration(raw), "heat": extract_heat(raw),
        })

    if not steps: return None

    # 提示
    tips = []
    for line in note_lines:
        m = re.match(r'^[-*+>]\s+(.+)', line)
        if m:
            t = strip_md(m.group(1)).strip()
            if t and len(t) > 3: tips.append(t)

    # 难度
    difficulty = "未知"
    for line in lines:
        if re.match(r'^>', line):
            meta = line.lstrip('>').strip()
            for d in ["简单","容易","中等","困难","复杂"]:
                if d in meta: difficulty = "简单" if d=="容易" else d; break

    return {
        "id": make_id(md_path), "title": title, "category": category,
        "difficulty": difficulty, "totalTime": fmt_time(sum(s["duration"] for s in steps)),
        "tags": [], "servings": 2,
        "ingredients": ingredients[:30], "tools": list(dict.fromkeys(tools))[:8],
        "steps": steps[:25], "tips": tips[:5],
        "source": str(md_path.relative_to(REPO_DIR)),
    }

# ── 遍历 ──────────────────────────────────────────────────────────────
def collect_recipes():
    if not DISHES_DIR.exists():
        print(f"  ❌ 未找到 {DISHES_DIR}"); return []
    recipes, skipped = [], 0
    for md_file in sorted(DISHES_DIR.rglob("*.md")):
        parts = md_file.relative_to(DISHES_DIR).parts
        cat = CATEGORY_MAP.get(parts[0].lower() if len(parts)>1 else "other", "其他")
        r = parse_recipe(md_file, cat)
        if r: recipes.append(r)
        else:  skipped += 1
    print(f"  解析成功: {len(recipes)} 道  跳过(无步骤): {skipped}")
    return recipes

# ── 写输出 ────────────────────────────────────────────────────────────
def write_output(recipes):
    cats = sorted(set(r["category"] for r in recipes))
    payload = {
        "version": "1.0",
        "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total": len(recipes), "categories": cats, "recipes": recipes,
    }
    data_json = json.dumps(payload, ensure_ascii=False, separators=(',', ':'))

    # 1. 写独立 JSON
    JSON_FILE.write_text(data_json, encoding="utf-8")
    print(f"  ✅ recipes.json ({JSON_FILE.stat().st_size//1024} KB)")

    # 2. 嵌入 index.html
    if not HTML_FILE.exists():
        print(f"  ⚠️  未找到 {HTML_FILE}，跳过嵌入"); return

    html = HTML_FILE.read_text(encoding="utf-8")
    TAG = '<script type="application/json" id="RECIPE_DB">'
    END = '</script>'
    if TAG not in html:
        print(f"  ⚠️  index.html 缺少数据标签，跳过嵌入"); return

    # 把 </ 转为 <\/ 防止浏览器截断脚本
    # 注意：需要先转义反斜杠，避免 Windows 路径问题
    safe = data_json.replace('\\', '\\\\').replace('</', '<\\/')

    pat = re.compile(re.escape(TAG) + r'.*?' + re.escape(END), re.DOTALL)
    new_html = pat.sub(TAG + safe + END, html, count=1)

    HTML_FILE.write_text(new_html, encoding="utf-8")
    print(f"  ✅ 数据已嵌入 index.html ({HTML_FILE.stat().st_size//1024} KB)")

# ── 自检 ──────────────────────────────────────────────────────────────
def verify():
    html = HTML_FILE.read_text(encoding="utf-8")
    m = re.search(
        r'<script type="application/json" id="RECIPE_DB">(.*?)</script>',
        html, re.DOTALL)
    if not m or not m.group(1).strip():
        print("  ❌ 自检失败：标签为空"); return
    try:
        d = json.loads(m.group(1))
        print(f"  ✅ 自检通过：{d['total']} 道菜，{len(d['categories'])} 分类")
    except json.JSONDecodeError as e:
        print(f"  ❌ 自检失败：{e}")

# ── 主流程 ────────────────────────────────────────────────────────────
def main():
    print("="*52)
    print("  厨房助手 · 构建脚本")
    print("="*52)

    try:
        subprocess.run(["git","--version"], check=True, capture_output=True)
    except FileNotFoundError:
        print("❌ 请先安装 git：https://git-scm.com/downloads"); sys.exit(1)

    print("\n[1/4] 同步仓库…")
    sync_repo()

    print("\n[2/4] 解析菜谱…")
    recipes = collect_recipes()
    if not recipes:
        print("❌ 无菜谱，终止"); sys.exit(1)

    print("\n[3/4] 写入数据…")
    write_output(recipes)

    print("\n[4/4] 自检…")
    verify()

    print("\n✅ 完成！直接双击 index.html 即可使用\n")

if __name__ == "__main__":
    main()
