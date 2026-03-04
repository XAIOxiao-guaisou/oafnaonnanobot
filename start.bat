@echo off
chcp 65001 >nul
title Leviathan Nanobot Gateway (V6)
echo ===================================================
echo        启动 Leviathan Nanobot Gateway 服务
echo ===================================================

cd /d "%~dp0"

:: [第一步] 自动加载根目录的 .env 文件并同步到 nanobot 配置
if exist ".env" (
    echo [信息] 发现 .env 文件，正在准备环境变量与配置中心对齐...
    
    :: 提取 .env 中的 Keys 并直接写入到 ~/.nanobot/config.json
    venv\Scripts\python.exe -c "import os, json, re; env_path='.env'; cfg_path=os.path.expanduser('~/.nanobot/config.json'); keys={}; [keys.update({m.group(1).lower().replace('_api_key', ''): m.group(2)}) for line in open(env_path, encoding='utf-8') if (m := re.match(r'^([A-Z0-9_]+_API_KEY)\s*=\s*(.+)$', line.strip()))]; cfg=json.load(open(cfg_path, encoding='utf-8')) if os.path.exists(cfg_path) else {'providers': {}}; [cfg.setdefault('providers', {}).setdefault(k, {}).update({'apiKey': v}) for k, v in keys.items()]; json.dump(cfg, open(cfg_path, 'w', encoding='utf-8'), indent=2)"
    
    echo [信息] 密钥配置已成功桥接至 nanobot 核心。
) else (
    echo [提示] 未发现 .env 文件，将使用系统已有环境变量。
)

echo.

:: [第二步] 检查虚拟环境是否存在
if not exist "venv\Scripts\activate.bat" (
    echo [错误] 虚拟环境 venv 不存在！
    echo 请先运行 "python -m venv venv" 并安装依赖 "pip install -e ."
    pause
    exit /b 1
)

:: 激活虚拟环境
call venv\Scripts\activate.bat

:: [第三步] 检查 nanobot 命令是否可用
if not exist "venv\Scripts\nanobot.exe" (
    echo [错误] 未在虚拟环境中找到 nanobot 命令！
    echo 请确保已在虚拟环境中正确安装项目（例如: pip install -e .）
    pause
    exit /b 1
)

:: [第四步] 无限重启防护盾 — 确保服务全天候待命，意外崩溃后 5 秒自动重连
:RESTART_LOOP
echo.
echo [信息] 正在拉起主脑服务 (nanobot gateway)...
echo [%date% %time%] 引擎启动 >> gateway_crash.log

call venv\Scripts\nanobot.exe gateway

:: 如果程序走到这里，说明进程崩溃或被异常退出（正常 Ctrl+C 会直接关闭窗口）
echo.
echo [警告] ！！！网关服务意外终止 ！！！
echo [%date% %time%] 引擎崩溃，准备重启 >> gateway_crash.log
echo [系统] 5 秒后自动执行神经重连...
timeout /t 5 >nul
goto RESTART_LOOP
