import os
import re
import logging
from pathlib import Path
from typing import List
from datetime import datetime
from fallback_llm import FallbackLLMClient

# ========== 配置参数 ==========
PROJECT_DIR = os.path.abspath(os.path.dirname(__file__))
MONGO2MD_DIR = os.path.join(PROJECT_DIR, 'mongo2md')
MIDDLE_DIR = os.path.join(PROJECT_DIR, 'middle')
PROMPT_MD = os.path.join(PROJECT_DIR, 'prompt.md')
LOG_DIR = os.path.join(PROJECT_DIR, 'logs', 'llm_calls')

# 大模型最大输入 token（以 grok4 为准）
MAX_INPUT_TOKENS = 30000
BATCH_TOKENS = 20000  # 每批输入 token 上限

# ========== 日志配置 ==========
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger("BigModelProcess")

# ========== 工具函数 ==========
def get_latest_mongo_dir():
    """
    获取最新的 mongo_YYYYMMDD 目录
    """
    if not os.path.exists(MONGO2MD_DIR):
        logger.error(f"目录不存在: {MONGO2MD_DIR}")
        return None
    
    # 查找所有 mongo_ 开头的目录
    mongo_dirs = []
    for item in os.listdir(MONGO2MD_DIR):
        item_path = os.path.join(MONGO2MD_DIR, item)
        if os.path.isdir(item_path) and item.startswith('mongo_'):
            mongo_dirs.append(item)
    
    if not mongo_dirs:
        logger.error(f"在 {MONGO2MD_DIR} 中未找到 mongo_ 开头的目录")
        return None
    
    # 按目录名排序，获取最新的
    mongo_dirs.sort(reverse=True)
    latest_dir = mongo_dirs[0]
    latest_path = os.path.join(MONGO2MD_DIR, latest_dir)
    
    logger.info(f"找到最新目录: {latest_path}")
    return latest_path

def estimate_token_count(text: str) -> int:
    """
    粗略估算文本的 token 数量。
    中文每字约 1 token，英文每 4 字母约 1 token。
    """
    zh_count = len(re.findall(r'[\u4e00-\u9fff]', text))
    en_count = len(re.findall(r'[a-zA-Z0-9]', text))
    return zh_count + en_count // 4

def batch_lines_by_token(lines: List[str], max_tokens: int) -> List[List[str]]:
    """
    按 token 数量分批，每批不超过 max_tokens。
    """
    batches, current_batch, current_tokens = [], [], 0
    for line in lines:
        line = line.strip()
        if not line:
            continue
        line_tokens = estimate_token_count(line)
        if current_tokens + line_tokens > max_tokens and current_batch:
            batches.append(current_batch)
            current_batch, current_tokens = [], 0
        current_batch.append(line)
        current_tokens += line_tokens
    if current_batch:
        batches.append(current_batch)
    return batches

def write_prompt_md(prompt: str, response: str, section: str):
    """
    记录 prompt 及 AI 交互内容到 prompt.md
    """
    with open(PROMPT_MD, 'a', encoding='utf-8') as f:
        f.write(f"\n---\n## 章节: {section}\n### Prompt:\n{prompt}\n### Response:\n{response}\n")

def ensure_dir(path: str):
    if not os.path.exists(path):
        os.makedirs(path)

# ========== 章节与文件映射 ==========
CHAPTERS = [
    {
        'section': '一、上海市保险项目招标投标信息汇总',
        'subsections': [
            {
                'title': '1.1 本周招标汇总',
                'file': 'crawResult1.md',
                'table_header': '| 序号 | 项目名称 | 招标人 | 发布日期 | 开标日期 | 预算金额/万元 | 数据来源 |',
                'table_separator': '| --- | --- | --- | --- | --- | --- | --- |',
                'table_format': '| {idx} | {name} | {owner} | {pub_date} | {open_date} | {budget} | {source} |',
            },
            {
                'title': '1.2 本周中标汇总',
                'file': 'crawResult2.md',
                'table_header': '| 序号 | 项目名称 | 招标人 | 中标单位 | 中标时间 | 中标金额/万元 | 数据来源 |',
                'table_separator': '| --- | --- | --- | --- | --- | --- | --- |',
                'table_format': '| {idx} | {name} | {owner} | {winner} | {win_date} | {win_amount} | {source} |',
            },
        ]
    },
    {
        'section': '二、行政处罚情况',
        'subsections': [
            {
                'title': '2.1 总局机关行政处罚',
                'file': 'crawResult3.md',
                'table_header': '| 公司名称 | 主要违法违规行为 | 处罚内容 | 处罚机构 | 处罚日期 | 数据来源 |',
                'table_separator': '| --- | --- | --- | --- | --- | --- |',
                'table_format': '| {company} | {violation} | {punish} | {agency} | {date} | {source} |',
            },
            {
                'title': '2.2 监管局本级行政处罚',
                'file': 'crawResult3.md',
                'table_header': '| 公司名称 | 主要违法违规行为 | 处罚内容 | 处罚机构 | 处罚日期 | 数据来源 |',
                'table_separator': '| --- | --- | --- | --- | --- | --- |',
                'table_format': '| {company} | {violation} | {punish} | {agency} | {date} | {source} |',
            },
            {
                'title': '2.3 监管分局本级行政处罚',
                'file': 'crawResult3.md',
                'table_header': '| 公司名称 | 主要违法违规行为 | 处罚内容 | 处罚机构 | 处罚日期 | 数据来源 |',
                'table_separator': '| --- | --- | --- | --- | --- | --- |',
                'table_format': '| {company} | {violation} | {punish} | {agency} | {date} | {source} |',
            },
        ]
    },
    {
        'section': '三、新产品动态',
        'subsections': [
            {
                'title': '3.1 新产品动态',
                'file': ['crawResult4.md', 'crawResult5.md', 'crawResult6.md'],
                'table_header': '| 序号 | 产品名称 | 发布公司 | 险种 | 产品优势/特点 | 发布时间 | 详情链接 | 数据来源 |',
                'table_separator': '| --- | --- | --- | --- | --- | --- | --- | --- |',
                'table_format': '| {idx} | {product} | {company} | {type} | {advantage} | {pub_date} | {url} | {source} |',
            },
        ]
    },
    {
        'section': '四、行业重要新闻动态',
        'subsections': [
            {
                'title': '4.1 行业新闻',
                'file': ['crawResult4.md', 'crawResult5.md', 'crawResult6.md'],
                'table_header': '',  # 新闻用段落格式
                'table_separator': '',
                'table_format': '',
            },
        ]
    },
    {
        'section': '五、保险公司最新动态',
        'subsections': [
            {
                'title': '5.1 公司动态',
                'file': ['crawResult4.md', 'crawResult5.md', 'crawResult6.md'],
                'table_header': '',
                'table_separator': '',
                'table_format': '',
            },
        ]
    },
]

