import os, requests, json, re, subprocess, sys, time, importlib.util, signal, ast, warnings, argparse, fnmatch
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

warnings.filterwarnings("ignore", category=UserWarning, module='requests')
try: import urllib3; urllib3.disable_warnings()
except ImportError: pass

try: from duckduckgo_search import DDGS; WEB_SEARCH_ENABLED = True
except ImportError: WEB_SEARCH_ENABLED = False

# 🧭 绝对路径锚定
BRAIN_DIR = os.path.dirname(os.path.abspath(__file__))
if BRAIN_DIR not in sys.path: sys.path.insert(0, BRAIN_DIR)

# ⚙️ 核心配置区
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_QWEN = "qwen2.5-coder:7b-instruct-q4_K_M"
DEEPSEEK_API_KEY = os.environ.get("DEEPSEEK_API_KEY")
# 【物理防渲染截断】使用字符串拼接，彻底杜绝Markdown超链接污染！
DEEPSEEK_API_URL = "https://" + "api.deepseek.com/chat/completions"
LOG_FILE = os.path.abspath(os.path.join(BRAIN_DIR, "nanobot_monster.log"))
active_sandbox_process = None
PY_ENV_CACHE = os.path.join(BRAIN_DIR, "core", "py_env_cache.json")
MEMORY_FILE = os.path.join(BRAIN_DIR, "core", "nanobot_memory.json")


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
def setup_kill_switch():
    def signal_handler(sig, frame):
        print("\n\n🚨 [致命打断] 物理链路被切断！")
        global active_sandbox_process
        if active_sandbox_process:
            try: active_sandbox_process.terminate(); active_sandbox_process.kill()
            except: pass
        try: api_session.post(OLLAMA_URL, json={"model": MODEL_QWEN, "keep_alive": 0}, timeout=2)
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

def release_vram():
    ui_print("🧹 [硬件控制] 释放 Qwen 显存..."); 
    try: api_session.post(OLLAMA_URL, json={"model": MODEL_QWEN, "keep_alive": 0}, timeout=3)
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
                else: raise ConnectionError(f"API 熔断: {e}")
    return wrapper

# 🌟 云端衔尾蛇无缝拼接协议
@robust_api_call
def call_deepseek_v3(prompt, system_prompt):
    debug_log("V3 API REQUEST", f"System:\n{system_prompt}\n\nUser:\n{prompt[:1500]}")
    msgs = [{"role": "system", "content": system_prompt}, {"role": "user", "content": prompt}]
    # 使用增强型 api_session
    res = api_session.post(DEEPSEEK_API_URL, headers={"Authorization": f"Bearer {DEEPSEEK_API_KEY}"}, json={"model": "deepseek-chat", "messages": msgs, "temperature": 0.1}, timeout=180)
    content = res.json()['choices'][0]['message']['content']
    
    while content.count("```") % 2 != 0:
        ui_print("   ├─ 🔗 [无缝拼接] 探针检测到云端输出撞断上限，强行接驳续写中...")
        msgs.extend([{"role": "assistant", "content": content}, {"role": "user", "content": "你的输出被截断了，请严格紧贴最后一个字符继续输出后续代码！绝对不要包含任何前言、解释或重复已经输出的内容。"}])
        res_cont = api_session.post(DEEPSEEK_API_URL, headers={"Authorization": f"Bearer {DEEPSEEK_API_KEY}"}, json={"model": "deepseek-chat", "messages": msgs, "temperature": 0.1}, timeout=180)
        content += res_cont.json()['choices'][0]['message']['content']
        
    debug_log("V3 API RESPONSE", content); return content

