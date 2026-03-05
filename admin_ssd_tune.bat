@echo off
:: ============================================================
:: Nanobot SSD 调优脚本 v1.0
:: 必须右键 -> 以管理员身份运行
:: 执行：系统级 Ollama 环境变量 + pagefile 固定 + SysMain 禁用
:: ============================================================
chcp 65001 >nul
title [管理员] Nanobot SSD 调优脚本

echo ===================================================
echo        Nanobot SSD 调优 - 需要管理员权限执行
echo ===================================================
echo.

:: ── 1. Ollama 系统级环境变量 ─────────────────────────────
echo [1/3] 正在写入 Ollama 系统级环境变量...
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v OLLAMA_NUM_PARALLEL      /t REG_SZ /d "1"   /f >nul
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v OLLAMA_MAX_LOADED_MODELS /t REG_SZ /d "1"   /f >nul
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v OLLAMA_KEEP_ALIVE        /t REG_SZ /d "5m"  /f >nul
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v OLLAMA_FLASH_ATTENTION   /t REG_SZ /d "1"   /f >nul
echo     ✅ Ollama 环境变量写入完成
echo.

:: ── 2. 禁用 SysMain（SuperFetch 后台预读，疯狂吃 SSD）────
echo [2/3] 禁用 SysMain 服务...
sc stop SysMain >nul 2>&1
sc config SysMain start= disabled >nul 2>&1
echo     ✅ SysMain 已停止并禁用（重启后也不会再启动）
echo.

:: ── 3. 固定虚拟内存（pagefile），消除动态扩容写 SSD ──────
echo [3/3] 固定虚拟内存到 4096MB...
:: 先用 wmic 删除现有 pagefile 配置
wmic computersystem set AutomaticManagedPagefile=False >nul 2>&1
wmic pagefileset delete >nul 2>&1
:: 创建固定大小 pagefile (4096MB Initial = 4096MB Max)
wmic pagefileset create name="C:\pagefile.sys",initialsize=4096,maximumsize=4096 >nul 2>&1
echo     ✅ 虚拟内存已固定为 4096MB（重启后生效）
echo.

echo ===================================================
echo ✅ 全部系统级调优完成！
echo    Ollama 环境变量立即生效（新进程），
echo    虚拟内存固定大小【重启后】完全生效。
echo ===================================================
echo.
pause
