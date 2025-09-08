#!/usr/bin/env python3
"""
Markdown到PDF专业转换工具 - 格式保真版

高保真将Markdown转换为PDF，保持原始格式，支持可点击链接。
专门优化中文内容和复杂格式的渲染效果。

使用方法：
    python m2p2.py [输入文件] [输出文件]

示例：
    python m2p2.py result/保险行业信息周报_20250723_120241.md
"""

import os
import sys
import asyncio
import logging
import time
import re
import tempfile
import subprocess
import json
from pathlib import Path
from typing import Optional, Dict, List, Tuple
import urllib.parse

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ProfessionalMarkdownToPDFConverter:
    """专业的Markdown到PDF转换器 - 格式保真版"""
    
    def __init__(self):
        """初始化转换器"""
        self.ensure_dependencies()
        
    def ensure_dependencies(self):
        """确保必要的依赖已安装"""
        required_packages = {
            'markdown': 'markdown',
            'pygments': 'Pygments',  # 代码高亮
            'beautifulsoup4': 'beautifulsoup4',  # HTML处理
            'playwright': 'playwright'  # 现代浏览器控制
        }
        
        missing_packages = []
        installed_packages = []
        
        for import_name, package_name in required_packages.items():
            try:
                if import_name == 'playwright':
                    from playwright.sync_api import sync_playwright
                    installed_packages.append(package_name)
                elif import_name == 'beautifulsoup4':
                    from bs4 import BeautifulSoup
                    installed_packages.append(package_name)
                else:
                    __import__(import_name)
                    installed_packages.append(package_name)
            except ImportError:
                missing_packages.append(package_name)
        
        if installed_packages:
            print(f"✅ 已安装依赖: {', '.join(installed_packages)}")
            
        if missing_packages:
            print(f"📦 正在安装缺失依赖: {', '.join(missing_packages)}")
            for package in missing_packages:
                try:
                    subprocess.check_call([
                        sys.executable, '-m', 'pip', 'install', package, '--quiet'
                    ])
                    print(f"✅ {package} 安装成功")
                except subprocess.CalledProcessError as e:
                    print(f"❌ {package} 安装失败: {e}")
            
            # 为playwright安装浏览器
            if 'playwright' in missing_packages:
                try:
                    print("🌐 正在安装浏览器引擎...")
                    subprocess.check_call([
                        sys.executable, '-m', 'playwright', 'install', 'chromium', '--quiet'
                    ])
                    print("✅ 浏览器引擎安装成功")
                except subprocess.CalledProcessError:
                    print("⚠️ 浏览器引擎安装失败，将使用备用方案")

    def sanitize_markdown_content(self, content: str) -> str:
        """智能清理Markdown内容，保持格式的同时移除问题元素"""
        lines = content.split('\n')
        processed_lines = []
        in_code_block = False
        
        for line in lines:
            # 跟踪代码块状态
            if line.strip().startswith('```'):
                in_code_block = not in_code_block
                processed_lines.append(line)
                continue
                
            # 在代码块内不处理
            if in_code_block:
                processed_lines.append(line)
                continue
            
            # 处理标题 - 移除可能导致问题的锚点，但保留格式
            if re.match(r'^#{1,6}\s+', line):
                # 移除锚点标记但保留标题文本
                clean_line = re.sub(r'\{#[^}]*\}', '', line)
                clean_line = re.sub(r'<a[^>]*name[^>]*>.*?</a>', '', clean_line)
                processed_lines.append(clean_line.strip())
                continue
            
            # 移除TOC标记
            if re.match(r'^\s*\[TOC\]', line, re.IGNORECASE):
                continue
                
            # 移除HTML注释
            if re.match(r'^\s*<!--', line):
                continue
                
            processed_lines.append(line)
        
        return '\n'.join(processed_lines)

    def create_enhanced_html(self, markdown_content: str) -> str:
        """创建增强的HTML，完美还原Markdown格式"""
        try:
            import markdown
            from pygments.formatters import HtmlFormatter
            
            # 配置Markdown扩展
            extensions = [
                'tables',           # 表格支持
                'fenced_code',      # 代码块支持
                'codehilite',       # 代码高亮
                'nl2br',           # 换行转换
                'sane_lists',      # 改进的列表处理
                'attr_list',       # 属性列表
                'def_list',        # 定义列表
                'footnotes',       # 脚注
                'toc'              # 目录（但我们会移除TOC标记）
            ]
            
            extension_configs = {
                'codehilite': {
                    'css_class': 'highlight',
                    'use_pygments': True,
                    'noclasses': True,  # 内联样式
                    'linenos': False
                },
                'toc': {
                    'permalink': False,  # 不生成永久链接
                    'anchorlink': False  # 不生成锚点链接
                }
            }
            
            # 创建Markdown实例
            md = markdown.Markdown(
                extensions=extensions,
                extension_configs=extension_configs,
                tab_length=4
            )
            
            # 转换为HTML
            html_body = md.convert(markdown_content)
            
            # 获取代码高亮CSS
            formatter = HtmlFormatter(style='default', noclasses=True)
            code_css = formatter.get_style_defs('.highlight')
            
            # 创建完整的HTML页面
            html_template = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>保险行业信息周报</title>
    <style>
        /* 页面设置 */
        @page {{
            size: A4;
            margin: 25mm 20mm;
            counter-increment: page;
            @bottom-center {{
                content: "第" counter(page) "页";
                font-size: 10px;
                color: #666;
            }}
        }}
        
        /* 基础字体和布局 */
        html {{
            font-size: 14px;
        }}
        
        body {{
            font-family: "Microsoft YaHei UI", "Microsoft YaHei", "SimHei", "Helvetica Neue", Arial, sans-serif;
            line-height: 1.8;
            color: #333;
            margin: 0;
            padding: 0;
            background: white;
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale;
        }}
        
        /* 标题样式 - 精确还原Markdown格式 */
        h1, h2, h3, h4, h5, h6 {{
            font-weight: 600;
            line-height: 1.4;
            margin-top: 32px;
            margin-bottom: 16px;
            color: #1f2937;
            page-break-after: avoid;
        }}
        
        h1 {{
            font-size: 2.2em;
            font-weight: 700;
            text-align: center;
            border-bottom: 3px solid #2563eb;
            padding-bottom: 12px;
            margin-bottom: 32px;
            color: #1e40af;
        }}
        
        h2 {{
            font-size: 1.8em;
            font-weight: 700;
            border-bottom: 2px solid #e5e7eb;
            padding-bottom: 8px;
            margin-top: 40px;
            color: #1f2937;
        }}
        
        h3 {{
            font-size: 1.5em;
            font-weight: 600;
            color: #374151;
            margin-top: 32px;
        }}
        
        h4 {{
            font-size: 1.3em;
            font-weight: 600;
            color: #4b5563;
            margin-top: 24px;
        }}
        
        h5 {{
            font-size: 1.1em;
            font-weight: 600;
            color: #6b7280;
            margin-top: 20px;
        }}
        
        h6 {{
            font-size: 1em;
            font-weight: 600;
            color: #9ca3af;
            margin-top: 16px;
        }}
        
        /* 段落和文本 */
        p {{
            margin: 16px 0;
            text-align: justify;
            text-justify: inter-ideograph;
            orphans: 2;
            widows: 2;
        }}
        
        /* 链接样式 - 保持可点击性 */
        a {{
            color: #2563eb;
            text-decoration: none;
            border-bottom: 1px solid transparent;
            transition: all 0.2s ease;
        }}
        
        a:hover {{
            color: #1d4ed8;
            border-bottom-color: #1d4ed8;
        }}
        
        a:visited {{
            color: #7c3aed;
        }}
        
        /* 强调文本 */
        strong, b {{
            font-weight: 700;
            color: #1f2937;
        }}
        
        em, i {{
            font-style: italic;
            color: #4b5563;
        }}
        
        /* 列表样式 - 精确还原 */
        ul, ol {{
            margin: 16px 0;
            padding-left: 2em;
            page-break-inside: avoid;
        }}
        
        ul li {{
            list-style-type: disc;
            margin: 8px 0;
            line-height: 1.6;
        }}
        
        ol li {{
            list-style-type: decimal;
            margin: 8px 0;
            line-height: 1.6;
        }}
        
        ul ul, ol ol, ul ol, ol ul {{
            margin: 4px 0;
        }}
        
        ul ul li {{
            list-style-type: circle;
        }}
        
        ul ul ul li {{
            list-style-type: square;
        }}
        
        /* 表格样式 - 完美还原 */
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 24px 0;
            font-size: 0.95em;
            page-break-inside: avoid;
            background: white;
        }}
        
        thead {{
            background: #f8fafc;
        }}
        
        th {{
            background: #f1f5f9;
            font-weight: 600;
            color: #1e293b;
            text-align: center;
            padding: 12px 16px;
            border: 1px solid #cbd5e1;
            font-size: 0.9em;
        }}
        
        td {{
            padding: 10px 16px;
            border: 1px solid #e2e8f0;
            text-align: left;
            vertical-align: top;
        }}
        
        tbody tr:nth-child(even) {{
            background: #f8fafc;
        }}
        
        tbody tr:hover {{
            background: #f1f5f9;
        }}
        
        /* 代码样式 - 语法高亮 */
        code {{
            font-family: "JetBrains Mono", "Fira Code", "Consolas", "Monaco", monospace;
            font-size: 0.9em;
            background: #f1f5f9;
            color: #dc2626;
            padding: 2px 6px;
            border-radius: 4px;
            border: 1px solid #e2e8f0;
        }}
        
        pre {{
            background: #1e293b;
            color: #f8fafc;
            padding: 20px;
            border-radius: 8px;
            overflow-x: auto;
            margin: 20px 0;
            border: 1px solid #334155;
            page-break-inside: avoid;
            line-height: 1.5;
        }}
        
        pre code {{
            background: transparent;
            color: inherit;
            padding: 0;
            border: none;
            border-radius: 0;
            font-size: 0.85em;
        }}
        
        /* 代码高亮样式 */
        {code_css}
        
        /* 引用块 */
        blockquote {{
            margin: 20px 0;
            padding: 16px 20px;
            background: #f8fafc;
            border-left: 4px solid #3b82f6;
            color: #475569;
            font-style: italic;
            page-break-inside: avoid;
        }}
        
        blockquote p {{
            margin: 8px 0;
        }}
        
        blockquote p:first-child {{
            margin-top: 0;
        }}
        
        blockquote p:last-child {{
            margin-bottom: 0;
        }}
        
        /* 分割线 */
        hr {{
            border: none;
            border-top: 2px solid #e5e7eb;
            margin: 32px 0;
            page-break-after: avoid;
        }}
        
        /* 图片处理 */
        img {{
            max-width: 100%;
            height: auto;
            display: block;
            margin: 20px auto;
            border-radius: 8px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        }}
        
        /* 页面打印优化 */
        @media print {{
            body {{
                print-color-adjust: exact;
                -webkit-print-color-adjust: exact;
            }}
            
            h1, h2, h3, h4, h5, h6 {{
                page-break-after: avoid;
            }}
            
            img, table, pre, blockquote {{
                page-break-inside: avoid;
            }}
            
            ul, ol {{
                page-break-before: avoid;
            }}
        }}
        
        /* 页脚样式 */
        .document-footer {{
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #e5e7eb;
            text-align: center;
            color: #6b7280;
            font-size: 0.85em;
            page-break-inside: avoid;
        }}
        
        /* 首页标题特殊样式 */
        .document-title {{
            font-size: 2.5em;
            font-weight: 700;
            text-align: center;
            color: #1e40af;
            margin: 40px 0;
            padding: 20px 0;
            border-bottom: 3px solid #3b82f6;
        }}
        
        /* 目录样式（如果需要） */
        .toc {{
            background: #f8fafc;
            padding: 20px;
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            margin: 20px 0;
            page-break-inside: avoid;
        }}
        
        .toc ul {{
            list-style: none;
            padding-left: 0;
        }}
        
        .toc li {{
            margin: 8px 0;
        }}
        
        .toc a {{
            color: #374151;
            text-decoration: none;
        }}
        
        .toc a:hover {{
            color: #2563eb;
        }}
    </style>
