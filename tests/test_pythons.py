import os, sys, subprocess

def discover_pythons():
    pythons = set()
    pythons.add(sys.executable)
    
    # 尝试各种可能的命令
    commands = [
        "where python",
        "where python3",
        "py -3.9 -c \"import sys; print(sys.executable)\"",
        "py -3.10 -c \"import sys; print(sys.executable)\"",
        "py -3.11 -c \"import sys; print(sys.executable)\"",
        "py -3.12 -c \"import sys; print(sys.executable)\""
    ]
    
    for cmd in commands:
        try:
            out = subprocess.check_output(cmd, shell=True, text=True, stderr=subprocess.DEVNULL)
            for line in out.strip().splitlines():
                p = line.strip()
                if os.path.exists(p) and p.endswith('.exe'):
                    pythons.add(os.path.abspath(p))
        except Exception:
            pass
            
    # 常见的固定路径
    common_paths = [
        r"C:\Python39\python.exe",
        r"C:\Python310\python.exe", 
        r"C:\Python311\python.exe",
        r"C:\Python312\python.exe",
        r"C:\Users\Administrator\AppData\Local\Programs\Python\Python310\python.exe",
        r"C:\Users\Administrator\AppData\Local\Programs\Python\Python311\python.exe"
    ]
    for p in common_paths:
        if os.path.exists(p):
            pythons.add(os.path.abspath(p))
            
    print("Found Python Executables:")
    for p in pythons:
        print(" -", p)

if __name__ == "__main__":
    discover_pythons()
