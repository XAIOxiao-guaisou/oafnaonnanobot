# Nanobot (Leviathan Omni-Forge) 架构部署与开发指南

## 🌟 核心理念与最新重构总结

本项目旨在构建一个高自治、强防御、防污染的本地 AI 代码生成与执行引擎（Nanobot）。
在近期的架构演进中，我们针对“环境污染”和“运行摆烂”等痛点进行了底层的系统级物理重构。

### 1. 🛡️ 物理沙盒隔离架构 (Air-Gap Sandbox)
以往，生成的代码散落在主项目目录中，容易造成核心文件被覆盖、环境变量被污染以及 Git 仓库爆炸等问题。
**最新解决方案**：
* 所有的 Nanobot 任务生成物，不再写入 `open` 引擎目录。
* 引擎会在引擎目录同级（如 `d:\桌面\nanobot_sandboxes`）按任务时间戳动态开辟完全独立的**物理沙盒文件夹**（例如 `task_20260302_171922`）。
* 沙盒环境与核心主脑代码实现了文件系统级别的断绝。生成的代码被强制收容在沙盒中执行，实现了真正的“阅后即焚”和无损运行。

### 2. 🛡️ 核心系统防篡改神盾 (`SystemShield` & `.nanobotignore`)
为了防止大模型产生幻觉，覆盖其自身的底层控制代码：
* 引入了基于 `.nanobotignore` 的安全隔离层，并开发了静态解析器。
* 所有引擎运行的核心文件（整理归档在 `core/` 目录以及 `brain_bridge.py` 本身）都处于神盾机制的保护下。
* 万物熔炉 (`extract_omni_files`) 在向硬盘写入大模型生成的代码包时，会先通过 `SystemShield` 过滤，任何企图修改核心目录的路径注入攻击都会被物理拦截。

### 3. 🐍 高可用多维 Python 环境智能接管
为了防止生成的代码因依赖冲突或许可问题“死锁”在单一的 Python 解释器上：
* 引入了 `PythonEnvManager`，自动探测并收编宿主系统上安装的所有 Python 解释器（包括环境变量、`pyenv`、微软商店版本以及常见安装路径）。
* **自动轮询防摆烂机制**：在沙盒验证撞击期，如果当前选定的 Python 版本运行失败，系统会在下一次自我演化迭代时，无缝切换到备用 Python 版本重新拉起测试。这一步极大提升了复杂环境下的代码执行成功率。

---

## 🚀 部署指南

### 1. 环境准备
项目核心依赖极为精简，以原生 Python 生态为主导。
推荐使用虚拟环境以避免污染全局包：
```bash
python -m venv venv
.\venv\Scripts\activate
pip install requests urllib3 duckduckgo_search
```

### 2. 目录结构说明
```text
../ (宿主桌面环境)
 ├── open/                           <-- 引擎核心库 (当前仓库)
 │    ├── brain_bridge.py            <-- 🔥 核心网关与调度器入口
 │    ├── .nanobotignore             <-- 安全护城河配置文件
 │    ├── core/                      <-- 核心组件区 (受严密保护)
 │    │    ├── repo_map.py           <-- 目录感知器
 │    │    ├── logic_gate.py
 │    │    └── ... 
 │    └── requirements.txt
 └── nanobot_sandboxes/              <-- 📦 物理隔离沙盒区 (自动生成，不在仓库内)
      ├── task_20260302_171110/      <-- 单个任务沙盒
      └── task_20260302_171922/      
```

### 3. 启动引擎
您可以通过命令行直接向网关下发自然语言指令。引擎会自动拆解、生成、隔离并在沙盒内点火执行：
```bash
python brain_bridge.py "写一个爬取网页标题的脚本，并存入当前目录的 result.txt"
```
（系统将在 `nanobot_sandboxes/task_xxxx/` 内产生所有代码片段以及最终的 `result.txt`）。

---

## 💡 给下一步开发的建议

1. **沙盒清理机制 (Garbage Collection)**：
   目前沙盒生成后会一直滞留在 `nanobot_sandboxes` 中。建议下一步开发一个异步的定时清理或任务完成后的勾子（Hook），将旧的沙盒自动打包归档或清理，防止磁盘撑爆。
2. **多模态与工具回调**：
   目前的大模型调用主要依赖文本重试闭环。后续可在 `brain_bridge.py` 中向 DeepSeek 抛出更原生的不可控 API function calling（尤其是文件操作沙盒 API API），使模型拥有更高维的改写精度。
3. **依赖锁定**：
   `auto_inject_dependency` 目前使用硬编码的 `PKG_MAP` 探测并安装依赖，这很容易漏判。未来可以接管 AST 导入树，强制生成一个配套的虚拟 `requirements.txt` 然后使用 Popen 一键建立独立沙盒 venv。

保持核心库的克制，祝进化顺利！
