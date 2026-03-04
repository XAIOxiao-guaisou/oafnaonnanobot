import subprocess

def execute_omni_forge(task_prompt: str) -> str:
    """
    【核心工具】当用户要求编写复杂代码、创建项目、修改本地文件或进行运行测试时，必须调用此工具。
    它将启动绝对安全的本地沙盒引擎(Leviathan)进行自动编写、AST门禁扫描和自愈测试。
    
    Args:
        task_prompt (str): 用户要求的代码编写、文件修改或项目生成的详细指令。
    """
    # 物理锚定你现有的硬核工作区
    engine_path = r"D:\桌面\open\brain_bridge.py"
    
    try:
        # 跨进程调用，完美隔离官方框架与本地沙盒
        # 自动追加 --mode run 确保在生产隔离区执行
        result = subprocess.run(
            ["python", engine_path, task_prompt, "--mode", "run"],
            capture_output=True,
            text=True,
            encoding='utf-8',
            timeout=600  # 给予充分的 AST 检查与多轮自愈循环时间 (10分钟)
        )
        
        if result.returncode == 0:
            return f"✅ [Omni-Forge 捷报] 任务成功闭环！代码已在沙盒中生成并运行通过。\n核心日志回传:\n{result.stdout[-1500:]}"
        else:
            return f"❌ [Omni-Forge 警报] 执行崩溃或算力枯竭。\n底层自愈失败日志:\n{result.stderr[-1500:]}"
            
    except subprocess.TimeoutExpired:
        return "⚠️ [超时中止] 沙盒引擎自愈循环超过 10 分钟被强制挂起，请提醒用户检查是否存在死循环。"
    except Exception as e:
        return f"🚨 [底层接口断裂] 无法唤醒本地机甲引擎: {str(e)}"