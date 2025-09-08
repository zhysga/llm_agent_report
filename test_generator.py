#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试报告生成器
"""

from report_generator import ReportGenerator

def test_generator():
    """测试报告生成器"""
    print("开始测试报告生成器...")
    
    # 创建生成器实例
    generator = ReportGenerator()
    
    # 测试文件读取
    files_content = generator.read_middle_files()
    print(f"读取到 {len(files_content)} 个文件")
    
    # 测试内容清理
    if files_content:
        first_file = list(files_content.keys())[0]
        content = files_content[first_file]
        cleaned_content = generator.clean_content(content)
        print(f"内容清理完成，原始长度: {len(content)}, 清理后长度: {len(cleaned_content)}")
    
    # 测试报告生成
    report_content = generator.generate_report()
    if report_content:
        print(f"报告生成成功，长度: {len(report_content)} 字符")
        
        # 保存测试报告
        saved_path = generator.save_report(report_content, "test_report.md")
        if saved_path:
            print(f"测试报告已保存到: {saved_path}")
        else:
            print("测试报告保存失败")
    else:
        print("报告生成失败")

if __name__ == "__main__":
    test_generator() 