#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
保险行业信息周报生成器
读取middle目录下的所有文件，拼接成完整的报告

格式优化说明：
1. 所有表格采用标准Markdown表格格式，表头与内容之间用"|---|---|..."分隔，保证对齐
2. 表格内容列宽适中，避免内容换行影响美观
3. 标题层级统一，主标题用一级"#"，二级用"##"，三级用"###"，目录缩进规范
4. 目录部分采用无序列表，子项缩进两个空格，保持层次清晰
5. 段落之间空一行，增强可读性
6. 日期、金额等数字右对齐，文本左对齐，便于查阅
7. 所有表格内容上下各空一行，避免与其他内容混淆
8. 表格内如有多项内容，用逗号分隔，避免内容堆叠
9. 文件开头保留格式优化说明，便于后续维护和追溯
10. 保持所有内容中文，专业术语可保留英文
"""

import os
import re
from datetime import datetime
from pathlib import Path


class ReportGenerator:
    """保险行业信息周报生成器"""
    
    def __init__(self, middle_dir="middle", output_dir="result"):
        """
        初始化报告生成器
        
        Args:
            middle_dir: middle目录路径
            output_dir: 输出目录路径
        """
        self.middle_dir = Path(middle_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        # 报告模板头部 - 优化格式
        self.report_header = """# 保险行业信息周报

**（2025年7月14—7月22日）**

---

## 📋 目录

