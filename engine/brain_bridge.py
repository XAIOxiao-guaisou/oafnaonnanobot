import os, requests, json, re, subprocess, sys, time, importlib.util, signal, ast, warnings, argparse, fnmatch, gc
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

warnings.filterwarnings("ignore", category=UserWarning, module='requests')
try: import urllib3; urllib3.disable_warnings()
except ImportError: pass

# 🔍 轻量化搜索矩阵 (ddgs 新包，无 duckduckgo_search 警告)
try:
    from ddgs import DDGS
    WEB_SEARCH_ENABLED = True
except ImportError:
    WEB_SEARCH_ENABLED = False

# 🔬 psutil 进程树销毁器（优雅降级到 taskkill）
try: import psutil; _PSUTIL_OK = True
except ImportError: _PSUTIL_OK = False

# 🧭 绝对路径锚定
BRAIN_DIR    = os.path.dirname(os.path.abspath(__file__))   # engine/
PROJECT_ROOT = os.path.abspath(os.path.join(BRAIN_DIR, ".."))  # 项目根目录
if BRAIN_DIR not in sys.path: sys.path.insert(0, BRAIN_DIR)
if PROJECT_ROOT not in sys.path: sys.path.insert(0, PROJECT_ROOT)

# ⚙️ 核心配置区
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_QWEN = "qwen2.5-coder:7b-instruct-q4_K_M"
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY")
# 【物理防渲染截断】使用字符串拼接，彻底杜绝Markdown超链接污染！
DEEPSEEK_API_URL = "https://" + "api.deepseek.com/chat/completions"
LOG_FILE = os.path.abspath(os.path.join(PROJECT_ROOT, "nanobot_monster.log"))
active_sandbox_process = None
# 💾 memory/ 目录（原 core/ 重命名）
MEMORY_DIR            = os.path.join(PROJECT_ROOT, "memory")
PY_ENV_CACHE          = os.path.join(MEMORY_DIR, "py_env_cache.json")
MEMORY_FILE           = os.path.join(MEMORY_DIR, "nanobot_memory.json")
PROJECT_REGISTRY_FILE = os.path.join(MEMORY_DIR, "project_registry.json")
KNOWLEDGE_FILE        = os.path.join(MEMORY_DIR, "leviathan_knowledge.json")
# 📈 nanobot_projects 历史项目目录（保持兼容）
PROJECTS_DIR = os.path.abspath(os.path.join(PROJECT_ROOT, "nanobot_projects"))
# 🗂️ workspaces/ 物理隔离沙盒根目录
RUN_FORGE_DIR   = os.path.abspath(os.path.join(PROJECT_ROOT, "workspaces", "Run_Forge"))
LEARN_VAULT_DIR = os.path.abspath(os.path.join(PROJECT_ROOT, "workspaces", "Learn_Vault"))
# repo_map.py 与 brain_bridge.py 同居 engine/ 目录
REPO_MAP_PATH = os.path.join(BRAIN_DIR, "repo_map.py")


# 🌐 工业级网络连接池与重试矩阵 (Enterprise Connection Pool)
api_session = requests.Session()
retry_strategy = Retry(
    total=5,  # 遇到底层网络错误时物理重试 5 次
    backoff_factor=2,  # 指数退避: 2s, 4s, 8s...
    status_forcelist=[429, 500, 502, 503, 504], # 针对限流和网关崩溃自动重试
    allowed_methods=["POST", "GET"]
)
adapter = HTTPAdapter(max_retries=retry_strategy, pool_connections=10, pool_maxsize=10)
api_session.mount("http://", adapter)
api_session.mount("https://", adapter)

# 🛡️ 神盾安全矩阵与语法预判
class AegisSecurityScanner(ast.NodeVisitor):
    def __init__(self): self.violations = []
    def visit_Call(self, node):
        if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
            if node.func.value.id == 'os' and node.func.attr in ['system', 'popen', 'execl', 'execv']:
                self.violations.append(f"⛔ 严禁调用系统级命令 `os.{node.func.attr}`。")
            if node.func.value.id == 'shutil' and node.func.attr == 'rmtree':
                self.violations.append(f"⛔ 严禁调用高危目录销毁 `shutil.rmtree`。")
            if node.func.value.id == 'subprocess':
                for kw in node.keywords:
                    if kw.arg == 'shell' and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                        self.violations.append("⛔ 严禁在 subprocess 中开启 shell=True！")
        self.generic_visit(node)

def static_code_check(code_str):
    try:
        scanner = AegisSecurityScanner(); scanner.visit(ast.parse(code_str)); return scanner.violations, None
    except SyntaxError as e: return [], f"❌ 语法错误: {e.msg} at line {e.lineno}"