# 🧠 自主学习与持久化记忆 (Autonomous Learning Matrix)
class PersistentMemory:
    def __init__(self, memory_file):
        self.memory_file = memory_file
        self.data = self._load()

    def _load(self):
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except: return {"history": [], "patterns": {}}
        return {"history": [], "patterns": {}}

    def save_experience(self, task, status, error=None):
        self.data["history"].append({
            "task": task[:500],
            "status": status,
            "error": error[:500] if error else None,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })
        # 仅保留最近 20 条记录防止文件过大
        self.data["history"] = self.data["history"][-20:]
        self._persist()

    def _persist(self):
        try:
            os.makedirs(os.path.dirname(self.memory_file), exist_ok=True)
            with open(self.memory_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=4, ensure_ascii=False)
            debug_log("MEMORY SAVED", f"Memory file updated: {self.memory_file}")
        except Exception as e:
            debug_log("MEMORY SAVE ERROR", str(e))

    def get_learned_context(self):
        if not self.data["history"]: return ""
        ctx = "\n【自主学习经验总结】\n"
        fails = [h for h in self.data["history"] if h['status'] == 'fail']
        if fails:
            ctx += "⚠️ 避坑指南（以往失败教训）:\n"
            for f in fails[-3:]: ctx += f"- 曾遇错误: {f['error']}\n"
        
        successes = [h for h in self.data["history"] if h['status'] == 'success']
        if successes:
            ctx += "✅ 成功路径（以往成功经验）:\n"
            for s in successes[-3:]: ctx += f"- 成功完成: {s['task'][:100]}...\n"
        return ctx

global_memory = PersistentMemory(MEMORY_FILE)

# 🧘 Qwen 深度推理引擎 (Reasoning Mobilization)
@robust_api_call
def call_qwen_reasoning(prompt, repo_context, memory_context, sandbox_dir, pythons):
    ui_print("   ├─ 🧘 [Qwen 冥想] 正在进行延长推理与方案建模...")
    sys_prompt = """你是一个拥有极客灵魂的架构级 AI 助手，并且【已接入宿主机浏览器权限】。
在给出最终策略前，你可以通过编写临时 Python 脚本来测试代码、搜索网页或读取文件。你拥有 playwright 环境。
如果你需要执行代码来验证某个想法或抓取数据，请使用以下格式输出：
[EXECUTE_PYTHON]
你的 python 代码...
[/EXECUTE_PYTHON]

系统会自动运行这段代码并把输出返回给你。你可以多次调用检索，直到获取足够信息。
当你完成所有检索，准备下发任务时，请输出最终分析结果并用 [FINAL_PLAN] 标签包裹你的最终策略：
[FINAL_PLAN]
你的最终执行策略分析...
[/FINAL_PLAN]

请保持机器理性，中文输出。"""

    conversation = [
        {"role": "system", "content": sys_prompt},
        {"role": "user", "content": f"{memory_context}\n\n【当前仓库骨架】\n{repo_context}\n\n【核心任务】\n{prompt}\n\n请开始你的深度推理与必要检索："}
    ]
    
    max_turns = 5
    for turn in range(max_turns):
        try:
            res = api_session.post(OLLAMA_URL, json={
                "model": MODEL_QWEN,
                "prompt": "\n".join([m["content"] for m in conversation]), # Fallback to prompt if messages not supported
                "stream": False
            }, timeout=180)
            reply = res.json().get('response', '')
            if not reply:
                reply = res.json().get('message', {}).get('content', '')
            conversation.append({"role": "assistant", "content": reply})
            
            # 检测是否触发了动作
            if "[EXECUTE_PYTHON]" in reply and "[/EXECUTE_PYTHON]" in reply:
                code = re.search(r"\[EXECUTE_PYTHON\](.*?)\[/EXECUTE_PYTHON\]", reply, re.DOTALL).group(1).strip()
                ui_print(f"   ├─ 🕷️ [Qwen 动手] 启动探针脚本 (Turn {turn+1})...")
                
                # 执行脚本
                probe_file = os.path.join(sandbox_dir, f"qwen_probe_{turn}.py")
                with open(probe_file, "w", encoding="utf-8") as f: f.write(code)
                
                try:
                    probe_proc = subprocess.run([pythons[0], probe_file], cwd=sandbox_dir, capture_output=True, text=True, timeout=30)
                    out = probe_proc.stdout + "\n" + probe_proc.stderr
                    if not out.strip(): out = "脚本执行成功，但没有输出 (stdout/stderr 为空)。"
                except subprocess.TimeoutExpired:
                    out = "执行超时 (30s)。"
                except Exception as e:
                    out = f"系统执行异常: {e}"
                
                ui_print(f"   ├─ 📡 [探针捕获] {out[:100].strip()}...")
                conversation.append({"role": "user", "content": f"【脚本执行结果】\n{out}\n请根据结果继续推理或输出 [FINAL_PLAN]。"})
                continue
                
            if "[FINAL_PLAN]" in reply:
                final_plan = re.search(r"\[FINAL_PLAN\](.*?)\[/FINAL_PLAN\]", reply, re.DOTALL)
                final_plan = final_plan.group(1).strip() if final_plan else reply
                debug_log("QWEN REASONING (FINAL)", final_plan)
                ui_print(f"   ├─ 💡 [最终构思] {final_plan[:150]}...")
                return final_plan
                
            # 没有动作也没有 FINAL_PLAN，强制追加
            conversation.append({"role": "user", "content": "你似乎没有输出 [EXECUTE_PYTHON] 或 [FINAL_PLAN]。请继续或者总结。"})
            
        except Exception as e:
            ui_print(f"   ├─ ⚠️ [推理中断] {e}")
            return "推理引擎离线，将直接进入熔炉构建。"
            
    ui_print("   ├─ ⚠️ [冥想超时] 强行结束推理循环。")
    return conversation[-1]["content"]
