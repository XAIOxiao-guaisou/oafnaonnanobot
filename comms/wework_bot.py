"""
🤖 Nanobot × 企业微信机器人网关 V2 (无需域名备案版)
═══════════════════════════════════════════════════════
由于企业微信强制要求回调域名必须是企业备案主体域名，
ngrok 等第三方域名无法通过验证，故改用以下双模式替代：

【模式1 - 文件投递】（推荐远程使用）
  在任意设备上通过企业微信"文件传输助手"或远程桌面
  向 cmd_inbox.txt 写入一行指令，本服务自动检测并执行。

  指令格式（写入 cmd_inbox.txt 的内容）：
    run 帮我做个高颜值计算器
    learn 学习WebUI高颜值设计规范
    run --project myapp 给计算器加历史记录
    status

【模式2 - Web表单】（局域网内使用）
  访问 http://本机IP:5678  即可通过浏览器提交指令。

启动方式：
  python wework_bot.py                 # 启动服务
  python wework_bot.py --test-push     # 测试推送
  python wework_bot.py --test-push-file # 测试文件推送

完成后自动将 .md 报告推送到企业微信群（走 WXBoot Webhook）。
"""

import os, sys, json, re, time, threading, hashlib, struct, base64, sqlite3
import xml.etree.ElementTree as ET
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import importlib.util
import socket

# ═══════════════════════════════════
# 🔧 路径与全局配置
# ═══════════════════════════════════
COMMS_DIR    = os.path.dirname(os.path.abspath(__file__))   # comms/
PROJECT_ROOT = os.path.abspath(os.path.join(COMMS_DIR, ".."))  # 项目根目录
BRAIN_DIR    = PROJECT_ROOT   # 历史兼容别名

BB_PATH     = os.path.join(PROJECT_ROOT, "engine", "brain_bridge.py")  # 引擎位置
MEMORY_DIR  = os.path.join(PROJECT_ROOT, "memory")
CONFIG_FILE = os.path.join(MEMORY_DIR, "bot_config.json")
LOG_FILE    = os.path.join(PROJECT_ROOT, "wework_bot.log")

# 从环境变量读取 Webhook 完整 URL
WEBHOOK_URL = os.environ.get("WXBoot", "")

def _extract_key(url):
    """从完整 Webhook URL 中提取 key 参数"""
    try:
        q = parse_qs(urlparse(url).query)
        return q.get("key", [""])[0]
    except:
        return ""

WEBHOOK_KEY = _extract_key(WEBHOOK_URL)

# ═══════════════════════════════════
# 📤 推送消息函数
# ═══════════════════════════════════
def _post_json(payload: dict) -> dict:
    """向企业微信 Webhook 发送 JSON 消息"""
    import urllib.request
    if not WEBHOOK_URL:
        _log("❌ 推送失败：环境变量 WXBoot 未设置！")
        return {"errcode": -1, "errmsg": "WXBoot not set"}
    try:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        req  = urllib.request.Request(WEBHOOK_URL, data=data,
                                      headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read().decode())
    except Exception as e:
        _log(f"❌ Webhook 推送异常: {e}")
        return {"errcode": -1, "errmsg": str(e)}

def push_text(content: str):
    """推送纯文本消息"""
    # 企业微信单条最大 4096 字节，超长自动截断
    content = content[:4000] + ("..." if len(content) > 4000 else "")
    return _post_json({"msgtype": "text", "text": {"content": content}})

def push_markdown(content: str):
    """推送 Markdown 格式消息"""
    content = content[:4000] + ("..." if len(content) > 4000 else "")
    return _post_json({"msgtype": "markdown", "markdown": {"content": content}})

