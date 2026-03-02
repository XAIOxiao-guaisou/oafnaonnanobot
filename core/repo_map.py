import os
import ast

def generate_repo_skeleton(target_dir='.'):
    """
    生成指定目录的代码仓库骨架结构
    
    Args:
        target_dir (str): 目标目录路径，默认为当前目录
    """
    
    def is_python_file(filepath):
        """检查是否为Python文件"""
        return filepath.endswith('.py')
    
    def get_file_info(filepath):
        """获取文件的基本信息"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 解析AST获取更多信息
            try:
                tree = ast.parse(content)
                
                # 统计函数和类
                functions = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
                classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
                
                # 获取导入
                imports = []
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            imports.append(alias.name)
                    elif isinstance(node, ast.ImportFrom):
                        module = node.module or ''
                        for alias in node.names:
                            imports.append(f"{module}.{alias.name}")
                
                return {
                    'lines': len(content.splitlines()),
                    'functions': len(functions),
                    'classes': len(classes),
                    'imports': imports[:5]  # 只显示前5个导入
                }
            except SyntaxError:
                return {'lines': len(content.splitlines()), 'functions': 0, 'classes': 0, 'imports': []}
                
        except Exception:
            return {'lines': 0, 'functions': 0, 'classes': 0, 'imports': []}
    
    def print_directory_structure(startpath, prefix=''):
        """递归打印目录结构"""
        items = []
        
        try:
            items = os.listdir(startpath)
        except PermissionError:
            print(f"{prefix}└── [权限不足]")
            return
        
        # 过滤掉隐藏文件和目录
        items = [item for item in items if not item.startswith('.')]
        items.sort()
        
        for i, item in enumerate(items):
            path = os.path.join(startpath, item)
            is_last = i == len(items) - 1
            
            if os.path.isdir(path):
                # 目录
                print(f"{prefix}{'└── ' if is_last else '├── '}{item}/")
                extension = '    ' if is_last else '│   '
                print_directory_structure(path, prefix + extension)
            else:
                # 文件
                if is_python_file(item):
                    # Python文件显示详细信息
                    file_info = get_file_info(path)
                    print(f"{prefix}{'└── ' if is_last else '├── '}{item} "
                          f"(行数: {file_info['lines']}, "
                          f"函数: {file_info['functions']}, "
                          f"类: {file_info['classes']})")
                    
                    # 显示导入信息（如果有）
                    if file_info['imports']:
                        for imp in file_info['imports']:
                            print(f"{prefix}{'    ' if is_last else '│   '}  ↳ 导入: {imp}")
                else:
                    # 非Python文件
                    print(f"{prefix}{'└── ' if is_last else '├── '}{item}")
    
    print(f"仓库骨架: {os.path.abspath(target_dir)}")
    print("=" * 50)
    
    try:
        print_directory_structure(target_dir)
    except FileNotFoundError:
        print(f"错误: 目录 '{target_dir}' 不存在")
    except Exception as e:
        print(f"错误: {str(e)}")

if __name__ == "__main__":
    # 示例用法
    generate_repo_skeleton()