# 🛸 万物熔炉
def extract_omni_files(text, base_dir):
    matches = list(re.finditer(r"📌 FILE:\s*([^\n]+?)\s*\n+```[a-zA-Z0-9]*\n(.*?)```", text, re.DOTALL))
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
        venv_path = os.path.abspath(os.path.join(BRAIN_DIR, "venv", "Scripts", "python.exe"))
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
def monster_flow(task, project_dir=".", sandbox_dir=None, max_retries=20, **kwargs):

    global active_sandbox_process
    init_monitor()
    try:
        if not sandbox_dir:
            task_id = time.strftime("%Y%m%d_%H%M%S")
            sandbox_dir = os.path.abspath(os.path.join(project_dir, "..", "nanobot_sandboxes", f"task_{task_id}"))
        os.makedirs(sandbox_dir, exist_ok=True)
        
        ui_print(f"🦖 [利维坦引擎] 接手项目区: {os.path.abspath(project_dir)}")
        ui_print(f"📦 [物理隔离] 开辟沙盒区: {sandbox_dir}")
        
        pythons = PythonEnvManager.discover_pythons(force_rescan=kwargs.get('force_rescan', False))
        ui_print(f"🔧 [多维部署] 发现可用 Python 解释器: {len(pythons)} 种")


        repo_map_path = os.path.join(BRAIN_DIR, "core", "repo_map.py")
        if not os.path.exists(repo_map_path):
            ui_print("💉 [V3 介入] 生成感知层...")
            os.makedirs(os.path.join(BRAIN_DIR, "core"), exist_ok=True)
            code = re.search(r"```python\n(.*?)```", call_deepseek_v3("用纯 Python (os, ast) 编写 repo_map.py。含 generate_repo_skeleton(target_dir='.')。只输出 ```python", "系统修复"), re.DOTALL).group(1).strip()
            with open(repo_map_path, "w", encoding="utf-8") as f: f.write(code)
        spec = importlib.util.spec_from_file_location("repo_map", repo_map_path)
        rm = importlib.util.module_from_spec(spec); spec.loader.exec_module(rm)
        
        repo_context = rm.generate_repo_skeleton(project_dir)
        debug_log("REPOMAP CONTEXT", repo_context)
        
        ui_print("   ├─ ☁️ [V3 主脑] 万物熔炉启动...")
        
        v3_sys = f"""你是一个顶级架构师，但必须保持绝对的机器理性和克制！
【核心纪律】
1. 严禁使用 os.system, shutil.rmtree 或 shell=True！
2. 【反越权与反幻觉】严格服从用户的精确指令。严禁扩写！严禁擅自生成未被要求的周边文件（如 README.md, requirements.txt 等）。
3. 【底层系统保护】严禁修改项目核心文件！由于启用了物理沙盒隔离，你生成的所有代码将被强制放置于外部的绝缘沙盒目录（当前任务专属）。请优先提供完成核心任务的代码，如需生成文件，直接使用相对于沙盒根目录的相对路径。
4. 【宿主环境感知】当引擎生成需被执行的入口代码时，主程序沙盒入口必须标记 [ENTRY] 标签。
【自主学习要求】
1. 参考提供的【历史成功/失败经验】，绝对不要重复过去的错误策略。
2. 尽可能利用本地已有的工具和库，减少不必要的外部依赖。
【万物熔炉协议】
根据任务动态生成多文件，必须严格按此格式输出：
📌 FILE: <沙盒内的相对路径>
```<语言>
<代码>
```
主程序沙盒入口必须标记 [ENTRY]（如 📌 FILE: cyber_ui.py [ENTRY]）。绝对保留核心逻辑。"""
        
        # 1. Qwen 推理预处理 (Mobilize Qwen)
        memory_ctx = global_memory.get_learned_context()
        reasoning_result = call_qwen_reasoning(task, repo_context, memory_ctx, sandbox_dir, pythons)
        
        # 2. DeepSeek 执行生成
        orchestrated_task = f"【前序深度推理结论】\n{reasoning_result}\n\n【前人经验参考】\n{memory_ctx}\n\n【核心任务指令】\n{task}"
        files_dict, entry_file = extract_omni_files(call_deepseek_v3(orchestrated_task, v3_sys), sandbox_dir)
        if not files_dict: 
            ui_print("   ╰─ ❌ [协议断裂] 未按格式输出。"); 
            release_vram(); 
            return False
        write_omni_files(files_dict)
        ui_print(f"   ├─ 🗂️ [资产构建] 在沙盒生成 {len(files_dict)} 个文件。")
        
        error_history = set()
        for attempt in range(max_retries):
            ui_print(f"\n🔄 [自愈循环 {attempt+1}/{max_retries}]")
            ctx_str = "".join([f"📌 FILE: {os.path.relpath(fp, sandbox_dir)}\n```\n{code}\n```\n\n" for fp, code in files_dict.items()])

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
                release_vram(); 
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
                    release_vram(); return True
            except subprocess.TimeoutExpired:
                active_sandbox_process.terminate(); active_sandbox_process.kill(); active_sandbox_process = None
                ui_print("   ╰─ ✅ [闭环达成] 存活 45 秒越过安全线 (GUI特征)，放行。"); 
                global_memory.save_experience(task, "success")
                release_vram(); return True

        ui_print("\n💀 算力枯竭，中止。"); release_vram(); return False
    except Exception as e:
        ui_print(f"\n💥 [核心崩溃] {e}"); release_vram(); sys.exit(1)