def push_file(file_path: str) -> bool:
    """上传文件并发送文件消息（用于推送 .md 报告）"""
    import urllib.request
    if not WEBHOOK_KEY:
        _log("❌ 文件上传失败：无法从 WXBoot 提取 key")
        return False
    if not os.path.exists(file_path):
        _log(f"❌ 文件不存在: {file_path}")
        return False

    upload_url = f"https://qyapi.weixin.qq.com/cgi-bin/webhook/upload_media?key={WEBHOOK_KEY}&type=file"
    filename   = os.path.basename(file_path)
    file_size  = os.path.getsize(file_path)

    # 构造 multipart/form-data
    boundary = "----NanobotBoundary7788"
    with open(file_path, "rb") as f:
        file_content = f.read()

    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="media"; filename="{filename}"; filelength={file_size}\r\n'
        f"Content-Type: application/octet-stream\r\n\r\n"
    ).encode() + file_content + f"\r\n--{boundary}--\r\n".encode()

    try:
        req = urllib.request.Request(
            upload_url, data=body,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            resp = json.loads(r.read().decode())
        if resp.get("errcode") != 0:
            _log(f"❌ 文件上传失败: {resp}")
            return False
        media_id = resp["media_id"]
        result = _post_json({"msgtype": "file", "file": {"media_id": media_id}})
        _log(f"📤 文件推送结果: {result}")
        return result.get("errcode") == 0
    except Exception as e:
        _log(f"❌ 文件上传异常: {e}")
        return False

# ═══════════════════════════════════
# 🧠 指令解析
# ═══════════════════════════════════
def parse_command(raw_text: str, bot_name: str = "机器人") -> dict | None:
    """
    解析指令文本。
    支持格式：run 帮我开发一个扫雷小游戏 / learn 学习WebUI最佳实践 / status
    """
    text = raw_text.strip()
    if not text:
        return None

    # 解析 mode
    mode = "run"
    if text.lower().startswith("learn ") or text.lower() == "learn":
        mode = "learn"
        text = text[5:].strip()
    elif text.lower().startswith("run ") or text.lower() == "run":
        mode = "run"
        text = text[3:].strip()

    # 解析 --project
    project = None
    proj_m = re.search(r'--project\s+(\S+)', text)
    if proj_m:
        project = re.sub(r'[<>:"/\\|?*\[\]\s]', '', proj_m.group(1))
        text = text.replace(proj_m.group(0), "").strip()

    # 特殊指令
    if text.lower() in ("status", "状态", "帮助", "help"):
        return {"cmd": text.lower(), "mode": None, "project": None, "task": None}

    if not text:
        return None

    return {"cmd": "run", "mode": mode, "project": project, "task": text}

# ═══════════════════════════════════
# 🗄️ 持久化任务队列 (SQLite 磁盘落盘 — 崩溃/重启恢复)
# ═══════════════════════════════════
TASK_QUEUE_DB = os.path.join(MEMORY_DIR, "task_queue.db")

class PersistentTaskQueue:
    """SQLite 磁盘队列：任务状态 Pending → Running → Done/Failed。
    即使宿主机断电重启，Pending 任务也可自动恢复。"""
    def __init__(self, db_path: str):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS tasks (
                    id        INTEGER PRIMARY KEY AUTOINCREMENT,
                    cmd_json  TEXT    NOT NULL,
                    from_user TEXT    NOT NULL,
                    status    TEXT    NOT NULL DEFAULT 'pending',
                    created   TEXT    NOT NULL,
                    updated   TEXT
                )
            ''')
            conn.commit()
        # 将上次崩溃时卡在 running 状态的任务重置为 pending，自动断点恢复
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("UPDATE tasks SET status='pending' WHERE status='running'")
            conn.commit()

    def enqueue(self, cmd_info: dict, from_user: str) -> int:
        with sqlite3.connect(self.db_path) as conn:
            cur = conn.execute(
                "INSERT INTO tasks (cmd_json, from_user, status, created) VALUES (?, ?, 'pending', ?)",
                (json.dumps(cmd_info, ensure_ascii=False), from_user, time.strftime('%Y-%m-%d %H:%M:%S'))
            )
            conn.commit()
            return cur.lastrowid

    def get_next_pending(self):
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT id, cmd_json, from_user FROM tasks WHERE status='pending' ORDER BY id LIMIT 1"
            ).fetchone()
        if row:
            return row[0], json.loads(row[1]), row[2]
        return None, None, None

    def update_status(self, task_id: int, status: str):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "UPDATE tasks SET status=?, updated=? WHERE id=?",
                (status, time.strftime('%Y-%m-%d %H:%M:%S'), task_id)
            )
            conn.commit()

    def pending_count(self) -> int:
        with sqlite3.connect(self.db_path) as conn:
            return conn.execute("SELECT COUNT(*) FROM tasks WHERE status='pending'").fetchone()[0]

_task_queue_db = PersistentTaskQueue(TASK_QUEUE_DB)

# ═══════════════════════════════════
# 🔄 任务执行线程
# ═══════════════════════════════════
_active_task_lock = threading.Lock()
_active_task_info = {"running": False, "task": "", "start_time": None}

def _run_task_thread(cmd_info: dict, from_user: str, task_db_id: int = None):
    """在独立线程中执行 monster_flow，完成后推送报告，并更新持久化队列状态。"""
    global _active_task_info

    task    = cmd_info["task"]
    mode    = cmd_info["mode"]
    project = cmd_info.get("project")

    with _active_task_lock:
        _active_task_info = {"running": True, "task": task, "start_time": time.time()}
    if task_db_id:
        _task_queue_db.update_status(task_db_id, 'running')

    push_markdown(
        f"## 🚀 任务已接收\n"
        f"> **来自**: {from_user}\n"
        f"> **模式**: `{mode}`\n"
        f"> **项目**: `{project or '临时沙盒'}`\n\n"
        f"**指令**：{task[:200]}\n\n"
        f"_正在执行，完成后自动推送报告..._"
    )

    # 动态加载 brain_bridge 的 monster_flow
    try:
        bb_path = BB_PATH
        spec    = importlib.util.spec_from_file_location("brain_bridge", bb_path)
        bb      = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bb)

        start = time.time()
        result = bb.monster_flow(
            task,
            project_dir=PROJECT_ROOT,
            project_name=project,
            mode=mode
        )
        elapsed = time.time() - start

        # 检索任务生成的 .md 报告（learn 模式会生成）
        md_file = None
        md_match = re.search(r'[\u4e00-\u9fa5a-zA-Z0-9_\-]+\.md', task)
        if md_match:
            candidate = os.path.join(PROJECT_ROOT, md_match.group(0))
            if os.path.exists(candidate):
                md_file = candidate
        # 通用搜索：最近修改的 .md
        if not md_file:
            for f in os.listdir(PROJECT_ROOT):
                if f.endswith(".md") and f not in ("README.md",):
                    full = os.path.join(PROJECT_ROOT, f)
                    if time.time() - os.path.getmtime(full) < 300:
                        md_file = full
                        break

        status_emoji = "✅" if result else "❌"
        summary = (
            f"## {status_emoji} 任务完成\n"
            f"> **耗时**: {elapsed:.0f}s | **状态**: {'成功' if result else '失败'}\n"
            f"> **指令**: {task[:100]}...\n"
        )
        push_markdown(summary)
        if task_db_id:
            _task_queue_db.update_status(task_db_id, 'done' if result else 'failed')

        if md_file:
            _log(f"📤 推送学习报告: {md_file}")
            push_file(md_file)

    except Exception as e:
        _log(f"💥 任务线程异常: {e}")
        push_markdown(f"## ❌ 任务异常\n```\n{str(e)[:500]}\n```")
        if task_db_id:
            _task_queue_db.update_status(task_db_id, 'failed')
    finally:
        with _active_task_lock:
            _active_task_info = {"running": False, "task": "", "start_time": None}

def _queue_worker_loop():
    """后台守护线程：持续消费 SQLite 持久化队列中的 Pending 任务。"""
    _log("🗄️ [持久化队列] 后台工作线程启动（断点恢复模式）")
    while True:
        try:
            with _active_task_lock:
                is_running = _active_task_info["running"]
            if not is_running:
                task_id, cmd_info, from_user = _task_queue_db.get_next_pending()
                if task_id is not None:
                    _log(f"📤 [队列消费] 取出任务 #{task_id}: {cmd_info.get('task', '')[:60]}")
                    _run_task_thread(cmd_info, from_user, task_db_id=task_id)
        except Exception as e:
            _log(f"⚠️ 队列工作线程异常: {e}")
        time.sleep(2)

# ═══════════════════════════════════
# �🌐 模式2: 本地 Web 控制台 (支持 Ngrok 远程)
# ═══════════════════════════════════
ACCESS_CODE = "666888" # 默认安全访问码，可在 config 中修改

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Nanobot 手机控制台</title>
    <style>
        body { font-family: -apple-system, system-ui, sans-serif; max-width: 500px; margin: 20px auto; padding: 15px; background: #f0f2f5; color: #1c1e21; }
        .box { background: white; padding: 25px; border-radius: 16px; box-shadow: 0 8px 24px rgba(0,0,0,0.1); }
        h2 { color: #1a73e8; margin-bottom: 20px; font-weight: 600; text-align: center; }
        .row { margin-bottom: 15px; }
        label { display: block; margin-bottom: 8px; font-size: 14px; color: #5f6368; font-weight: 500; }
        input[type="text"], textarea { 
            width: 100%; border: 1.5px solid #dadce0; border-radius: 8px; font-size: 16px; 
            box-sizing: border-box; padding: 12px; transition: border-color 0.2s;
        }
        input:focus, textarea:focus { border-color: #1a73e8; outline: none; }
        textarea { height: 120px; resize: none; }
        button { 
            background: #1a73e8; color: white; border: none; padding: 14px; font-size: 17px; 
            border-radius: 8px; cursor: pointer; font-weight: 600; width: 100%; margin-top: 10px;
            box-shadow: 0 4px 6px rgba(26, 115, 232, 0.2);
        }
        button:active { transform: scale(0.98); }
        .help { padding: 15px; background: #f8f9fa; border-radius: 8px; margin-top: 25px; font-size: 13px; color: #666; line-height: 1.5; }
        code { background: #e8eaed; padding: 2px 5px; border-radius: 4px; color: #202124; font-family: monospace; }
        .msg { padding: 12px; border-radius: 8px; margin-bottom: 20px; text-align: center; font-weight: 500; font-size: 14px; display: none;}
        .msg.success { background: #e6f4ea; color: #137333; display: block; border: 1px solid #ceead6;}
        .msg.error { background: #fce8e6; color: #c5221f; display: block; border: 1px solid #fad2cf;}
    </style>
</head>
<body>
    <div class="box">
        <h2>🤖 远程控制台</h2>
        {alert_html}
        <form method="POST" action="/submit">
            <div class="row">
                <label>访问口令</label>
                <input type="text" name="code" placeholder="输入控制台口令" required>
            </div>
            <div class="row">
                <label>发送指令</label>
                <textarea name="instruction" placeholder="run 帮我开发一个扫雷小游戏\nlearn 学习WebUI最佳实践\nstatus" required></textarea>
            </div>
            <button type="submit">立即下达</button>
        </form>
        <div class="help">
            💡 <b>温馨提示：</b><br>
            • 任务提交成功后，手机可以关闭此页面。<br>
            • Nanobot 执行完毕后，<b>自动推送到企业微信群</b>。<br>
            • 默认口令在 <code>bot_config.json</code> 中。
        </div>
    </div>
</body>
</html>"""

class WebConsoleHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass # 静默访问日志
        
    def _send_html(self, alert_html=""):
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.end_headers()
        html = HTML_TEMPLATE.replace("{alert_html}", alert_html)
        self.wfile.write(html.encode("utf-8"))

    def _json_resp(self, code: int, data: dict):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == '/':
            self._send_html()
        elif self.path == '/api/status':
            # JSON 状态端点，供手机 curl/App 查询
            with _active_task_lock:
                info = _active_task_info.copy()
            resp = {
                "running": info["running"],
                "task": info.get("task", "")[:100],
                "elapsed_s": int(time.time() - info["start_time"]) if info["running"] and info["start_time"] else 0,
                "pending_count": _task_queue_db.pending_count()
            }
            body = json.dumps(resp, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        cfg = load_config()
        valid_code = str(cfg.get("access_code", ACCESS_CODE))

        # ─── JSON API 端点（手机 curl / App 接入）────────────────
        if self.path == '/api/submit':
            try:
                length = int(self.headers.get('Content-Length', 0))
                body = json.loads(self.rfile.read(length).decode('utf-8'))
                if body.get('code', '') != valid_code:
                    self._json_resp(403, {"error": "口令错误"}); return
                instruction = body.get('task', '').strip()
                if not instruction:
                    self._json_resp(400, {"error": "task 字段不能为空"}); return
                cmd = parse_command(instruction, bot_name="")
                if not cmd or cmd['cmd'] != 'run':
                    self._json_resp(400, {"error": "无效指令，支持 run/learn + 任务文本"}); return
                task_id = _task_queue_db.enqueue(cmd, body.get('from', 'API'))
                _log(f"📥 [API 入队] 任务 #{task_id}: {instruction[:60]}")
                self._json_resp(200, {"status": "queued", "task_id": task_id,
                                      "pending": _task_queue_db.pending_count()})
            except Exception as e:
                self._json_resp(500, {"error": str(e)})
            return

        # ─── HTML 表单端点（浏览器 Web 控制台）───────────────────
        if self.path == '/submit':
            try:
                length = int(self.headers.get('Content-Length', 0))
                body = self.rfile.read(length).decode('utf-8')
                from urllib.parse import parse_qs
                post_data = parse_qs(body)

                code = post_data.get('code', [''])[0].strip()
                instruction = post_data.get('instruction', [''])[0].strip()

                if code != valid_code:
                    self._send_html('<div class="msg error">访问口令错误！</div>')
                    return

                if not instruction:
                    self._send_html('<div class="msg error">指令不能为空！</div>')
                    return

                _log(f"🌐 [远程控制台] 收到指令: {instruction[:100]}")
                cmd = parse_command(instruction, bot_name="")

                if cmd:
                    if cmd["cmd"] == "status":
                        with _active_task_lock:
                            info = _active_task_info.copy()
                        pending = _task_queue_db.pending_count()
                        if info["running"]:
                            self._send_html(f'<div class="msg success">正在执行：{info["task"][:40]}... (已运行{int(time.time() - info["start_time"])}s)，队列中还有 {pending} 个任务。</div>')
                        else:
                            self._send_html(f'<div class="msg success">当前空闲，队列中有 {pending} 个待执行任务。</div>')
                    else:
                        task_id = _task_queue_db.enqueue(cmd, "Web控制台")
                        _log(f"📥 [Web 入队] 任务 #{task_id}: {instruction[:60]}")
                        self._send_html(f'<div class="msg success">✅ 成功！任务 #{task_id} 已加入持久化队列。Nanobot 执行完毕后自动推送报告。</div>')
                else:
                    self._send_html('<div class="msg error">无效指令。支持 run/learn/status</div>')
            except Exception as e:
                self._send_html(f'<div class="msg error">提交异常: {e}</div>')

# ═══════════════════════════════════
# � 配置加载
# ═══════════════════════════════════
def load_config():
    default = {
        "token": "",               # 企业微信自建应用 → 接收消息 Token
        "encoding_aes_key": "",    # EncodingAESKey（43位，不含=）
        "corp_id": "",             # 企业 CorpID
        "listen_port": 5678,
        "allowed_users": [],       # 白名单userID，空列表=不限制
        "bot_name": "机器人",        # 用于日志显示
        "ngrok_authtoken": "",     # ngrok 认证 token，用于远程访问
        "access_code": ACCESS_CODE # 远程控制台访问口令
    }
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            default.update(cfg)
        except Exception as e:
            _log(f"⚠️ 配置读取失败: {e}")
    else:
        os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(default, f, indent=4, ensure_ascii=False)
        _log(f"📝 已生成配置模板: {CONFIG_FILE}，请填写后重启。")
    return default

def _log(msg):
    ts = time.strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except: pass
# ═══════════════════════════════════
#  模式1: 文件投递监控 (cmd_inbox.txt)
# ═══════════════════════════════════
INBOX_FILE = os.path.join(PROJECT_ROOT, "cmd_inbox.txt")

def _monitor_inbox_thread():
    """实时监控 cmd_inbox.txt，发现新指令则执行并清空"""
    _log(f"📁 [模式1] 启动文件监控: {INBOX_FILE}")
    if not os.path.exists(INBOX_FILE):
        with open(INBOX_FILE, "w", encoding="utf-8") as f:
            f.write("")  # 创建空文件
    
    while True:
        try:
            if os.path.exists(INBOX_FILE) and os.path.getsize(INBOX_FILE) > 0:
                with open(INBOX_FILE, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                if content:
                    _log(f"📥 [文件捕获] 收到指令: {content[:100]}")
                    # 清空文件，表示已受理
                    with open(INBOX_FILE, "w", encoding="utf-8") as f:
                        f.write("")
                    
                    cmd = parse_command(content, bot_name="") # 文件投递不需要 @机器人
                    if cmd:
                        if cmd["cmd"] == "status":
                            with _active_task_lock:
                                info = _active_task_info.copy()
                            if info["running"]:
                                elapsed = int(time.time() - info["start_time"])
                                push_text(f"⚙️ 正在执行任务（已运行 {elapsed}s）：\n{info['task'][:200]}")
                            else:
                                push_text("💤 当前没有正在运行的任务。")
                        else:
                            with _active_task_lock:
                                if _active_task_info["running"]:
                                    push_text(f"⚠️ 忽略文件指令：当前已有任务在运行。\n正在运行：{_active_task_info['task'][:100]}")
                                else:
                                    t = threading.Thread(target=_run_task_thread, args=(cmd, "cmd_inbox.txt"), daemon=True)
                                    t.start()
        except Exception as e:
            _log(f"⚠️ 文件监控异常: {e}")
        
        time.sleep(2)  # 每 2 秒轮询一次

# ═══════════════════════════════════
# 🚀 启动入口
# ═══════════════════════════════════
def serve(cfg: dict):
    port = cfg.get("listen_port", 5678)
    
    _log("=" * 60)
    _log("🤖 Nanobot 远程控制网关 (V2)")
    _log(f"🔑 Webhook 推送: {'已配置 ✅' if WEBHOOK_URL else '❌ 未设置 WXBoot'}")
    _log("=" * 60)
    
    # 启动文件监控
    threading.Thread(target=_monitor_inbox_thread, daemon=True).start()
    # 启动持久化队列后台工作线程
    threading.Thread(target=_queue_worker_loop, daemon=True).start()
    
    # 自动启动 pyngrok 穿透（用于手机跨外网访问控制台）
    public_url = f"http://localhost:{port}"
    try:
        from pyngrok import ngrok, conf
        ngrok_token = cfg.get("ngrok_authtoken")
        if ngrok_token:
            conf.get_default().auth_token = ngrok_token
        
        _log("📡 正在建立手机访问隧道...")
        tunnel = ngrok.connect(port, "http")
        public_url = tunnel.public_url.replace("http://", "https://")
        
        _log(f"📱 [手机远程可用] 访问地址:")
        _log(f"   ➜  {public_url}")
        _log("")
        _log(f"🔑 访问口令 : {cfg.get('access_code', ACCESS_CODE)}")
        
        # 将远程控制台地址推送到微信群，方便手机点击
        push_markdown(
            f"## � 手机远程控制中心已启动\n"
            f"点击下方链接，从手机下达训练指令：\n"
            f"[点击进入控制台]({public_url})\n\n"
            f"**访问口令**：`{cfg.get('access_code', ACCESS_CODE)}`"
        )
    except Exception as e:
        _log(f"⚠️ 穿透启动失败: {e}")
        _log(f"   请通过局域网地址访问: http://{socket.gethostbyname(socket.gethostname())}:{port}")

    _log("=" * 60)
    server = HTTPServer(("0.0.0.0", port), WebConsoleHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        _log("\n👋 网关服务已停止。")
        try:
            from pyngrok import ngrok
            ngrok.kill()
        except: pass


def cmd_test_push():
    """测试推送到群"""
    _log("🧪 发送测试消息到企业微信群...")
    result = push_markdown(
        "## 🤖 Nanobot 网关 V2 测试\n"
        "> Webhook 推送配置成功！✅\n\n"
        "如果你看到了这条消息，说明推送通道非常顺畅。\n"
        "现在你可以通过**Web控制台**或者编辑 `cmd_inbox.txt` 来下发任务了。"
    )
    if result.get("errcode") == 0:
        _log("✅ 推送成功！请查看企业微信群。")
    else:
        _log(f"❌ 推送失败: {result}")

def cmd_test_push_file():
    """测试文件推送"""
    test_md = os.path.join(PROJECT_ROOT, "_bot_test_report.md")
    with open(test_md, "w", encoding="utf-8") as f:
        f.write("# 测试报告\n\n这是 Nanobot 机器人的测试文件推送。\n\n- 时间: " + time.strftime("%Y-%m-%d %H:%M:%S"))
    _log(f"🧪 上传测试文件: {test_md}")
    ok = push_file(test_md)
    _log("✅ 文件推送成功！" if ok else "❌ 文件推送失败。")
    os.remove(test_md)

def cmd_setup():
    print("""
╔══════════════════════════════════════════════════════╗
║         Nanobot 无需回调版 网关配置向导              ║
╚══════════════════════════════════════════════════════╝

因为企业微信要求 Webhook 回调必须使用已备案的企业域名，
我们彻底移除了这部分限制！现在你可以零配置启动网关：

【第一步】确保环境变量存在
  必须配置 WXBoot 环境变量（企业微信群机器人的 Webhook）。
  可运行 python wework_bot.py --test-push 验证推送是否成功。

【第二步】启动网关
  执行命令: python wework_bot.py

【第三步】下发指令 (双通道)
  通道A: 直接用浏览器访问 http://你的电脑IP:5678 提交指令。
  通道B: 在 Nanobot 根目录新建或修改 cmd_inbox.txt，写入指令即可触发。

  指令示例：run 帮我开发一个扫雷小游戏
""")


if __name__ == "__main__":
    cfg = load_config()

    if "--test-push" in sys.argv:
        cmd_test_push()
    elif "--test-push-file" in sys.argv:
        cmd_test_push_file()
    elif "--setup" in sys.argv:
        cmd_setup()
    else:
        serve(cfg)