# ========== 主处理流程 ==========
def process_section(section_idx: int, section_cfg: dict, llm: FallbackLLMClient, data_dir: str):
    """
    处理单个章节，生成 middle/absN.md
    """
    abs_path = os.path.join(MIDDLE_DIR, f'abs{section_idx+1}.md')
    with open(abs_path, 'w', encoding='utf-8') as fout:
        fout.write(f"# {section_cfg['section']}\n\n")
        for sub in section_cfg['subsections']:
            fout.write(f"## {sub['title']}\n\n")
            files = sub['file'] if isinstance(sub['file'], list) else [sub['file']]
            all_lines = []
            for fname in files:
                fpath = os.path.join(data_dir, fname)
                if not os.path.exists(fpath):
                    logger.warning(f"文件不存在: {fpath}")
                    continue
                with open(fpath, 'r', encoding='utf-8') as fin:
                    lines = [line.strip() for line in fin if line.strip()]
                    all_lines.extend(lines)
            
            if not all_lines:
                logger.warning(f"章节 {section_cfg['section']} - {sub['title']} 没有找到数据")
                fout.write("暂无数据\n\n")
                continue
            
            # 分批处理
            batches = batch_lines_by_token(all_lines, BATCH_TOKENS)
            for batch_idx, batch in enumerate(batches):
                prompt = build_prompt(sub, batch)
                logger.info(f"章节: {section_cfg['section']} - {sub['title']} 批次: {batch_idx+1} 调用大模型...")
                response, _, _ = llm._generate_single(prompt, max_tokens=2048)
                # 记录 prompt 和 response
                write_prompt_md(prompt, response, f"{section_cfg['section']} - {sub['title']} - 批次{batch_idx+1}")
                # 写入章节文件
                if sub['table_header']:
                    if batch_idx == 0:
                        fout.write(sub['table_header'] + '\n')
                        fout.write(sub['table_separator'] + '\n')
                    fout.write(response.strip() + '\n')
                else:
                    fout.write(response.strip() + '\n\n')
            fout.write('\n')
    logger.info(f"章节 {section_cfg['section']} 处理完成，输出: {abs_path}")

def build_prompt(sub_cfg: dict, lines: List[str]) -> str:
    """
    构建 prompt，包含表头、示例、数据来源说明等
    """
    # 生成表格型 prompt
    if sub_cfg['table_header']:
        prompt = f"""请根据以下原始数据，按如下表头格式进行总结、分类、摘要，输出 markdown 表格：

{sub_cfg['table_header']}

数据如下：
{chr(10).join(lines)}

请严格按照表头输出，最后一列为数据来源，填写为网址链接。确保表格格式正确，内容清晰易读。"""
    else:
        # 新闻/公司动态等段落型 - 需要生成摘要的情况
        prompt = f"""请对以下内容进行总结、分类、摘要，输出分条或分段 markdown，注明数据来源，数据来源为网址链接。

要求：
1. 摘要内容控制在400字以内
2. 使用清晰的段落结构
3. 重要信息突出显示
4. 数据来源以链接形式提供

数据如下：
{chr(10).join(lines)}"""
    return prompt

# ========== 主入口 ==========
def main():
    ensure_dir(MIDDLE_DIR)
    ensure_dir(LOG_DIR)
    
    # 获取最新的数据目录
    data_dir = get_latest_mongo_dir()
    if not data_dir:
        logger.error("无法找到数据目录，程序退出")
        return
    
    logger.info(f"使用数据目录: {data_dir}")
    
    llm = FallbackLLMClient(PROJECT_DIR)
    # 清空 prompt.md
    with open(PROMPT_MD, 'w', encoding='utf-8') as f:
        f.write('# 本次任务所有 prompt 及 AI 交互记录\n')
    
    for idx, section in enumerate(CHAPTERS):
        process_section(idx, section, llm, data_dir)
    
    logger.info("全部章节处理完成！")

if __name__ == '__main__':
    main() 