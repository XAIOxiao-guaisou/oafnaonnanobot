"""
分段翻译 README.md 和 SECURITY.md 到中文
用法： venv\Scripts\python.exe translate_docs.py
"""
import os
import sys
import time
import asyncio
from litellm import acompletion

DEEPSEEK_KEY = None  # 从 .env 读取
ENV_FILE = os.path.join(os.path.dirname(__file__), '.env')
if os.path.exists(ENV_FILE):
    for line in open(ENV_FILE, encoding='utf-8'):
        line = line.strip()
        if line.startswith('DEEPSEEK_API_KEY='):
            DEEPSEEK_KEY = line.split('=', 1)[1].strip()
            break

if not DEEPSEEK_KEY:
    DEEPSEEK_KEY = os.environ.get('DEEPSEEK_API_KEY')

if not DEEPSEEK_KEY:
    print('[错误] 未找到 DEEPSEEK_API_KEY，请在 .env 文件里填写。')
    sys.exit(1)

CHUNK_SIZE = 4000  # 每次最多翻译4000字符，避免超时

async def translate_chunk(text: str, chunk_index: int, total: int) -> str:
    """翻译单个块"""
    print(f'  [第 {chunk_index+1}/{total} 块] 翻译中 ({len(text)} 字符)...')
    for retry in range(3):
        try:
            response = await acompletion(
                model='deepseek/deepseek-chat',
                messages=[
                    {
                        'role': 'system',
                        'content': (
                            '你是一个专业的IT技术翻译。将以下 Markdown 文档片段翻译成地道的中文。'
                            '保持一切 Markdown 格式完全不变，包括代码块、链接、HTML 标签、表格等。'
                            '直接输出翻译结果，不要任何额外说明。'
                            '对于命令行指令和代码块内容，不要翻译代码，只翻译注释和说明文字。'
                        )
                    },
                    {'role': 'user', 'content': text}
                ],
                api_key=DEEPSEEK_KEY,
                api_base='https://api.deepseek.com/v1',
                timeout=180
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f'  [第 {chunk_index+1} 块] 第 {retry+1} 次失败: {e}')
            if retry < 2:
                await asyncio.sleep(5)
    return text  # 翻译失败返回原文


def split_by_sections(text: str, chunk_size: int = CHUNK_SIZE) -> list[str]:
    """按 Markdown 标题或段落切块，避免截断代码块"""
    chunks = []
    current = []
    current_len = 0
    in_code_block = False

    for line in text.split('\n'):
        if line.strip().startswith('```'):
            in_code_block = not in_code_block

        # 如果当前块超过阈值，并且不在代码块内，且遇到新标题
        if (
            current_len > chunk_size
            and not in_code_block
            and line.startswith('#')
        ):
            chunks.append('\n'.join(current))
            current = []
            current_len = 0

        current.append(line)
        current_len += len(line) + 1

    if current:
        chunks.append('\n'.join(current))

    return chunks


async def translate_file(src: str, dst: str):
    """翻译整个文档文件"""
    print(f'\n🚀 开始翻译: {src}')
    text = open(src, encoding='utf-8').read()
    chunks = split_by_sections(text)
    print(f'   已切分为 {len(chunks)} 块，逐块翻译...')

    translated_parts = []
    for i, chunk in enumerate(chunks):
        result = await translate_chunk(chunk, i, len(chunks))
        translated_parts.append(result)
        await asyncio.sleep(1)  # 防止速率限制

    output = '\n'.join(translated_parts)
    with open(dst, 'w', encoding='utf-8') as f:
        f.write(output)
    print(f'✅ 完成！已写入: {dst}')


async def main():
    await translate_file('README_en.md', 'README.md')
    await translate_file('SECURITY_en.md', 'SECURITY.md')
    print('\n🎉 全部翻译完成！')

asyncio.run(main())