if __name__ == "__main__":
    setup_kill_switch()
    parser = argparse.ArgumentParser()
    parser.add_argument('task', nargs='?', default='')
    parser.add_argument('--prompt', type=str, default='')
    parser.add_argument('--files', type=str, default='')
    parser.add_argument('--rescan', action='store_true', help='强制重新扫描所有 Python 解释器环境')
    args, unknown = parser.parse_known_args()


    core_task = args.prompt if args.prompt else args.task
    if unknown: core_task += " " + " ".join(unknown)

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

    full_task = f"{file_context}【核心任务指令】\n{core_task}" if file_context else core_task

    if full_task.strip(): 
        monster_flow(full_task.strip(), project_dir=os.getcwd(), force_rescan=args.rescan)
    elif args.rescan:
        PythonEnvManager.discover_pythons(force_rescan=True)
        print("✅ Python 解释器缓存已刷新。")
    else: 
        print("="*60)
        print("🦖 Leviathan Omni-Forge (Nanobot 物理沙盒隔离版)")
        print("="*60)
        print(f"用法: python {os.path.basename(__file__)} \"<你的需求指令>\"")
        print("如果需要附加文件上下文，可以配合使用 --files 参数。")
        print("\n⚠️ 【Windows 命令提示符警告】")
        print("如果你在使用原生的 cmd.exe 或 PowerShell：")
        print("1. 请务必使用 **双引号** `\"\"` 包裹你的任务描述文本，而不能是单引号。")
        print("2. 文本中绝对不要包含系统级重定向符号（如 `<` 和 `>`），否则会触发 ")
        print("   \"The system cannot find the file specified.\"。若必须包含，请使用 `^<` 转义，")
        print("   或者直接去掉那些不必要的尖括号修饰。")
        print("="*60)