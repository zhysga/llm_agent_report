#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试 mongo_to_md.py 的功能
"""

import subprocess
import sys
import os
from datetime import datetime, timedelta

def test_basic_functionality():
    """测试基本功能"""
    print("🧪 测试基本功能...")
    
    # 测试默认参数（今天往前8天）
    print("\n1. 测试默认参数:")
    result = subprocess.run([sys.executable, 'mongo_to_md.py'], 
                          capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ 默认参数测试通过")
        print("输出:", result.stdout[-500:])  # 显示最后500个字符
    else:
        print("❌ 默认参数测试失败")
        print("错误:", result.stderr)

def test_custom_date():
    """测试自定义日期"""
    print("\n2. 测试自定义日期:")
    
    # 使用2025-07-15作为测试日期
    test_date = "2025-07-15"
    result = subprocess.run([
        sys.executable, 'mongo_to_md.py', 
        '--date', test_date, '--days', '5'
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ 自定义日期测试通过")
        print("输出:", result.stdout[-500:])
    else:
        print("❌ 自定义日期测试失败")
        print("错误:", result.stderr)

def test_directory_creation():
    """测试目录创建"""
    print("\n3. 测试目录创建:")
    
    current_date = datetime.now().strftime('%Y%m%d')
    expected_dir = f'mongo2md/mongo_{current_date}/'
    
    if os.path.exists(expected_dir):
        print(f"✅ 目录创建成功: {expected_dir}")
        
        # 检查生成的文件
        files = os.listdir(expected_dir)
        print(f"📁 生成的文件: {files}")
    else:
        print(f"❌ 目录未创建: {expected_dir}")

def test_prompt3_creation():
    """测试prompt3.md创建"""
    print("\n4. 测试prompt3.md创建:")
    
    if os.path.exists('prompt3.md'):
        print("✅ prompt3.md 文件创建成功")
        
        # 读取文件内容的前几行
        with open('prompt3.md', 'r', encoding='utf-8') as f:
            content = f.read()
            print("📄 文件内容预览:")
            print(content[:500] + "..." if len(content) > 500 else content)
    else:
        print("❌ prompt3.md 文件未创建")

def main():
    """主测试函数"""
    print("🚀 开始测试 mongo_to_md.py 功能")
    print("=" * 50)
    
    # 检查文件是否存在
    if not os.path.exists('mongo_to_md.py'):
        print("❌ mongo_to_md.py 文件不存在")
        return
    
    # 运行测试
    test_basic_functionality()
    test_custom_date()
    test_directory_creation()
    test_prompt3_creation()
    
    print("\n" + "=" * 50)
    print("🎉 测试完成")

if __name__ == "__main__":
    main() 