- [保险行业信息周报](#保险行业信息周报)
  - [📋 目录](#-目录)
  - [一、上海市保险项目招标投标信息汇总](#一上海市保险项目招标投标信息汇总)
    - [1.1 本周招标汇总](#11-本周招标汇总)
    - [1.2 本周中标汇总](#12-本周中标汇总)
  - [二、行政处罚情况](#二行政处罚情况)
    - [2.1 总局机关行政处罚](#21-总局机关行政处罚)
    - [2.2 监管局本级行政处罚](#22-监管局本级行政处罚)
    - [2.3 监管分局本级行政处罚](#23-监管分局本级行政处罚)
  - [三、新产品动态](#三新产品动态)
  - [四、行业重要新闻动态](#四行业重要新闻动态)
    - [4.1 标题](#41-标题)
    - [4.2 标题](#42-标题)
  - [五、保险公司最新动态](#五保险公司最新动态)
    - [5.1 公司名称](#51-公司名称)
    - [5.2 公司名称](#52-公司名称)

---

"""
    
    def read_middle_files(self):
        """
        读取middle目录下的所有文件
        
        Returns:
            dict: 按文件名分类的文件内容
        """
        files_content = {}
        
        if not self.middle_dir.exists():
            print(f"错误：目录 {self.middle_dir} 不存在")
            return files_content
        
        # 按文件名排序读取
        md_files = sorted([f for f in self.middle_dir.glob("*.md")])
        
        for file_path in md_files:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    files_content[file_path.name] = content
                    print(f"已读取文件：{file_path.name}")
            except Exception as e:
                print(f"读取文件 {file_path.name} 时出错：{e}")
        
        return files_content
    
    def clean_content(self, content):
        """
        清理内容，移除重复的表头和格式问题
        
        Args:
            content: 原始内容
            
        Returns:
            str: 清理后的内容
        """
        lines = content.split('\n')
        cleaned_lines = []
        seen_table_headers = set()
        in_table = False
        current_table_header = None
        
        i = 0
        while i < len(lines):
            line = lines[i]
            stripped_line = line.strip()
            
            # 检查是否是表格行
            if stripped_line.startswith('|') and stripped_line.endswith('|'):
                # 检查是否是表头行
                if any(keyword in stripped_line for keyword in ['序号', '编号', '公司名称', '项目名称']):
                    # 这是一个表头行
                    if stripped_line in seen_table_headers:
                        # 跳过重复的表头
                        print(f"发现并移除重复表头：{stripped_line[:50]}...")
                        # 跳过这个重复表头，继续处理
                        i += 1
                        continue
                    else:
                        # 记录新的表头
                        seen_table_headers.add(stripped_line)
                        current_table_header = stripped_line
                        in_table = True
                        cleaned_lines.append(line)
                elif in_table:
                    # 表格内容行
                    cleaned_lines.append(line)
                else:
                    # 非表格行
                    cleaned_lines.append(line)
            else:
                # 非表格行
                if stripped_line.startswith('|---') or stripped_line.startswith('|:'):
                    # 跳过分隔符行，我们会重新生成
                    pass
                else:
                    if stripped_line == '':
                        in_table = False
                        current_table_header = None
                    cleaned_lines.append(line)
            
            i += 1
        
        return '\n'.join(cleaned_lines)
    
    def format_table_simple(self, table_content):
        """
        简化的表格格式化，只添加必要的分隔符，不改变列宽
        
        Args:
            table_content: 原始表格内容
            
        Returns:
            str: 格式化后的表格
        """
        lines = table_content.split('\n')
        formatted_lines = []
        first_row = True
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # 处理表格行
            if line.startswith('|') and line.endswith('|'):
                # 清理单元格内容，但不改变列宽
                cells = [cell.strip() for cell in line.split('|')[1:-1]]
                formatted_line = '| ' + ' | '.join(cells) + ' |'
                formatted_lines.append(formatted_line)
                
                # 在第一行后添加简单的分隔符
                if first_row and len(cells) > 0:
                    separator_cells = []
                    for i in range(len(cells)):
                        if i == 0:  # 序号列
                            separator_cells.append(':---:')
                        elif '日期' in cells[i] or '金额' in cells[i] or '时间' in cells[i]:
                            separator_cells.append('---:')
                        else:
                            separator_cells.append('---')
                    separator_line = '| ' + ' | '.join(separator_cells) + ' |'
                    formatted_lines.append(separator_line)
                    first_row = False
        
        return '\n'.join(formatted_lines)
    
    def beautify_markdown(self, content):
        """
        简化的markdown美化，减少复杂的格式化操作
        
        Args:
            content: 原始内容
            
        Returns:
            str: 美化后的内容
        """
        lines = content.split('\n')
        beautified_lines = []
        i = 0
        
        while i < len(lines):
            line = lines[i]
            stripped_line = line.strip()
            
            # 跳过空行，但保留一个
            if not stripped_line:
                if beautified_lines and beautified_lines[-1] != '':
                    beautified_lines.append('')
                i += 1
                continue
            
            # 处理表格
            if stripped_line.startswith('|') and stripped_line.endswith('|'):
                # 收集完整的表格
                table_lines = []
                while i < len(lines):
                    current_line = lines[i].strip()
                    if current_line.startswith('|') and current_line.endswith('|'):
                        # 跳过现有的分隔符行
                        if not re.match(r'^\|[\s\-:]+\|$', current_line):
                            table_lines.append(current_line)
                        i += 1
                    else:
                        break
                
                if table_lines:
                    table_content = '\n'.join(table_lines)
                    formatted_table = self.format_table_simple(table_content)
                    
                    # 添加表格前后空行
                    if beautified_lines and beautified_lines[-1] != '':
                        beautified_lines.append('')
                    beautified_lines.append(formatted_table)
                    beautified_lines.append('')
                continue
            
            # 处理标题
            if stripped_line.startswith('## '):
                title_text = stripped_line[3:].strip()
                if '招标' in title_text or '中标' in title_text:
                    beautified_lines.extend(['', f'## 📊 {title_text}', ''])
                elif '行政处罚' in title_text:
                    beautified_lines.extend(['', f'## ⚠️ {title_text}', ''])
                elif '新产品' in title_text:
                    beautified_lines.extend(['', f'## 🆕 {title_text}', ''])
                elif '新闻' in title_text:
                    beautified_lines.extend(['', f'## 📰 {title_text}', ''])
                elif '公司' in title_text:
                    beautified_lines.extend(['', f'## 🏢 {title_text}', ''])
                else:
                    beautified_lines.extend(['', stripped_line, ''])
            elif stripped_line.startswith('### '):
                beautified_lines.extend(['', stripped_line, ''])
            elif stripped_line.startswith('#### '):
                beautified_lines.extend(['', stripped_line, ''])
            else:
                beautified_lines.append(line)
            
            i += 1
        
        # 清理多余的空行
        cleaned_lines = []
        prev_empty = False
        
        for line in beautified_lines:
            if line == '':
                if not prev_empty:
                    cleaned_lines.append(line)
                prev_empty = True
            else:
                cleaned_lines.append(line)
                prev_empty = False
        
        return '\n'.join(cleaned_lines)
    
    def generate_report(self):
        """
        生成完整的报告
        
        Returns:
            str: 生成的报告内容
        """
        print("开始生成保险行业信息周报...")
        
        # 读取所有文件
        files_content = self.read_middle_files()
        
        if not files_content:
            print("没有找到任何文件，无法生成报告")
            return ""
        
        # 构建报告内容
        report_content = self.report_header
        
        # 按文件顺序拼接内容
        file_order = ['abs1.md', 'abs2.md', 'abs3.md', 'abs4.md', 'abs5.md']
        
        for filename in file_order:
            if filename in files_content:
                content = files_content[filename]
                cleaned_content = self.clean_content(content)
                
                # 移除文件开头的标题（因为已经在模板中定义了）
                lines = cleaned_content.split('\n')
                start_idx = 0
                
                # 找到第一个二级标题的位置
                for i, line in enumerate(lines):
                    if line.strip().startswith('## '):
                        start_idx = i
                        break
                
                # 获取内容并美化
                section_content = '\n'.join(lines[start_idx:])
                beautified_content = self.beautify_markdown(section_content)
                
                # 添加章节分隔符
                if beautified_content.strip():
                    report_content += beautified_content + '\n\n---\n\n'
                    print(f"已添加 {filename} 的内容")
        
        # 移除最后的重复分隔符
        report_content = report_content.rstrip('\n\n---\n\n') + '\n\n'
        
        return report_content
    
    def save_report(self, content, filename=None):
        """
        保存报告到文件
        
        Args:
            content: 报告内容
            filename: 文件名，如果为None则自动生成
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"保险行业信息周报_{timestamp}.md"
        
        output_path = self.output_dir / filename
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"报告已保存到：{output_path}")
            return str(output_path)
        except Exception as e:
            print(f"保存报告时出错：{e}")
            return None
    
    def run(self):
        """
        运行报告生成器
        """
        print("=" * 50)
        print("保险行业信息周报生成器")
        print("=" * 50)
        
        # 生成报告
        report_content = self.generate_report()
        
        if report_content:
            # 保存报告
            saved_path = self.save_report(report_content)
            if saved_path:
                print(f"\n✅ 报告生成完成！")
                print(f"📁 文件位置：{saved_path}")
                print(f"📊 报告长度：{len(report_content)} 字符")
            else:
                print("❌ 报告保存失败")
        else:
            print("❌ 报告生成失败")


def main():
    """主函数"""
    generator = ReportGenerator()
    generator.run()


if __name__ == "__main__":
    main() 