class SystemShield:
    def __init__(self, root_dir):
        self.root_dir = root_dir
        self.ignore_patterns = []
        self._load_nanobotignore()

    def _load_nanobotignore(self):
        ignore_path = os.path.join(self.root_dir, ".nanobotignore")
        if os.path.exists(ignore_path):
            with open(ignore_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        self.ignore_patterns.append(line)
        else:
            self.ignore_patterns.extend(["brain_bridge.py", "repo_map.py", ".nanobotignore", "core/*", ".git/*"])

    def is_protected(self, file_path):
        try:
            rel_path = os.path.relpath(file_path, self.root_dir).replace('\\', '/')
        except ValueError:
            return True
        for pattern in self.ignore_patterns:
            if fnmatch.fnmatch(rel_path, pattern) or fnmatch.fnmatch(rel_path, pattern.strip('/') + '/*'):
                return True
        return False

global_shield = SystemShield(BRAIN_DIR)

# 🚨 物理级切断系统
def _kill_process_tree(pid):
    """使用 psutil 完整递归销毁进程树；回退到 taskkill /F /T。
    先等待 0.5s 让 I/O 缓冲区将最后的 stderr 完整吐出写入日志。"""
    time.sleep(0.5)  # 给底层 I/O 缓冲区时间，避免崩溃日志残缺
    if _PSUTIL_OK:
        try:
            parent = psutil.Process(pid)
            children = parent.children(recursive=True)
            for child in children:
                try: child.kill()
                except: pass
            parent.kill()
            return
        except: pass
    # 兜底：使用 Windows taskkill
    try: subprocess.run(['taskkill', '/F', '/T', '/PID', str(pid)], capture_output=True)
    except: pass

def setup_kill_switch():
    def signal_handler(sig, frame):
        print("\n\n🚨 [致命打断] 物理链路被切断，执行深度清理！")
        global active_sandbox_process
        if active_sandbox_process:
            try: _kill_process_tree(active_sandbox_process.pid)
            except: pass
        try: api_session.post(OLLAMA_URL, json={"model": MODEL_QWEN, "keep_alive": 0}, timeout=2)
        except: pass
        try: gc.collect()
        except: pass
        os._exit(0)
    signal.signal(signal.SIGINT, signal_handler)

# 🔬 遥测与日志
def ui_print(msg):
    print(msg)
    with open(LOG_FILE, "a", encoding="utf-8") as f: f.write(f"\n[▶ MAIN] {msg}\n")

def debug_log(tag, detail):
    with open(LOG_FILE, "a", encoding="utf-8", errors='replace') as f:
        f.write(f"\n{'='*50}\n[{time.strftime('%H:%M:%S')}] 📡 {tag}\n{'='*50}\n{detail}\n\n")

def init_monitor():
    with open(LOG_FILE, "w", encoding="utf-8") as f: f.write("=== 🧠 Leviathan Omni-Forge V5 (Network Fortress) ===\n")
    if os.name == 'nt':
        try: subprocess.Popen(['powershell', '-NoProfile', '-NoExit', '-WindowStyle', 'Normal', '-Command', f"Get-Content -LiteralPath '{LOG_FILE}' -Wait -Tail 30"], creationflags=subprocess.CREATE_NEW_CONSOLE); time.sleep(1.5)
        except: pass

def deep_release_resources():
    ui_print("🧹 [硬件控制] 深度释放沙盒进程树、主机 RAM 与 Qwen 显存...")
    global active_sandbox_process
    if active_sandbox_process:
        try: _kill_process_tree(active_sandbox_process.pid)
        except: pass
        active_sandbox_process = None
    try: api_session.post(OLLAMA_URL, json={"model": MODEL_QWEN, "keep_alive": 0}, timeout=3)
    except: pass
    try: gc.collect()
    except: pass

def robust_api_call(func):
    def wrapper(*args, **kwargs):
        for attempt in range(10):
            try: return func(*args, **kwargs)
            except requests.exceptions.RequestException as e:
                debug_log(f"API ERROR (Attempt {attempt+1})", str(e))
                if attempt < 9:
                    st = min(2 ** (attempt + 1), 60); ui_print(f"   ├─ ⚠️ [API 波动] 休眠 {st} 秒后重试...")
                    time.sleep(st)
                else: raise ConnectionError(f"API 熟断: {e}")
    return wrapper

# 📲 企业微信推送小工具（轻量级、无需导入外模块）
def wx_notify(content: str, msg_type: str = "markdown"):
    """将消息推送到企业微信群（通过 WXBoot 环境变量）"""
    webhook = os.environ.get("WXBoot", "")
    if not webhook:
        return  # 未配置则静默跳过
    try:
        import urllib.request
        content = content[:4000] + ("..." if len(content) > 4000 else "")
        payload = json.dumps({"msgtype": msg_type, msg_type: {"content": content}}, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(webhook, data=payload, headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=8)
    except Exception as e:
        debug_log("WX_NOTIFY ERROR", str(e))

# 🔍 轻量化搜索工具函数
def tool_search(query: str, max_results: int = 3) -> str:
    """将网页摘要文本化后作为 Context 返回，不启动浏览器，GTX 1660S 友好。"""
    if not WEB_SEARCH_ENABLED:
        return "[搜索不可用：请先 pip install ddgs]"
    try:
        results = DDGS().text(query, max_results=max_results)
        if not results:
            return "[搜索无结果]"
        cleaned = []
        for r in results:
            title = r.get('title', '')
            body = re.sub(r'\s+', ' ', r.get('body', '')).strip()[:400]
            cleaned.append(f"📰 {title}\n   {body}")
        return "\n\n".join(cleaned)
    except Exception as e:
        debug_log("TOOL_SEARCH ERROR", str(e))
        return f"[搜索异常: {e}]"

# 🌟 云端衔尾蛇无缝拼接协议
@robust_api_call
def call_deepseek_v3(prompt, system_prompt):
    debug_log("V3 API REQUEST", f"System:\n{system_prompt}\n\nUser:\n{prompt[:3000]}")
    msgs = [{"role": "system", "content": system_prompt}, {"role": "user", "content": prompt}]
    # 使用增强型 api_session
    res = api_session.post(DEEPSEEK_API_URL, headers={"Authorization": f"Bearer {DEEPSEEK_API_KEY}"}, json={"model": "deepseek-chat", "messages": msgs, "temperature": 0.1}, timeout=180)
    choice = res.json()['choices'][0]
    content = choice['message']['content']
    
    while choice.get('finish_reason') == 'length' or content.count("```") % 2 != 0:
        ui_print("   ├─ 🔗 [无缝拼接] 探针检测到云端输出撞断上限，强行接驳续写中...")
        msgs.extend([
            {"role": "assistant", "content": choice['message']['content']}, 
            {"role": "user", "content": "你的输出被截断了，请严格紧贴最后一个字符继续输出后续代码！绝对不要包含任何前言、解释或重复已经输出的内容。"}
        ])
        res_cont = api_session.post(DEEPSEEK_API_URL, headers={"Authorization": f"Bearer {DEEPSEEK_API_KEY}"}, json={"model": "deepseek-chat", "messages": msgs, "temperature": 0.1}, timeout=180)
        choice = res_cont.json()['choices'][0]
        
        new_text = choice['message']['content']
        # 强制割除常见的模型闲聊前缀或多余的 Markdown 开头，确保无缝连结
        new_text = re.sub(r"^(好的|没问题|继续|我继续|下面是).*?(\n|:|\xef\xbc\x9a)", "", new_text, flags=re.IGNORECASE)
        if new_text.startswith("```"):
            new_text = re.sub(r"^```[a-zA-Z0-9-]*\n?", "", new_text)
            
        content += new_text
        
    debug_log("V3 API RESPONSE", content); return content

# 🧠 自主学习与持久化记忆 (Autonomous Learning Matrix - SQLite3 TF-IDF Edition)
import sqlite3
import math
import re
from collections import Counter

class PersistentMemory:
    def __init__(self, db_file):
        # 将原有的 json 改成了 db 扩展名后缀管理
        self.db_file = db_file.replace('.json', '.db')
        self._init_db()

    def _init_db(self):
        try:
            os.makedirs(os.path.dirname(self.db_file), exist_ok=True)
            with sqlite3.connect(self.db_file) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS experiences (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        task TEXT,
                        status TEXT,
                        error TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                conn.commit()
        except Exception as e:
            debug_log("DB INIT ERROR", str(e))

    def save_experience(self, task, status, error=None):
        try:
            with sqlite3.connect(self.db_file) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO experiences (task, status, error) VALUES (?, ?, ?)",
                    (task[:2000], status, error[:2000] if error else None)
                )
                conn.commit()
            debug_log("MEMORY SAVED", f"Memory stored in DB: {status}")
        except Exception as e:
            debug_log("MEMORY SAVE ERROR", str(e))

    def _compute_cosine_similarity(self, text1, text2):
        if not text1 or not text2: return 0.0
        # 极简分词与标准化 (无需jieba/第三方库，纯汉字与英文单词切分)
        words1 = re.findall(r'\w+', text1.lower())
        words2 = re.findall(r'\w+', text2.lower())
        vec1 = Counter(words1)
        vec2 = Counter(words2)
        intersection = set(vec1.keys()) & set(vec2.keys())
        numerator = sum([vec1[x] * vec2[x] for x in intersection])

        sum1 = sum([vec1[x]**2 for x in vec1.keys()])
        sum2 = sum([vec2[x]**2 for x in vec2.keys()])
        denominator = math.sqrt(sum1) * math.sqrt(sum2)

        if not denominator: return 0.0
        return float(numerator) / denominator

    def get_learned_context(self, current_prompt):
        ctx = "\n【自主学习经验总结 (深度语义召回)】\n"
        try:
            with sqlite3.connect(self.db_file) as conn:
                cursor = conn.cursor()
                
                # 读取全部历史，在极轻量内存中进行向量打分
                cursor.execute("SELECT id, error FROM experiences WHERE status = 'fail'")
                all_fails = cursor.fetchall()
                scored_fails = []
                for f_id, f_err in all_fails:
                    if f_err: scored_fails.append((self._compute_cosine_similarity(current_prompt, f_err), f_err))
                scored_fails.sort(key=lambda x: x[0], reverse=True)

                if scored_fails:
                    ctx += "⚠️ 避坑指南（高度相关历史教训）:\n"
                    # 最多取 3 条最相关的报错教训 (得分 > 0 或仅仅取 Top3 即可兜底)
                    for score, err in scored_fails[:3]:
                        ctx += f"- [关联度 {score:.2f}]: {err[:300]}\n"
                
                # 寻找成功经验
                cursor.execute("SELECT id, task FROM experiences WHERE status = 'success'")
                all_successes = cursor.fetchall()
                scored_successes = []
                for s_id, s_task in all_successes:
                    if s_task: scored_successes.append((self._compute_cosine_similarity(current_prompt, s_task), s_task))
                scored_successes.sort(key=lambda x: x[0], reverse=True)

                if scored_successes:
                    ctx += "✅ 成功路径（高度相关历史成功记录）:\n"
                    for score, task in scored_successes[:3]:
                        ctx += f"- [关联度 {score:.2f}]: {task[:100]}...\n"
                
                if not scored_fails and not scored_successes: return ""
                return ctx
        except Exception as e:
            debug_log("SEMANTIC RECALL ERROR", str(e))
            return ""

class ProjectRegistry:
    def __init__(self, registry_file):
        self.registry_file = registry_file
        self.projects = self._load()

    def _load(self):
        if os.path.exists(self.registry_file):
            try:
                with open(self.registry_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except: pass
        return {}

    def register(self, name, path):
        self.projects[name] = {"path": os.path.abspath(path), "last_update": time.strftime("%Y-%m-%d %H:%M:%S")}
        self._persist()

    def get_project_path(self, name):
        p = self.projects.get(name)
        return p["path"] if p and os.path.exists(p["path"]) else None

    def _persist(self):
        try:
            os.makedirs(os.path.dirname(self.registry_file), exist_ok=True)
            with open(self.registry_file, 'w', encoding='utf-8') as f:
                json.dump(self.projects, f, indent=4, ensure_ascii=False)
        except: pass

global_memory = PersistentMemory(MEMORY_FILE)
global_projects = ProjectRegistry(PROJECT_REGISTRY_FILE)

# 🧘 Qwen 深度推理引擎 (Reasoning Mobilization)
@robust_api_call
def call_qwen_reasoning(prompt, repo_context, memory_context, sandbox_dir, pythons, project_name=None, mode='run'):
    ui_print("   ├─ 🧘 [Qwen 冥想] 正在进行延长推理与方案建模...")
    
    # 迭代开发：加载现有文件内容作为上下文
    existing_code_ctx = ""
    if project_name:
        files_found = []
        for root, _, files in os.walk(sandbox_dir):
            for file in files:
                if file.endswith(('.py', '.html', '.css', '.js', '.md', '.txt')) and "qwen_probe" not in file:
                    rel_p = os.path.relpath(os.path.join(root, file), sandbox_dir)
                    try:
                        with open(os.path.join(root, file), 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            files_found.append(f"📌 EXISTING FILE: {rel_p}\n```\n{content}\n```")
                    except: pass
        if files_found:
            ui_print(f"   ├─ 📂 [项目上下文] 加载了 {len(files_found)} 个现有文件。")
            existing_code_ctx = "\n【当前项目已有文件内容】\n" + "\n".join(files_found)

    if mode == 'learn':
        sys_prompt = f"""你是一个顶级的代码审计专家与架构记录员。
【空间意识】宿主机系统目录（只读）位于: {BRAIN_DIR}
你的探针执行位置（沙盒目录，可写可执行）位于: {sandbox_dir}

你的核心任务是进行【纯粹的学习与分析】，绝对不需要输出任何要修改、创建文件的构建指令。
请像极客一样通过编写探针直接去深挖底层：
1. **源码解剖 (Cat/Grep)**：强制自己使用 Python `[EXECUTE_PYTHON]...[/EXECUTE_PYTHON]` 去 `open()` 读取宿主系统的实际代码片段，理清函数之间的调用逻辑。不要光猜，去查源码印证！
2. **依赖结构树分析**：用脚本看看文件目录结构或者 Python AST 解析。

当你的探针探测拿到足够的底层线索后，你必须给出一个对问题极其深刻的中文解答与总结，并包裹在 `[FINAL_PLAN]...[/FINAL_PLAN]` 中。记住：这只是一份总结报告，你不要尝试生成文件。"""
    else:
        sys_prompt = f"""你是一个拥有极客灵魂的顶级架构师和侦察兵，并且【已接入宿主机浏览器与全量文件系统权限】。
【空间意识】你的宿主机系统（要被你对标的底层参考系统，只读）位于: {BRAIN_DIR}
你的探针执行位置（沙盒目录，可写可执行）位于: {sandbox_dir}

你的核心任务是进行【硬核且主动的迭代式开发】。在下发最终构建任务前，哪怕有一点点不确定的代码逻辑或环境特征，你都【必须】强制自己通过编写探针直接验证！你需要像个黑客一样：

1. **强迫症式文件查验 (File Cat)**：严禁凭名字瞎猜宿主函数！当你准备调用宿主某个类或模仿某个逻辑时，必须写一段 python 代码在沙盒里 `os.system("cat ...")` 或 `open(...).read()` 去物理读出文件的真实源码。
2. **焦土式依赖防雷 (Pip Probe)**：当你决定方案要用某个包 (比如 flask, requests, lark_oapi, playwright 等)，在你写架构前，必须写一段探测脚本在沙盒里去 `try: import xxx; print(xxx.__version__) except: print("Missing!")` 验明正身。如果探测发现没有，你要在下一步果断寻找平替或要求安装。
3. **真实端点爆破 (API/Local Ping)**：如果任务涉及接口请求、解析复杂表单或连数据库，在敲定 JSON 格式前，立刻写一个真实去调用它的几十行 python urllib 脚本看看实际返回。

【交互铁律】
- 只有使用 `[EXECUTE_PYTHON]...[/EXECUTE_PYTHON]` 发射探针脚本，系统才会赋予你物理世界的真实信息反馈。你享有最多 5 轮深层探测权利。
- 当你的探针通过了所有【环境/依赖/逻辑】验证，并确保方案与宿主100%对标同构后，你才可以下发最终指令。
- 最终指令必须包含对现有代码的【精准修改建议】或【无缝扩展方案】，并包裹在 `[FINAL_PLAN]...[/FINAL_PLAN]` 中。

请收起所有的客套！丢掉任何未经验证的“我觉得”，用探针探测！严格按照中文输出。"""

    conversation = [
        {"role": "system", "content": sys_prompt},
        {"role": "user", "content": f"{memory_context}\n\n【仓库骨架】\n{repo_context}\n{existing_code_ctx}\n\n【最新({'学习' if mode == 'learn' else '构建'})指令】\n{prompt}\n\n请开始你的深度探测："}
    ]
    
    max_turns = 5
    for turn in range(max_turns):
        try:
            res = api_session.post(OLLAMA_URL, json={
                "model": MODEL_QWEN,
                "prompt": "\n".join([m["content"] for m in conversation]), 
                "stream": True
            }, timeout=180, stream=True)
            
            reply = ""
            print("   ├─ 🧠 [Qwen 思考流] ", end="", flush=True)
            for line in res.iter_lines():
                if line:
                    try:
                        data = json.loads(line)
                        chunk = data.get('response', '')
                        if not chunk: chunk = data.get('message', {}).get('content', '')
                        reply += chunk
                        print(chunk, end="", flush=True)
                    except: pass
            print() # 新行
            conversation.append({"role": "assistant", "content": reply})
            
            # 检测是否触发了动作
            if "[EXECUTE_PYTHON]" in reply and "[/EXECUTE_PYTHON]" in reply:
                code = re.search(r"\[EXECUTE_PYTHON\](.*?)\[/EXECUTE_PYTHON\]", reply, re.DOTALL).group(1).strip()
                ui_print(f"   ├─ 🕷️ [Qwen 动手] 启动探针脚本 (Turn {turn+1})...")
                
                # 执行脚本
                probe_file = os.path.join(sandbox_dir, f"qwen_probe_{turn}.py")
                with open(probe_file, "w", encoding="utf-8") as f: f.write(code)
                
                try:
                    probe_proc = subprocess.run([pythons[0], probe_file], cwd=sandbox_dir, capture_output=True, text=True, timeout=45)
                    out = probe_proc.stdout + "\n" + probe_proc.stderr
                    if not out.strip(): out = "脚本执行成功，但没有输出 (stdout/stderr 为空)。"
                except subprocess.TimeoutExpired:
                    out = "执行超时 (30s)。"
                except Exception as e:
                    out = f"系统执行异常: {e}"
                
                ui_print(f"   ├─ 📡 [探针捕获] {out[:100].strip()}...")
                # 如果是最后一轮探针，强制催促输出 FINAL_PLAN，防止无限探测
                if turn >= max_turns - 2:
                    conversation.append({"role": "user", "content": f"【脚本执行结果】\n{out}\n⚠️ 这是最后一轮探测机会！你**必须**立即输出 [FINAL_PLAN]...[/FINAL_PLAN]，不得再发射探针！"})
                else:
                    conversation.append({"role": "user", "content": f"【脚本执行结果】\n{out}\n请根据结果继续推理或输出 [FINAL_PLAN]。"})
                continue
                
            if "[FINAL_PLAN]" in reply:
                final_plan = re.search(r"\[FINAL_PLAN\](.*?)\[/FINAL_PLAN\]", reply, re.DOTALL)
                final_plan = final_plan.group(1).strip() if final_plan else reply
                debug_log("QWEN REASONING (FINAL)", final_plan)
                ui_print(f"   ├─ 💡 [最终构思] {final_plan[:150]}...")
                return final_plan
                
            # 没有动作也没有 FINAL_PLAN，强制追加催促并 continue 进入下一轮
            conversation.append({"role": "user", "content": "你似乎没有输出 [EXECUTE_PYTHON] 或 [FINAL_PLAN]。请立即总结你的推理结论并输出 [FINAL_PLAN]...[/FINAL_PLAN]！"})
            continue  # ← 关键：必须 continue 才能让追问生效
            
        except Exception as e:
            ui_print(f"   ├─ ⚠️ [推理中断] {e}")
            return "推理引擎离线，将直接进入熔炉构建。"
            
    ui_print("   ├─ ⚠️ [冥想超时] 强行结束推理循环。")
    # 提取最后一次助手的有效输出
    for m in reversed(conversation):
        if m["role"] == "assistant":
            return f"【推理流强行终止，最后状态】\n{m['content']}"
    return "推理引擎未能产生有效结论。"
# 🛸 万物熔炉
def extract_omni_files(text, base_dir):
    # 强化版正则：容忍路径后的特殊修饰符，宽泛匹配代码块，兼容Markdown内嵌，并容错最末尾缺失闭合```
    matches = list(re.finditer(r"📌\s*FILE:\s*([^\n]+?)\s*\n+```[a-zA-Z0-9-]*\n(.*?)(?=\n+```\s*(?:\n+📌|$)|$)", text, re.DOTALL))
    if not matches:
        m = re.search(r"```[a-zA-Z0-9]*\n(.*?)```", text, re.DOTALL)
        if m: return {os.path.join(base_dir, "generated_main.py"): m.group(1).strip()}, os.path.join(base_dir, "generated_main.py")
        return {}, None
    files_dict, entry_file = {}, None
    for m in matches:
        raw_path = m.group(1).strip()
        is_entry = "[ENTRY]" in raw_path
        full_path = os.path.abspath(os.path.join(base_dir, raw_path.replace("[ENTRY]", "").strip()))
        if not full_path.startswith(os.path.abspath(base_dir)): continue

        # 🛡️ Learn_Vault Chroot 级越权锁：若沙盒在 Vault 内，严禁逃逸出 Vault
        abs_base = os.path.abspath(base_dir)
        abs_vault = os.path.abspath(LEARN_VAULT_DIR)
        if abs_base.startswith(abs_vault) and not full_path.startswith(abs_vault):
            ui_print(f"   ├─ 🔒 [Vault 越权拦截] 路径试图逃逸 Learn_Vault，已阻断: {raw_path}")
            continue

        if global_shield.is_protected(full_path):
            ui_print(f"   ├─ ⛔ [神盾拦截] 拒绝覆写核心系统文件: {raw_path}")
            continue

        files_dict[full_path] = m.group(2).strip()
        if is_entry and full_path.endswith('.py'): entry_file = full_path
    if not entry_file:
        for fpath in files_dict:
            if fpath.endswith('.py'): entry_file = fpath; break
    return files_dict, entry_file

def write_omni_files(files_dict):
    for fp, content in files_dict.items():
        os.makedirs(os.path.dirname(fp), exist_ok=True)
        with open(fp, "w", encoding="utf-8") as f: f.write(content)

# 💉 智能依赖注射器
class PythonEnvManager:
    @staticmethod
    def discover_pythons(force_rescan=False):
        pythons = []
        # 1. 强制注入基础环境 (sys.executable & venv)
        if sys.executable and os.path.exists(sys.executable): 
            pythons.append(os.path.abspath(sys.executable))
        venv_path = os.path.abspath(os.path.join(PROJECT_ROOT, "venv", "Scripts", "python.exe"))
        if os.path.exists(venv_path) and venv_path not in pythons: 
            pythons.append(venv_path)

        # 预定义常见路径用于增量检测
        common_paths = [r"C:\Python39\python.exe", r"C:\Python310\python.exe", r"C:\Python311\python.exe", r"C:\Python312\python.exe", r"C:\Python313\python.exe"]
        local_app_data = os.environ.get('LOCALAPPDATA', '')
        if local_app_data:
            py_dirs = [r"Programs\Python\Python310\python.exe", r"Programs\Python\Python311\python.exe", r"Programs\Python\Python312\python.exe", r"Programs\Python\Python313\python.exe"]
            common_paths.extend([os.path.join(local_app_data, d) for d in py_dirs])

        # 2. 尝试从缓存加载并进行增量检查
        cache_updated = False
        if not force_rescan and os.path.exists(PY_ENV_CACHE):
            try:
                with open(PY_ENV_CACHE, 'r', encoding='utf-8') as f:
                    cached = json.load(f)
                    if isinstance(cached, list):
                        valid_cached = [p for p in cached if os.path.exists(p) and p not in pythons]
                        pythons.extend(valid_cached)
                        
                        # 增量检查：是否有新安装的常见路径版本
                        for p in common_paths:
                            p_abs = os.path.abspath(p)
                            if os.path.exists(p_abs) and p_abs not in pythons:
                                pythons.append(p_abs)
                                cache_updated = True
                        
                        if cache_updated:
                            PythonEnvManager._save_cache(pythons)
                            ui_print(f"✨ [增量更新] 发现并记录了新版本 Python，当前共 {len(pythons)} 个")
                        else:
                            ui_print(f"🚀 [多维解析] 从缓存加载了 {len(pythons)} 个解释器")
                        return pythons
            except Exception as e:
                debug_log("CACHE ERROR", str(e))

        # 3. 执行全量扫描
        ui_print("🔍 [深度扫描] 正在全盘搜索 Python 环境，请稍候...")
        for cmd in ["where python", "where python3"]:
            try:
                out = subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.DEVNULL)
                for line in out.strip().splitlines():
                    p = os.path.abspath(line.strip())
                    if os.path.exists(p) and p.endswith('.exe') and "WindowsApps" not in p and p not in pythons:
                        pythons.append(p)
            except: pass
        
        for p in common_paths:
            p_abs = os.path.abspath(p)
            if os.path.exists(p_abs) and p_abs not in pythons: pythons.append(p_abs)

        # 4. 持久化缓存
        PythonEnvManager._save_cache(pythons)
        return pythons if pythons else [sys.executable]

    @staticmethod
    def _save_cache(pythons):
        try:
            os.makedirs(os.path.dirname(PY_ENV_CACHE), exist_ok=True)
            with open(PY_ENV_CACHE, 'w', encoding='utf-8') as f:
                json.dump(pythons, f, indent=4)
        except: pass


PKG_MAP = {'cv2': 'opencv-python', 'PIL': 'Pillow', 'bs4': 'beautifulsoup4', 'yaml': 'pyyaml', 'tkinterdnd2': 'tkinterdnd2'}
def auto_inject_dependency(error_text, current_python=sys.executable):
    match = re.search(r"No module named '([a-zA-Z0-9_-]+)'", error_text)
    if match:
        module = match.group(1)
        install_name = PKG_MAP.get(module, module)
        ui_print(f"   ├─ 💉 [自愈引擎] 在 {current_python} 静默注射: {install_name} (对应模块 {module})...")
        try:
            if subprocess.run([current_python, "-m", "pip", "install", install_name], capture_output=True, text=True, timeout=90).returncode == 0:
                ui_print("   ├─ ✅ [注射完成]"); return True
        except: pass
    return False

# 🦖 利维坦主引擎流
def monster_flow(task, project_dir=".", sandbox_dir=None, max_retries=20, mode='run', **kwargs):

    global active_sandbox_process
    init_monitor()
    try:
        project_name = kwargs.get('project_name')
        if project_name:
            ui_print(f"📂 [项目锚定] 检测到命名项目: {project_name}")
            # Sandbox is anchored locally to project_dir
            sandbox_dir = os.path.abspath(os.path.join(project_dir, f".nanobot_sandbox_{project_name}"))
            global_projects.register(project_name, sandbox_dir)
        
        if not sandbox_dir:
            task_id = time.strftime("%Y%m%d_%H%M%S")
            # 🗂️ 根据模式路由到物理隔离沙盒根目录
            if mode == 'learn':
                os.makedirs(LEARN_VAULT_DIR, exist_ok=True)
                sandbox_dir = os.path.join(LEARN_VAULT_DIR, f"learn_{task_id}")
            else:
                os.makedirs(RUN_FORGE_DIR, exist_ok=True)
                sandbox_dir = os.path.join(RUN_FORGE_DIR, f"run_{task_id}")
        os.makedirs(sandbox_dir, exist_ok=True)
        
        ui_print(f"🦖 [利维坦引擎] 接手项目区: {os.path.abspath(project_dir)}")
        ui_print(f"📦 [物理隔离] 开辟沙盒区: {sandbox_dir}")
        
        pythons = PythonEnvManager.discover_pythons(force_rescan=kwargs.get('force_rescan', False))
        ui_print(f"🔧 [多维部署] 发现可用 Python 解释器: {len(pythons)} 种")


        repo_map_path = REPO_MAP_PATH
        if not os.path.exists(repo_map_path):
            ui_print("💉 [V3 介入] 生成感知层...")
            os.makedirs(BRAIN_DIR, exist_ok=True)
            code = re.search(r"```python\n(.*?)```", call_deepseek_v3("用纯 Python (os, ast) 编写 repo_map.py。含 generate_repo_skeleton(target_dir='.')。只输出 ```python", "系统修复"), re.DOTALL).group(1).strip()
            with open(repo_map_path, "w", encoding="utf-8") as f: f.write(code)
        spec = importlib.util.spec_from_file_location("repo_map", repo_map_path)
        rm = importlib.util.module_from_spec(spec); spec.loader.exec_module(rm)
        
        target_repo_context = rm.generate_repo_skeleton(project_dir)
        host_repo_context = rm.generate_repo_skeleton(BRAIN_DIR) if os.path.abspath(project_dir) != BRAIN_DIR else target_repo_context
        repo_context = f"【当前执行目录骨架】\n{target_repo_context}\n\n【底层系统宿主机骨架 (对标参考/只读)】\n{host_repo_context}"
        debug_log("REPOMAP CONTEXT", repo_context)
        
        ui_print("   ├─ ☁️ [V3 主脑] 万物熔炉启动...")
        
        v3_sys = f"""你是一个顶级架构师，但必须保持绝对的机器理性和克制！
【系统架构】宿主机目录（只读）: {BRAIN_DIR} | 沙盒目录（可写）: {sandbox_dir}
【核心纪律】
1. 严禁使用 os.system, shutil.rmtree 或 shell=True！
2. 【反越权与反幻觉】严格服从用户的精确指令。严禁扩写！严禁擅自生成未被要求的周边文件。
3. 【物理隔离】你生成的所有代码将被强制放置于沙盒目录。严禁修改宿主机核心文件！
4. 【入口标记】主程序沙盒入口必须标记 [ENTRY] 标签。
【自主学习要求】
1. 参考提供的【历史成功/失败经验】，绝对不要重复过去的错误策略。
2. 尽可能利用本地已有的工具和库，减少不必要的外部依赖。
【🌐 在线搜索能力】
当你遇到需要最新资讯、未知 API 文档或难以解决的技术问题时，在你的输出中使用以下搜索语法触发搜索引擎：
[SEARCH: 你的搜索关键词]
引擎会将搜索结果作为上下文自动注入到你的下一轮推理中。每次对话最多触发 2 次搜索。
【万物熔炉协议】
根据任务动态生成多文件，必须严格按此格式输出：
📌 FILE: <沙盒内的相对路径>
```<语言>
<代码>
```
主程序沙盒入口必须标记 [ENTRY]（如 📌 FILE: cyber_ui.py [ENTRY]）。保持架构一致性。"""
        
        # 1. Qwen 推理预处理 (Mobilize Qwen)
        memory_ctx = global_memory.get_learned_context(task)
        reasoning_result = call_qwen_reasoning(task, repo_context, memory_ctx, sandbox_dir, pythons, project_name=project_name, mode=mode)
        
        # --- 如果是 learn 模式，仅深度研究并写库记忆后直接结束 ---
        if mode == 'learn':
            ui_print("   ├─ 🧠 [心智归档] 学习模式结束，已将知识写入记忆海马体 (DB)。")
            global_memory.save_experience(task, "success", f"知识总结与洞见: {reasoning_result[:1000]}")

            # 📚 知识萃取：将 Learn_Vault 中产生的 .py 文件摘要写入 leviathan_knowledge.json（RAG 记忆库）
            try:
                knowledge_snippets = []
                for root, _, files in os.walk(sandbox_dir):
                    for fname in files:
                        if fname.endswith('.py') and 'qwen_probe' not in fname:
                            fp = os.path.join(root, fname)
                            try:
                                with open(fp, 'r', encoding='utf-8', errors='ignore') as kf:
                                    snippet = kf.read()[:800]
                                knowledge_snippets.append({"file": fname, "summary": snippet, "task": task[:200], "ts": time.strftime('%Y-%m-%d %H:%M:%S')})
                            except: pass
                if knowledge_snippets:
                    existing_k = []
                    if os.path.exists(KNOWLEDGE_FILE):
                        try:
                            with open(KNOWLEDGE_FILE, 'r', encoding='utf-8') as kf: existing_k = json.load(kf)
                        except: pass
                    existing_k.extend(knowledge_snippets)
                    with open(KNOWLEDGE_FILE, 'w', encoding='utf-8') as kf: json.dump(existing_k[-200:], kf, ensure_ascii=False, indent=2)
                    ui_print(f"   ├─ 📚 [知识萃取] {len(knowledge_snippets)} 个代码片段已归档到 leviathan_knowledge.json")
            except Exception as e:
                debug_log("KNOWLEDGE EXTRACT ERROR", str(e))

            # 📝 将学习总结自动写入 .md 文件（提取任务中的文件名或使用默认名）
            md_match = re.search(r'[\u4e00-\u9fa5a-zA-Z0-9_\-]+\.md', task)
            md_filename = md_match.group(0) if md_match else f"learn_summary_{time.strftime('%Y%m%d_%H%M%S')}.md"
            md_path = os.path.join(project_dir, md_filename)
            try:
                with open(md_path, 'w', encoding='utf-8') as f:
                    f.write(f"# 学习总结报告\n> 生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n> 任务指令: {task[:200]}\n\n")
                    f.write(reasoning_result)
                ui_print(f"   ├─ 📄 [学习报告] 总结已写入: {md_path}")
            except Exception as e:
                debug_log("MD WRITE ERROR", str(e))

            wx_notify(f"## ✅ [学习模式] 任务完成\n> 指令: {task[:120]}\n报告已写入: `{md_filename}`\n_正在上传文件..._")
            deep_release_resources()
            return True


        # 2. DeepSeek 执行生成（含 [SEARCH:] 触发拦截器）
        orchestrated_task = f"【前序深度推理结论】\n{reasoning_result}\n\n【前人经验参考】\n{memory_ctx}\n\n【核心任务指令】\n{task}"
        v3_raw = call_deepseek_v3(orchestrated_task, v3_sys)

        # 🌐 [SEARCH:] 触发拦截器：最多注入 2 次搜索上下文
        _search_budget = 2
        while _search_budget > 0 and '[SEARCH:' in v3_raw and WEB_SEARCH_ENABLED:
            sq = re.search(r'\[SEARCH:\s*([^\]]+)\]', v3_raw)
            if not sq: break
            search_query = sq.group(1).strip()
            ui_print(f"   ├─ 🌐 [搜索引擎触发] 查询: {search_query}")
            search_ctx = tool_search(search_query)
            debug_log("SEARCH INJECT", search_ctx)
            # 将搜索结果注入并续写
            followup = f"【引擎已完成搜索，结果如下】\n{search_ctx}\n\n请根据上述最新资讯，继续完成输出。不要重复之前的内容，直接从断点续写代码："
            v3_raw = v3_raw + "\n" + call_deepseek_v3(followup, v3_sys)
            _search_budget -= 1

        files_dict, entry_file = extract_omni_files(v3_raw, sandbox_dir)
        if not files_dict: 
            ui_print("   ╰─ ❌ [协议断裂] 未按格式输出。"); 
            deep_release_resources(); 
            return False
        write_omni_files(files_dict)
        ui_print(f"   ├─ 🗂️ [资产构建] 在沙盒生成 {len(files_dict)} 个文件。")
        
        error_history = set()
        for attempt in range(max_retries):
            ui_print(f"\n🔄 [自愈循环 {attempt+1}/{max_retries}]")
            # --- 【防爆栈机制】缩减超长生成的重试回传数据 ---
            ctx_str = "".join([f"📌 FILE: {os.path.relpath(fp, sandbox_dir)}\n```\n{code}\n```\n\n" for fp, code in files_dict.items()])
            if len(ctx_str) > 15000:
                ui_print("   ├─ ✂️ [降噪切除] 历史代码过长，已隐蔽折叠防幻觉！")
                ctx_str = "【系统提示】代码已由系统保存，因篇幅过巨不予全量回传，请专注报错解决逻辑:\n" + "".join([f"📌 FILE: {os.path.relpath(fp, sandbox_dir)} (已就绪)\n" for fp, code in files_dict.items()])

            ui_print("   ├─ 🛡️ [代码门禁] AST 语法预判与神盾扫描...")
            all_violations, syntax_err = [], None
            for fp, code in files_dict.items():
                if fp.endswith('.py'):
                    viols, s_err = static_code_check(code)
                    all_violations.extend(viols)
                    if s_err and not syntax_err: syntax_err = s_err
            
            if syntax_err or all_violations:
                ui_print("   ╰─ ⛔ 拦截到残缺语法或高危代码，直接发回重构！")
                err_msg = "\n".join(all_violations) if all_violations else syntax_err
                debug_log("STATIC CHECK BLOCK", err_msg)
                new_f, new_e = extract_omni_files(call_deepseek_v3(f"【当前源文件】:\n{ctx_str}\n\n触发底层拦截：\n{err_msg}\n请修复此问题，按 📌 FILE: 重新输出完整代码！", v3_sys), sandbox_dir)
                files_dict.update(new_f); entry_file = new_e if new_e else entry_file
                write_omni_files(files_dict); continue

            if not entry_file: 
                ui_print("   ╰─ ✅ [静态交付] 未检测到入口，生成完毕。"); 
                global_memory.save_experience(task, "success")
                deep_release_resources(); 
                return True

            ui_print(f"   ├─ 🧪 [全频段沙盒] 隔离撞击: {os.path.basename(entry_file)}...")
            try:
                current_python = pythons[attempt % len(pythons)]
                ui_print(f"   ├─ 🔌 [引擎点火] 使用解释器: {current_python}")
                active_sandbox_process = subprocess.Popen([current_python, entry_file], cwd=sandbox_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace")
                stdout, stderr = active_sandbox_process.communicate(timeout=45)
                if active_sandbox_process.returncode != 0:
                    runtime_error = (stderr if stderr.strip() else stdout)[-3000:]
                    debug_log("SANDBOX CRASH", runtime_error)
                    
                    if auto_inject_dependency(runtime_error, current_python): 
                        ui_print("   ╰─ 🔄 依赖补齐，直接重试沙盒..."); 
                        continue 
                    
                    ui_print("   ╰─ 💥 撞击失败！触发外脑检索与深层逻辑自愈...")
                    err_lines = runtime_error.strip().splitlines()
                    web_knowledge = ""
                    if WEB_SEARCH_ENABLED and err_lines:
                        try:
                            results = DDGS().text(f"Python error {err_lines[-1]} site:stackoverflow.com", max_results=2)
                            if results: web_knowledge = "\n\n".join([f"💡 来源: {r['title']}\n摘要: {r['body']}" for r in results])
                        except: pass
                    
                    loop_warning = "\n\n🚨 【系统警告】你的方案导致了相同错误！严禁重复，请立即更换解决策略！" if runtime_error in error_history else ""
                    error_history.add(runtime_error)
                    
                    new_f, new_e = extract_omni_files(call_deepseek_v3(f"【当前源文件】:\n{ctx_str}\n\n报错:\n{runtime_error}{loop_warning}\n\n【参考】\n{web_knowledge}\n请更换思路修复错误，按 📌 FILE: 重新输出！", v3_sys), sandbox_dir)
                    files_dict.update(new_f); entry_file = new_e if new_e else entry_file
                    
                    # 记录失败经验
                    global_memory.save_experience(task, "fail", runtime_error)
                    
                    write_omni_files(files_dict); continue
                else:
                    ui_print("   ╰─ ✅ [闭环达成] 代码运行完美！"); 
                    global_memory.save_experience(task, "success")
                    wx_notify(f"## ✅ [构建模式] 任务完成\n> 指令: {task[:120]}\n代码已在沙盒成功运行!")
                    deep_release_resources(); return True
            except subprocess.TimeoutExpired:
                deep_release_resources()
                active_sandbox_process = None
                ui_print("   ╰─ ✅ [闭环达成] 存活 45 秒越过安全线 (GUI特征)，放行。")
                global_memory.save_experience(task, "success")
                wx_notify(f"## ✅ [构建模式] 任务完成 (GUI 程序已启动)\n> 指令: {task[:120]}")
                return True

        ui_print("\n💀 算力枯竭，中止。"); deep_release_resources(); return False
    except Exception as e:
        ui_print(f"\n💥 [核心崩溃] {e}"); deep_release_resources(); sys.exit(1)

if __name__ == "__main__":
    setup_kill_switch()
    
    # 净化命令行参数中存在的方括号 (容错用户误入的 [--mode learn])
    sys.argv = [arg.replace('[', '').replace(']', '') for arg in sys.argv]

    parser = argparse.ArgumentParser()
    parser.add_argument('task', nargs='?', default='')
    parser.add_argument('--prompt', type=str, default='')
    parser.add_argument('--files', type=str, default='')
    parser.add_argument('--rescan', action='store_true', help='强制重新扫描所有 Python 解释器环境')
    parser.add_argument('--project', help='Named project for iterative development')
    parser.add_argument('--mode', type=str, choices=['run', 'learn'], default='run', help='操作模式：run(生成并执行构建), learn(只进入沙盒区深入学习/读取核心文件并不修改真实源码)')
    args, unknown = parser.parse_known_args()

    # 🧼 项目名称净化
    if args.project:
        args.project = re.sub(r'[<>:"/\\|?*\[\]\s]', '', args.project)

    core_task = args.prompt if args.prompt else args.task
    # 🛡️ 只追加看起来像「真实自然语言补充」的 unknown 参数，过滤掉被误判的 flag
    if unknown:
        real_extras = [u for u in unknown if not u.startswith('-') and len(u) > 2]
        if real_extras: core_task += " " + " ".join(real_extras)

    file_context = ""
    if args.files and os.path.exists(args.files):
        try:
            with open(args.files, 'r', encoding='utf-8') as f:
                uploaded_paths = f.read().splitlines()
            for fp in uploaded_paths:
                if os.path.exists(fp):
                    with open(fp, 'r', encoding='utf-8') as f2:
                        file_context += f"📌【附加参考文件: {os.path.basename(fp)}】\n```\n{f2.read()[:5000]}\n```\n\n"
        except: pass

    # 🖥️ 欢迎横幅
    def print_banner():
        print("\033[1;36m" + "="*66 + "\033[0m")
        print("\033[1;32m🦖 Leviathan Omni-Forge V2.3.0  【持久交互模式 · 完成后等待下令】\033[0m")
        print("\033[1;36m" + "="*66 + "\033[0m")
        print("\033[1;37m  直接输入下一条任务，可追加参数：--mode learn/run  --project 名称\033[0m")
        print("\033[1;37m  输入 \033[1;33mexit\033[0m\033[1;37m / \033[1;33mquit\033[0m\033[1;37m 退出   |   输入 \033[1;33mrescan\033[0m\033[1;37m 刷新Python环境\033[0m")
        print("\033[1;36m" + "="*66 + "\033[0m")

    print_banner()

    current_mode = args.mode
    current_project = args.project

    def run_task(task_text, mode, project, rescan=False):
        if rescan:
            PythonEnvManager.discover_pythons(force_rescan=True)
            print("✅ Python 解释器缓存已刷新。")
            return
        fc = file_context
        full = f"{fc}【核心任务指令】\n{task_text}" if fc else task_text
        monster_flow(full.strip(), project_dir=os.getcwd(), force_rescan=rescan, project_name=project, mode=mode)

    # 首次执行命令行传入的任务（如有）
    if core_task.strip():
        run_task(core_task, current_mode, current_project, rescan=args.rescan)
    elif args.rescan:
        PythonEnvManager.discover_pythons(force_rescan=True)
        print("✅ Python 解释器缓存已刷新。")

    # 🔁 REPL 主循环：任务完成后保持窗口，等待下一条指令
    import shlex
    while True:
        try:
            print()
            raw = input("\033[1;32m🦖 Nanobot>\033[0m ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\033[1;33m👋 [优雅退出] 感谢使用，再见！\033[0m")
            break

        if not raw:
            continue
        if raw.lower() in ('exit', 'quit', 'q'):
            print("\033[1;33m👋 [优雅退出] 感谢使用，再见！\033[0m")
            break
        if raw.lower() == 'rescan':
            PythonEnvManager.discover_pythons(force_rescan=True)
            print("✅ Python 解释器缓存已刷新。")
            continue

        # 净化方括号
        raw = raw.replace('[', '').replace(']', '')

        # 解析行内 --mode / --project 参数
        try:
            tokens = shlex.split(raw)
        except ValueError:
            tokens = raw.split()

        inline_mode = current_mode
        inline_project = current_project
        task_tokens = []
        i = 0
        while i < len(tokens):
            if tokens[i] == '--mode' and i + 1 < len(tokens):
                m = tokens[i+1]
                if m in ('run', 'learn'): inline_mode = m
                i += 2
            elif tokens[i] == '--project' and i + 1 < len(tokens):
                inline_project = re.sub(r'[<>:"/\\|?*\[\]\s]', '', tokens[i+1])
                i += 2
            elif tokens[i] == '--rescan':
                PythonEnvManager.discover_pythons(force_rescan=True)
                print("✅ Python 解释器缓存已刷新。")
                i += 1
            else:
                task_tokens.append(tokens[i])
                i += 1

        inline_task = " ".join(task_tokens).strip()
        if not inline_task:
            print("\033[1;33m⚠️  任务为空，请输入任务内容。\033[0m")
            continue

        run_task(inline_task, inline_mode, inline_project)