@echo off
chcp 65001 >nul
title Leviathan Nanobot Controller

:: ⚡ 模式分发器：检测是否为子窗口调用
if "%~1"=="--engine" goto RUN_ENGINE
if "%~1"=="--gateway" goto RUN_GATEWAY

echo ===================================================
echo        启动 Leviathan Nanobot 双脑并发服务
echo ===================================================

cd /d "%~dp0"

:: [第一步] 自动加载根目录的 .env 文件并同步到 nanobot 配置
if exist ".env" (
    echo [信息] 发现 .env 文件，同步 API 密钥到中心...
    venv\Scripts\python.exe -c "import os, json, re; env_path='.env'; cfg_path=os.path.expanduser('~/.nanobot/config.json'); keys={}; [keys.update({m.group(1).lower().replace('_api_key', ''): m.group(2)}) for line in open(env_path, encoding='utf-8') if (m := re.match(r'^([A-Z0-9_]+_API_KEY)\s*=\s*(.+)$', line.strip()))]; cfg=json.load(open(cfg_path, encoding='utf-8')) if os.path.exists(cfg_path) else {'providers': {}}; [cfg.setdefault('providers', {}).setdefault(k, {}).update({'apiKey': v}) for k, v in keys.items()]; json.dump(cfg, open(cfg_path, 'w', encoding='utf-8'), indent=2)"
)

:: [第二步] 环境检查
if not exist "venv\Scripts\activate.bat" (
    echo [错误] 虚拟环境 venv 不存在！请先安装依赖。
    pause
    exit /b 1
)

:: [第三步] 拉起双终端
echo.
echo 🚀 正在并行拉起双脑系统...
echo ---------------------------------------------------
start "🖥️ Nanobot Core Engine" "%~f0" --engine
start "📱 Leviathan Remote Gateway" "%~f0" --gateway
echo ---------------------------------------------------
echo ✅ 双系统已在独立窗口中运行。本窗口 5 秒后关闭。
timeout /t 5 >nul
exit

:: =====================================================
:: 🖥️ 核心引擎逻辑 (子进程)
:: =====================================================
:RUN_ENGINE
title 🖥️ Nanobot Core Engine
cd /d "%~dp0"
call venv\Scripts\activate.bat
:LOOP_ENGINE
echo [%time%] [本地] 正在启动核心服务...
venv\Scripts\nanobot.exe gateway
echo.
echo [清理] 核心引擎退出，强制释放 GPU 显存...
curl -s -X POST http://localhost:11434/api/generate -d "{\"model\": \"qwen3.5:4b\", \"keep_alive\": 0}" >nul 2>&1
echo [警告] 5 秒后尝试重启核心引擎 (按 Ctrl+C 两次可彻底终止)...
timeout /t 5 >nul
goto LOOP_ENGINE

:: =====================================================
:: 📱 远程网关逻辑 (子进程)
:: =====================================================
:RUN_GATEWAY
title 📱 Leviathan Remote Gateway
cd /d "%~dp0\leviathan_engine"
:LOOP_GATEWAY
echo [%time%] [远程] 正在启动企微网关...
"..\venv\Scripts\python.exe" comms\wework_bot.py
echo.
echo [清理] 网关断开，尝试释放 GPU 显存...
curl -s -X POST http://localhost:11434/api/generate -d "{\"model\": \"qwen3.5:4b\", \"keep_alive\": 0}" >nul 2>&1
echo [警告] 5 秒后尝试重启微信网关...
timeout /t 5 >nul
goto LOOP_GATEWAY

