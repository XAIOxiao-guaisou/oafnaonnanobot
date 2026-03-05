"""Omni-Forge tool for local sandbox execution."""

import asyncio
import os
import sys
from typing import Any

from nanobot.agent.tools.base import Tool


class OmniForgeTool(Tool):
    """
    【核心工具】当用户要求编写复杂代码、创建项目、修改本地文件或进行运行测试时，必须调用此工具。
    它将启动本地沙盒引擎(Leviathan)进行自动编写、AST门禁扫描和自愈测试。
    """

    @property
    def name(self) -> str:
        return "omni_forge"

    @property
    def description(self) -> str:
        return "调用高度定制的本地 AI 自动化执行代理系统 (Leviathan)，用于处理复杂的代码生成、多文件协作编写、带有自愈功能的代码执行与测试。只要涉及到写代码和改文件，优先使用此工具。"

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "task_prompt": {
                    "type": "string",
                    "description": "精准的任务指令描述"
                }
            },
            "required": ["task_prompt"]
        }

    async def execute(self, task_prompt: str, **kwargs: Any) -> str:
        """Execute the omni forge engine."""
        # 动态推算项目根目录（此文件位于 nanobot/agent/tools/omni_forge.py）
        # 依次向上三层: tools -> agent -> nanobot 包目录 -> 根目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.abspath(os.path.join(current_dir, "..", "..", ".."))
        engine_path = os.path.join(project_root, "leviathan_engine", "brain_bridge.py")

        # 使用 sys.executable 确保使用当前共享 venv 里的 Python，无需绝对路径
        python_executable = sys.executable

        try:
            # 跨进程调用沙盒引擎，追加 --mode run 确保在生产隔离区执行
            process = await asyncio.create_subprocess_exec(
                python_executable, engine_path, task_prompt, "--mode", "run",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            try:
                # 给予充分的 AST 检查与多轮自愈循环时间 (10分钟 = 600秒)
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=600
                )
            except asyncio.TimeoutError:
                process.kill()
                # 跨进程强杀会导致 brain_bridge 的清理钩子失效，这里主动释放显存
                await self._force_release_vram()
                return "⚠️ [超时中止] 沙盒引擎自愈循环超过 10 分钟被强制挂起，请检查是否存在死循环。"

            stdout_text = stdout.decode('utf-8', errors='replace')
            stderr_text = stderr.decode('utf-8', errors='replace')
            
            # 主动兜底释放显存，与 brain_bridge 的清理形成双保险
            await self._force_release_vram()

            if process.returncode == 0:
                stdout_log = stdout_text[-1500:] if len(stdout_text) > 1500 else stdout_text
                return f"✅ [Omni-Forge 捷报] 任务成功闭环！代码已在沙盒中生成并运行通过。\n核心日志回传:\n{stdout_log}"
            else:
                stderr_log = stderr_text[-1500:] if len(stderr_text) > 1500 else stderr_text
                return (
                    f"❌ [Omni-Forge 警报] 执行崩溃或算力枯竭。\n"
                    f"引擎路径: {engine_path}\n"
                    f"底层自愈失败日志:\n{stderr_log}"
                )

        except Exception as e:
            await self._force_release_vram()
            return f"🚨 [底层接口断裂] 无法唤醒本地机甲引擎: {str(e)}，请检查引擎路径 {engine_path} 是否正确。"
            
    async def _force_release_vram(self):
        """物理强制释放 Ollama GPU 显存"""
        try:
            # 兼容异步执行的轻量级 API 调用卸载
            await asyncio.create_subprocess_exec(
                "curl", "-s", "-X", "POST", "http://localhost:11434/api/generate",
                "-d", '{"model": "qwen3.5:4b", "keep_alive": 0}',
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL
            )
        except Exception:
            pass
