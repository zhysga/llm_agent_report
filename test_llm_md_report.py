#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 llm_md_report.py 的功能
"""

import os
import subprocess
import sys
from datetime import datetime

def test_directory_detection():
    """测试目录检测功能"""
    print("🧪 测试目录检测功能...")
    
    # 检查 mongo2md 目录是否存在
    mongo2md_dir = os.path.join(os.getcwd(), 'mongo2md')
    if not os.path.exists(mongo2md_dir):
        print(f"❌ mongo2md 目录不存在: {mongo2md_dir}")
        return False
    
    print(f"✅ mongo2md 目录存在: {mongo2md_dir}")
    
    # 查找 mongo_ 开头的目录
    mongo_dirs = []
    for item in os.listdir(mongo2md_dir):
        item_path = os.path.join(mongo2md_dir, item)
        if os.path.isdir(item_path) and item.startswith('mongo_'):
            mongo_dirs.append(item)
    
    if not mongo_dirs:
        print("❌ 未找到 mongo_ 开头的目录")
        return False
    
    print(f"✅ 找到 {len(mongo_dirs)} 个 mongo_ 目录: {mongo_dirs}")
    
    # 检查最新目录中的文件
    mongo_dirs.sort(reverse=True)
    latest_dir = mongo_dirs[0]
    latest_path = os.path.join(mongo2md_dir, latest_dir)
    
    print(f"📁 最新目录: {latest_path}")
    
    # 检查目录中的文件
    if os.path.exists(latest_path):
        files = os.listdir(latest_path)
        craw_result_files = [f for f in files if f.startswith('crawResult') and f.endswith('.md')]
        print(f"📄 找到 {len(craw_result_files)} 个 crawResult 文件: {craw_result_files}")
        
        if craw_result_files:
            return True
        else:
            print("❌ 未找到 crawResult 文件")
            return False
    else:
        print(f"❌ 最新目录不存在: {latest_path}")
        return False

def test_llm_md_report():
    """测试 llm_md_report.py 运行"""
    print("\n🧪 测试 llm_md_report.py 运行...")
    
    # 检查文件是否存在
    if not os.path.exists('llm_md_report.py'):
        print("❌ llm_md_report.py 文件不存在")
        return False
    
    # 检查依赖文件
    required_files = ['fallback_llm.py']
    for file in required_files:
        if not os.path.exists(file):
            print(f"❌ 依赖文件不存在: {file}")
            return False
    
    print("✅ 所有依赖文件存在")
    
    # 运行 llm_md_report.py
    try:
        result = subprocess.run([sys.executable, 'llm_md_report.py'], 
                              capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print("✅ llm_md_report.py 运行成功")
            print("输出:", result.stdout[-500:] if result.stdout else "无输出")
            return True
        else:
            print("❌ llm_md_report.py 运行失败")
            print("错误:", result.stderr)
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ llm_md_report.py 运行超时")
        return False
    except Exception as e:
        print(f"❌ 运行 llm_md_report.py 时出错: {e}")
        return False

def test_output_files():
    """测试输出文件生成"""
    print("\n🧪 测试输出文件生成...")
    
    # 检查 middle 目录
    middle_dir = os.path.join(os.getcwd(), 'middle')
    if not os.path.exists(middle_dir):
        print(f"❌ middle 目录不存在: {middle_dir}")
        return False
    
    print(f"✅ middle 目录存在: {middle_dir}")
    
    # 检查生成的 abs 文件
    abs_files = []
    for file in os.listdir(middle_dir):
        if file.startswith('abs') and file.endswith('.md'):
            abs_files.append(file)
    
    if abs_files:
        print(f"✅ 找到 {len(abs_files)} 个 abs 文件: {abs_files}")
        
        # 检查文件内容
        for abs_file in abs_files:
            file_path = os.path.join(middle_dir, abs_file)
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    print(f"📄 {abs_file}: {len(content)} 字符")
            except Exception as e:
                print(f"❌ 读取 {abs_file} 失败: {e}")
        
        return True
    else:
        print("❌ 未找到 abs 文件")
        return False

def test_prompt_md():
    """测试 prompt.md 文件生成"""
    print("\n🧪 测试 prompt.md 文件生成...")
    
    prompt_md_path = os.path.join(os.getcwd(), 'prompt.md')
    if os.path.exists(prompt_md_path):
        try:
            with open(prompt_md_path, 'r', encoding='utf-8') as f:
                content = f.read()
                print(f"✅ prompt.md 文件存在，大小: {len(content)} 字符")
                
                # 检查内容结构
                if '## 章节:' in content:
                    print("✅ prompt.md 包含章节记录")
                    return True
                else:
                    print("❌ prompt.md 内容格式不正确")
                    return False
        except Exception as e:
            print(f"❌ 读取 prompt.md 失败: {e}")
            return False
    else:
        print("❌ prompt.md 文件不存在")
        return False

def main():
    """主测试函数"""
    print("🚀 开始测试 llm_md_report.py 功能")
    print("=" * 50)
    
    # 运行测试
    tests = [
        ("目录检测", test_directory_detection),
        ("程序运行", test_llm_md_report),
        ("输出文件", test_output_files),
        ("prompt.md", test_prompt_md),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n📋 测试: {test_name}")
        try:
            result = test_func()
            results.append((test_name, result))
            print(f"{'✅' if result else '❌'} {test_name} 测试{'通过' if result else '失败'}")
        except Exception as e:
            print(f"❌ {test_name} 测试出错: {e}")
            results.append((test_name, False))
    
    # 总结
    print("\n" + "=" * 50)
    print("📊 测试总结:")
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {test_name}: {status}")
    
    print(f"\n🎯 总体结果: {passed}/{total} 测试通过")
    
    if passed == total:
        print("🎉 所有测试通过！")
    else:
        print("⚠️  部分测试失败，请检查问题")

if __name__ == "__main__":
    main() 