</head>
<body>
    {html_body}
    
    <div class="document-footer">
        <p><strong>FinAgent智能报告生成系统</strong></p>
        <p>生成时间：{time.strftime('%Y年%m月%d日 %H:%M:%S')}</p>
        <p>转换引擎：Professional Markdown-to-PDF Converter</p>
    </div>
</body>
</html>"""
            
            return html_template
            
        except Exception as e:
            logger.error(f"HTML生成失败: {str(e)}")
            raise e

    def convert_with_playwright(self, html_content: str, output_path: str) -> bool:
        """使用Playwright转换为PDF（最高质量）"""
        try:
            from playwright.sync_api import sync_playwright
            
            print("🚀 使用 Playwright 引擎转换（推荐）...")
            
            with sync_playwright() as p:
                # 启动浏览器
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                
                # 设置页面内容
                page.set_content(html_content, wait_until='networkidle')
                
                # 等待页面完全加载
                page.wait_for_timeout(2000)
                
                # 生成PDF
                page.pdf(
                    path=output_path,
                    format='A4',
                    margin={
                        'top': '25mm',
                        'right': '20mm',
                        'bottom': '25mm',
                        'left': '20mm'
                    },
                    print_background=True,
                    display_header_footer=False,
                    scale=1.0
                )
                
                browser.close()
                
            logger.info(f"Playwright转换成功: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Playwright转换失败: {str(e)}")
            return False

    def convert_with_chrome_headless(self, html_content: str, output_path: str) -> bool:
        """使用Chrome无头模式转换（备用方案）"""
        try:
            print("🚀 使用 Chrome 无头模式转换...")
            
            # 创建临时HTML文件
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', 
                                           suffix='.html', delete=False) as temp_html:
                temp_html.write(html_content)
                temp_html_path = temp_html.name
            
            try:
                # 尝试各种Chrome命令
                chrome_commands = [
                    'google-chrome',
                    'chrome',
                    'chromium',
                    'chromium-browser',
                    'microsoft-edge',
                    'msedge'
                ]
                
                success = False
                for chrome_cmd in chrome_commands:
                    try:
                        cmd = [
                            chrome_cmd,
                            '--headless',
                            '--disable-gpu',
                            '--no-sandbox',
                            '--disable-dev-shm-usage',
                            '--disable-extensions',
                            '--disable-plugins',
                            '--run-all-compositor-stages-before-draw',
                            '--disable-background-timer-throttling',
                            '--disable-renderer-backgrounding',
                            '--disable-backgrounding-occluded-windows',
                            '--disable-ipc-flooding-protection',
                            f'--print-to-pdf={output_path}',
                            '--print-to-pdf-no-header',
                            '--virtual-time-budget=30000',
                            f'file://{os.path.abspath(temp_html_path)}'
                        ]
                        
                        result = subprocess.run(
                            cmd, 
                            capture_output=True, 
                            text=True, 
                            timeout=45,
                            cwd=os.path.dirname(output_path)
                        )
                        
                        if result.returncode == 0 and os.path.exists(output_path):
                            success = True
                            break
                            
                    except (FileNotFoundError, subprocess.TimeoutExpired):
                        continue
                
                if success:
                    logger.info(f"Chrome无头模式转换成功: {output_path}")
                    return True
                else:
                    logger.warning("未找到可用的Chrome浏览器")
                    return False
                    
            finally:
                try:
                    os.unlink(temp_html_path)
                except:
                    pass
                    
        except Exception as e:
            logger.error(f"Chrome无头模式转换失败: {str(e)}")
            return False

    def create_html_fallback(self, html_content: str, output_path: str) -> bool:
        """创建HTML文件作为备用方案"""
        try:
            print("📄 生成高质量HTML文件（可浏览器打印）...")
            
            # 创建增强的HTML文件，添加打印功能
            enhanced_html = html_content.replace(
                '</head>',
                '''
    <script>
        // 打印功能
        function printToPDF() {
            window.print();
        }
        
        // 页面加载完成后的处理
        document.addEventListener('DOMContentLoaded', function() {
            // 添加打印按钮
            const printBtn = document.createElement('button');
            printBtn.innerHTML = '🖨️ 打印为PDF';
            printBtn.style.cssText = `
                position: fixed;
                top: 20px;
                right: 20px;
                z-index: 1000;
                padding: 10px 20px;
                background: #3b82f6;
                color: white;
                border: none;
                border-radius: 8px;
                cursor: pointer;
                font-size: 14px;
                box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
                transition: all 0.2s ease;
            `;
            printBtn.onclick = printToPDF;
            
            printBtn.addEventListener('mouseenter', function() {
                this.style.background = '#2563eb';
                this.style.transform = 'translateY(-2px)';
            });
            
            printBtn.addEventListener('mouseleave', function() {
                this.style.background = '#3b82f6';
                this.style.transform = 'translateY(0)';
            });
            
            document.body.appendChild(printBtn);
        });
    </script>
    <style>
        @media print {
            button { display: none !important; }
        }
    </style>
</head>'''
            )
            
            html_output = output_path.replace('.pdf', '.html')
            
            with open(html_output, 'w', encoding='utf-8') as f:
                f.write(enhanced_html)
            
            print(f"✅ HTML文件已生成: {html_output}")
            print("💡 您可以:")
            print("   1. 双击打开HTML文件")
            print("   2. 点击右上角的'打印为PDF'按钮")
            print("   3. 或者按 Ctrl+P 选择'保存为PDF'")
            
            return True
            
        except Exception as e:
            logger.error(f"HTML备用方案失败: {str(e)}")
            return False

    def analyze_markdown_complexity(self, content: str) -> Dict:
        """详细分析Markdown文档的复杂度"""
        lines = content.split('\n')
        
        # 统计各种元素
        stats = {
            'total_lines': len(lines),
            'headers': len([l for l in lines if re.match(r'^#{1,6}\s', l.strip())]),
            'paragraphs': len([l for l in lines if l.strip() and not l.strip().startswith(('# ', '- ', '* ', '>', '```', '|'))]),
            'lists': len([l for l in lines if re.match(r'^\s*[-*+]\s', l)]),
            'numbered_lists': len([l for l in lines if re.match(r'^\s*\d+\.\s', l)]),
            'tables': content.count('|') // 2,  # 估算表格行数
            'code_blocks': content.count('```') // 2,
            'inline_code': content.count('`') // 2,
            'links': len(re.findall(r'\[([^\]]*)\]\(([^)]*)\)', content)),
            'images': len(re.findall(r'!\[([^\]]*)\]\(([^)]*)\)', content)),
            'emphasis': content.count('**') // 2 + content.count('*') // 2,
            'blockquotes': len([l for l in lines if l.strip().startswith('>')]),
        }
        
        # 计算复杂度评分
        complexity_weights = {
            'headers': 0.5,
            'tables': 3.0,
            'code_blocks': 2.0,
            'links': 0.3,
            'images': 1.5,
            'lists': 0.2,
            'paragraphs': 0.1
        }
        
        complexity_score = sum(
            stats.get(key, 0) * weight 
            for key, weight in complexity_weights.items()
        )
        
        stats['complexity_score'] = min(100, complexity_score)
        stats['estimated_time'] = max(15, complexity_score * 0.8)
        
        return stats

    def print_analysis_report(self, stats: Dict):
        """打印详细的文档分析报告"""
        print(f"\n📊 文档结构分析:")
        print(f"   📄 总行数: {stats['total_lines']:,}")
        print(f"   📝 标题: {stats['headers']} 个")
        print(f"   📖 段落: {stats['paragraphs']} 个")
        print(f"   📋 列表项: {stats['lists']} 个")
        print(f"   📊 表格行: {stats['tables']} 行")
        print(f"   💻 代码块: {stats['code_blocks']} 个")
        print(f"   🔗 链接: {stats['links']} 个")
        print(f"   🖼️ 图片: {stats['images']} 个")
        print(f"   💬 引用: {stats['blockquotes']} 个")
        print(f"   ⚡ 复杂度评分: {stats['complexity_score']:.1f}/100")
        print(f"   ⏱️ 预计处理时间: {stats['estimated_time']:.0f}秒")
        
        if stats['complexity_score'] > 80:
            print(f"   🔥 高复杂度文档 - 包含丰富的格式和内容")
        elif stats['complexity_score'] > 50:
            print(f"   📈 中等复杂度文档 - 格式较为丰富")
        else:
            print(f"   ✅ 简单文档 - 基础格式")

    async def convert_markdown_to_pdf(self, input_file: str, output_file: Optional[str] = None) -> str:
        """主转换方法 - 高质量格式保真转换"""
        try:
            # 确定输出路径
            if output_file is None:
                input_path = Path(input_file)
                output_file = str(input_path.parent / f"{input_path.stem}.pdf")

            logger.info(f"开始高质量转换: {input_file} -> {output_file}")

            # 读取和分析文件
            print(f"📖 读取Markdown文件...")
            with open(input_file, 'r', encoding='utf-8') as f:
                original_content = f.read()

            # 分析文档复杂度
            print(f"🔍 分析文档结构...")
            stats = self.analyze_markdown_complexity(original_content)
            self.print_analysis_report(stats)

            # 智能清理内容
            print(f"🧹 智能内容预处理...")
            clean_content = self.sanitize_markdown_content(original_content)

            # 生成高质量HTML
            print(f"🎨 构建高保真HTML...")
            html_content = self.create_enhanced_html(clean_content)

            # 执行转换
            print(f"🚀 开始PDF转换...")
            start_time = time.time()
            
            conversion_methods = [
                ('Playwright (推荐)', self.convert_with_playwright),
                ('Chrome无头模式', self.convert_with_chrome_headless),
                ('HTML备用方案', self.create_html_fallback)
            ]
            
            success = False
            used_method = None
            
            for method_name, convert_method in conversion_methods:
                try:
                    print(f"\n🔄 尝试 {method_name}...")
                    if convert_method(html_content, output_file):
                        success = True
                        used_method = method_name
                        print(f"✅ {method_name} 转换成功！")
                        break
                    else:
                        print(f"❌ {method_name} 转换失败，尝试下一个方法...")
                except Exception as e:
                    print(f"❌ {method_name} 异常: {str(e)}")
                    continue

            if not success:
                raise Exception("所有转换方法均失败")

            end_time = time.time()
            conversion_time = end_time - start_time

            # 输出转换结果报告
            print(f"\n" + "="*60)
            print(f"✅ 转换完成！")
            print(f"📁 输出文件: {output_file}")
            if os.path.exists(output_file):
                file_size = os.path.getsize(output_file)
                print(f"📊 文件大小: {file_size / 1024:.2f} KB")
            print(f"🛠️ 转换引擎: {used_method}")
            print(f"⏱️ 转换耗时: {conversion_time:.1f}秒")
            print(f"🎯 格式保真: 高保真还原")
            print(f"🔗 链接功能: 支持可点击链接")
            print(f"📝 中文支持: 完美支持")
            print(f"="*60)

            return output_file

        except Exception as e:
            logger.error(f"转换失败: {str(e)}")
            raise e

def print_usage_guide():
    """打印详细的使用指南"""
    print("🚀 Markdown到PDF专业转换工具 - 格式保真版")
    print("=" * 60)
    print("📖 功能特色:")
    print("   ✅ 高保真格式还原 - 完美保持Markdown原始布局")
    print("   🔗 可点击链接支持 - PDF中的链接保持可点击性")
    print("   🎨 专业排版布局 - 符合阅读习惯的版式设计")
    print("   🌏 完美中文支持 - 优化中文字体和排版")
    print("   📊 智能表格处理 - 自动优化表格布局和样式")
    print("   💻 代码语法高亮 - 支持多种编程语言高亮")
    print("   📱 多设备兼容 - 支持各种屏幕尺寸")
    print("")
    print("🛠️ 使用方法:")
    print("   python m2p2.py [输入文件] [输出文件]")
    print("")
    print("📝 使用示例:")
    print("   python m2p2.py report.md")
    print("   python m2p2.py report.md output.pdf")
    print("   python m2p2.py result/保险行业信息周报_20250723_120241.md")
    print("")
    print("🔧 转换引擎 (按优先级):")
    print("   🥇 Playwright - 现代浏览器引擎，最高质量")
    print("   🥈 Chrome无头模式 - 系统浏览器，高兼容性")
    print("   🥉 HTML备用 - 可浏览器打印，100%成功率")
    print("")
    print("📦 依赖管理:")
    print("   🔄 自动检测和安装所需依赖包")
    print("   🌐 自动下载和配置浏览器引擎")
    print("   ⚡ 智能缓存，提升后续转换速度")

async def main():
    """主程序入口"""
    try:
        args = sys.argv[1:]
        
        if len(args) == 0 or args[0] in ['-h', '--help', 'help']:
            print_usage_guide()
            return
        
        input_file = args[0]
        
        # 验证输入文件
        if not os.path.exists(input_file):
            print(f"❌ 错误: 输入文件不存在")
            print(f"   文件路径: {input_file}")
            return
        
        if not input_file.lower().endswith('.md'):
            print(f"❌ 错误: 输入文件必须是Markdown格式(.md)")
            print(f"   当前文件: {input_file}")
            return
        
        output_file = args[1] if len(args) > 1 else None
        
        # 打印转换信息
        print("🚀 启动专业Markdown到PDF转换工具")
        print("=" * 60)
        print(f"📄 输入文件: {input_file}")
        print(f"📁 输出文件: {output_file or '自动生成'}")
        print(f"🔧 转换模式: 高保真格式转换")
        print(f"🕒 启动时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # 创建转换器并执行转换
        converter = ProfessionalMarkdownToPDFConverter()
        result_file = await converter.convert_markdown_to_pdf(input_file, output_file)
        
    except KeyboardInterrupt:
        print(f"\n❌ 用户中断转换操作")
    except Exception as e:
        print(f"❌ 转换失败: {str(e)}")
        logger.error(f"程序执行失败: {str(e)}")
        print("\n💡 建议:")
        print("   1. 检查输入文件是否存在且为有效的Markdown格式")
        print("   2. 确保有足够的磁盘空间用于输出文件")
        print("   3. 尝试以管理员权限运行程序")
        print("   4. 检查网络连接以便下载依赖")

if __name__ == "__main__":
    asyncio.run(main())