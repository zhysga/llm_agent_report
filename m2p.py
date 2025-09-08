#!/usr/bin/env python3
"""
Markdown到PDF一键转换脚本 - markdown-pdf版本

将保险行业周报从Markdown格式转换为PDF格式，使用markdown-pdf实现零依赖转换。

使用方法：
    python m2p.py [输入文件] [输出文件]

示例：
    python m2p.py report/outputs/保险行业周报_2025-07-06_test2.md
"""

import os
import sys
import asyncio
from pathlib import Path
from typing import Optional
from markdown_pdf import MarkdownPdf, Section

# 导入项目模块
from format_trans import FormatTransformer
from utils.logger import get_logger

logger = get_logger(__name__)

class MarkdownToPDFConverter:
    """Markdown到PDF转换器 - markdown-pdf版本"""
    
    def __init__(self, enable_optimization: bool = False, apply_custom_css: bool = True):
        """初始化转换器

        Args:
            enable_optimization: 是否启用AI格式优化（默认关闭，保持原始Markdown格式）
            apply_custom_css: 是否注入自定义CSS（默认关闭，最大限度还原Markdown渲染）
        """
        self.enable_optimization = enable_optimization
        self.apply_custom_css = apply_custom_css

        # 仅在需要时才初始化格式优化器，避免无谓修改内容
        self.format_transformer = FormatTransformer() if self.enable_optimization else None

        # markdown-pdf配置
        self.pdf_config = {
            'toc_level': 3,      # 目录深度
            'optimize': True,    # 优化PDF大小
            'paper_size': 'A4',  # 页面大小
        }
    
    def get_custom_css(self) -> str:
        """获取自定义CSS样式（仅视觉美化，不影响结构）"""
        return """
 /* 页面基础样式 */
 body {
     font-family: "Helvetica Neue", "Microsoft YaHei", "Segoe UI", sans-serif;
     font-size: 13px;
     line-height: 1.75;
     color: #333;
     margin: 0 auto;
     padding: 32px 40px;
     max-width: 780px;
 }
 
 /* 统一页边距 */
 @page {
     margin: 25mm 20mm 25mm 20mm;
 }

 /* 标题样式 */
 h1 {
     font-size: 28px;
     font-weight: 700;
     color: #1f4e79;
     text-align: center;
     margin: 32px 0 24px 0;
     border-bottom: 3px solid #1f4e79;
     padding-bottom: 8px;
 }
 
 h2 {
     font-size: 22px;
     font-weight: 700;
     color: #1f4e79;
     margin: 28px 0 16px 0;
     border-bottom: 2px solid #ddd;
 }
 
 h3 {
     font-size: 18px;
     font-weight: 600;
     color: #2e5984;
     margin: 24px 0 12px 0;
 }
 
 h4 {
     font-size: 16px;
     font-weight: 600;
     color: #4a7ba7;
     margin: 20px 0 10px 0;
 }
 
 /* 段落与列表 */
 p, li {
     text-align: justify;
 }

 ul, ol {
     margin: 12px 0 12px 1.4em;
 }

 /* 链接样式 */
 a {
     color: #0056d6;
     text-decoration: none;
 }
 a:hover {
     text-decoration: underline;
 }

 /* 表格样式 */
 table {
     width: 100%;
     border-collapse: collapse;
     margin: 18px 0;
     font-size: 12px;
 }
 th, td {
     border: 1px solid #ccc;
     padding: 6px 8px;
 }
 th {
     background-color: #f0f4fa;
     font-weight: 600;
     text-align: center;
 }
 tr:nth-child(even) td {
     background: #fafafa;
 }

 /* 代码块与行内代码 */
 code {
     background-color: #f5f5f5;
     padding: 2px 4px;
     border-radius: 4px;
     font-family: "Consolas", monospace;
     font-size: 12px;
 }
 pre {
     background-color: #f5f5f5;
     padding: 12px 16px;
     border-radius: 6px;
     overflow-x: auto;
     font-family: "Consolas", monospace;
     font-size: 12px;
 }

 /* 引用块 */
 blockquote {
     border-left: 4px solid #1f4e79;
     margin: 20px 0;
     padding: 10px 16px;
     background-color: #f9fbfd;
     color: #555;
 }
 
 /* 图片自适应 */
 img {
     max-width: 100%;
 }
 """
    
    def add_footer_to_markdown(self, markdown_content: str) -> str:
        """在Markdown内容末尾添加页脚信息"""
        footer = """

---

*本报告由FinAgent智能报告生成系统自动生成*  
*转换引擎：markdown-pdf (零依赖解决方案)*  
*生成时间：{generation_time}*
""".format(
            generation_time=__import__('datetime').datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        
        return markdown_content + footer
    
    def markdown_to_pdf(self, markdown_content: str, output_path: str) -> None:
        """使用markdown-pdf将Markdown转换为PDF"""
        try:
            logger.info("开始使用markdown-pdf生成PDF...")

            # 创建PDF实例
            pdf = MarkdownPdf(
                toc_level=self.pdf_config['toc_level'],
                optimize=self.pdf_config['optimize']
            )

            # 添加页脚信息（不会影响主要内容结构）
            styled_content = self.add_footer_to_markdown(markdown_content)

            # 创建章节
            section = Section(
                styled_content,
                paper_size=self.pdf_config['paper_size']
            )

            # 根据用户配置决定是否注入CSS
            if self.apply_custom_css:
                pdf.add_section(section, user_css=self.get_custom_css())
            else:
                pdf.add_section(section)

            # 设置PDF元数据
            pdf.meta["title"] = "保险行业信息周报"
            pdf.meta["author"] = "FinAgent智能报告生成系统"
            pdf.meta["creator"] = "markdown-pdf"
            pdf.meta["subject"] = "保险行业周报"

            # 保存PDF
            pdf.save(output_path)

            logger.info(f"PDF生成完成: {output_path}")

        except Exception as e:
            logger.error(f"markdown-pdf生成PDF失败: {str(e)}")
            raise e
    
    async def convert_markdown_to_pdf(self, input_file: str, output_file: Optional[str] = None) -> str:
        """将Markdown文件转换为PDF"""
        try:
            # 设置输出文件路径
            if output_file is None:
                input_path = Path(input_file)
                output_file = str(input_path.parent / f"{input_path.stem}.pdf")

            logger.info(f"开始转换: {input_file} -> {output_file}")

            # 第一步：可选格式优化
            if self.enable_optimization and self.format_transformer:
                logger.info("步骤1: 格式优化…")
                optimized_file = await self.format_transformer.transform_format(input_file)
            else:
                logger.info("步骤1: 跳过格式优化，直接使用原始Markdown")
                optimized_file = input_file

            # 第二步：读取Markdown文件
            logger.info("步骤2: 读取Markdown文件…")
            with open(optimized_file, 'r', encoding='utf-8') as f:
                markdown_content = f.read()

            # 第三步：转换为PDF
            logger.info("步骤3: 使用markdown-pdf生成PDF…")
            self.markdown_to_pdf(markdown_content, output_file)

            # 清理临时文件（仅当启用格式优化时）
            if self.enable_optimization and optimized_file != input_file and os.path.exists(optimized_file):
                os.remove(optimized_file)
                logger.info(f"清理临时文件: {optimized_file}")

            logger.info(f"转换完成: {output_file}")
            return output_file
            
        except Exception as e:
            logger.error(f"转换失败: {str(e)}")
            raise e

def print_usage():
    """打印使用说明"""
    print("Markdown到PDF转换工具 - markdown-pdf版本")
    print("=" * 50)
    print("使用方法：")
    print("  python m2p.py [输入文件] [输出文件]")
    print("")
    print("参数说明：")
    print("  输入文件    - Markdown文件路径（必需）")
    print("  输出文件    - PDF文件路径（可选，默认为输入文件同名.pdf）")
    print("")
    print("示例：")
    print("  python m2p.py report/outputs/保险行业周报_2025-07-06_test2.md")
    print("  python m2p.py input.md output.pdf")
    print("")
    print("优势：")
    print("  ✅ 零外部依赖")
    print("  ✅ 简单易安装")
    print("  ✅ 稳定可靠")
    print("  ✅ 完美Windows支持")
    print("  ✅ 中文字体无忧")

async def main():
    """主函数"""
    try:
        # 解析命令行参数
        args = sys.argv[1:]
        
        if len(args) == 0:
            print_usage()
            return
        
        if args[0] in ['-h', '--help']:
            print_usage()
            return
        
        # 获取输入文件
        input_file = args[0]
        
        # 检查输入文件是否存在
        if not os.path.exists(input_file):
            print(f"❌ 错误: 输入文件不存在: {input_file}")
            return
        
        # 检查输入文件是否是Markdown文件
        if not input_file.lower().endswith('.md'):
            print(f"❌ 错误: 输入文件必须是Markdown文件(.md)")
            return
        
        # 获取输出文件
        output_file = args[1] if len(args) > 1 else None
        
        print(f"🔄 开始转换...")
        print(f"📄 输入文件: {input_file}")
        print(f"📋 输出文件: {output_file or '自动生成'}")
        print(f"⚙️  转换引擎: markdown-pdf")
        print("-" * 50)
        
        # 创建转换器
        converter = MarkdownToPDFConverter()
        
        # 执行转换
        result_file = await converter.convert_markdown_to_pdf(input_file, output_file)
        
        print("-" * 50)
        print(f"✅ 转换完成！")
        print(f"📄 输出文件: {result_file}")
        print(f"📊 文件大小: {os.path.getsize(result_file) / 1024:.2f} KB")
        print(f"🚀 转换引擎: markdown-pdf (零依赖解决方案)")
        
    except KeyboardInterrupt:
        print("\n❌ 用户中断操作")
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        logger.error(f"程序执行失败: {str(e)}")

if __name__ == "__main__":
    asyncio.run(main()) 