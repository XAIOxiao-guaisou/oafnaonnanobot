import os
import ast

def generate_repo_skeleton(target_dir='.'):
    """
    生成指定目录的代码仓库骨架结构并返回字符串
    """
    IGNORE_DIRS = {
        'venv', '.venv', 'env', '.env', 'node_modules', '__pycache__', 
        '.git', '.svn', '.hg', '.idea', '.vscode', '.pytest_cache',
        'dist', 'build', 'nanobot_sandboxes', 'nanobot_projects'
    }
    IGNORE_FILES = {
        'py_env_cache.json', 'nanobot_memory.json', 'project_registry.json',
        'nanobot_monster.log'
    }

    output = []
    output.append(f"仓库骨架: {os.path.abspath(target_dir)}")
    output.append("=" * 50)

    def is_python_file(filepath):
        return filepath.endswith('.py')

    def get_file_info(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            try:
                tree = ast.parse(content)
                functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
                classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
                
                imports = []
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for alias in node.names: imports.append(alias.name)
                    elif isinstance(node, ast.ImportFrom):
                        module = node.module or ''
                        for alias in node.names: imports.append(f"{module}.{alias.name}")
                
                return {
                    'lines': len(content.splitlines()),
                    'functions': len(functions),
                    'classes': len(classes),
                    'imports': imports[:5]
                }
            except SyntaxError:
                return {'lines': len(content.splitlines()), 'functions': 0, 'classes': 0, 'imports': []}
        except Exception:
            return {'lines': 0, 'functions': 0, 'classes': 0, 'imports': []}

    def build_structure(startpath, prefix=''):
        try:
            items = os.listdir(startpath)
        except PermissionError:
            output.append(f"{prefix}└── [权限不足]")
            return
        
        # 过滤掉隐藏文件和被忽略的目录/文件
        items = [
            item for item in items 
            if not item.startswith('.') 
            and item not in IGNORE_DIRS 
            and item not in IGNORE_FILES
        ]
        items.sort()
        
        for i, item in enumerate(items):
            path = os.path.join(startpath, item)
            is_last = i == len(items) - 1
            connector = '└── ' if is_last else '├── '
            
            if os.path.isdir(path):
                output.append(f"{prefix}{connector}{item}/")
                extension = '    ' if is_last else '│   '
                build_structure(path, prefix + extension)
            else:
                if is_python_file(item):
                    file_info = get_file_info(path)
                    output.append(f"{prefix}{connector}{item} (行数: {file_info['lines']}, 函数: {file_info['functions']}, 类: {file_info['classes']})")
                    if file_info['imports']:
                        sub_prefix = '    ' if is_last else '│   '
                        for imp in file_info['imports']:
                            output.append(f"{prefix}{sub_prefix}  ↳ 导入: {imp}")
                else:
                    output.append(f"{prefix}{connector}{item}")

    try:
        build_structure(target_dir)
    except Exception as e:
        output.append(f"错误: {str(e)}")

    result = "\n".join(output)
    return result

if __name__ == "__main__":
    print(generate_repo_skeleton())