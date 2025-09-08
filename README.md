# 保险行业信息周报生成器

## 项目简介

这是一个用于自动生成保险行业信息周报的Python工具。它能够读取middle目录下的多个markdown文件，按照预定义的格式模板，拼接生成完整的保险行业信息周报。

## 功能特点

- 📁 **自动文件读取**：自动扫描middle目录下的所有.md文件
- 🧹 **智能内容清理**：自动移除重复表头和格式问题
- 📋 **格式标准化**：严格按照参考模板生成报告
- 💾 **自动保存**：生成带时间戳的文件名并保存到result目录
- 🔧 **错误处理**：完善的异常处理和用户友好的错误提示

## 文件结构

```
finagent4/
├── middle/                    # 输入文件目录
│   ├── abs1.md               # 上海市保险项目招标投标信息汇总
│   ├── abs2.md               # 行政处罚情况
│   ├── abs3.md               # 新产品动态
│   ├── abs4.md               # 行业重要新闻动态
│   └── abs5.md               # 保险公司最新动态
├── result/                    # 输出目录
├── report_generator.py        # 主程序文件
├── test_generator.py          # 测试脚本
├── prompt2.md                 # 任务记录文件
└── md_format.md              # 参考格式模板
```

## 使用方法

### 1. 基本使用

```bash
python report_generator.py
```

### 2. 测试运行

```bash
python test_generator.py
```

### 3. 自定义使用

```python
from report_generator import ReportGenerator

# 创建生成器实例
generator = ReportGenerator(
    middle_dir="custom_input",    # 自定义输入目录
    output_dir="custom_output"    # 自定义输出目录
)

# 生成报告
generator.run()
```

## 输出结果

生成的报告将保存在`result/`目录下，文件名格式为：
```
保险行业信息周报_YYYYMMDD_HHMMSS.md
```

报告包含以下章节：
1. **一、上海市保险项目招标投标信息汇总**
   - 1.1 本周招标汇总
   - 1.2 本周中标汇总
2. **二、行政处罚情况**
   - 2.1 总局机关行政处罚
   - 2.2 监管局本级行政处罚
   - 2.3 监管分局本级行政处罚
3. **三、新产品动态**
4. **四、行业重要新闻动态**
5. **五、保险公司最新动态**

## 技术实现

### 核心类：ReportGenerator

#### 主要方法

- `read_middle_files()`: 读取middle目录下的所有文件
- `clean_content(content)`: 清理内容，移除重复表头
- `generate_report()`: 生成完整的报告
- `save_report(content, filename)`: 保存报告到文件
- `run()`: 运行完整的报告生成流程

#### 特点

- **面向对象设计**：使用类封装所有功能
- **模块化架构**：清晰的方法分离
- **错误处理完善**：用户友好的异常处理
- **代码质量高**：完整的文档字符串和注释

## 配置选项

### 自定义目录

```python
generator = ReportGenerator(
    middle_dir="your_input_dir",    # 输入目录
    output_dir="your_output_dir"    # 输出目录
)
```

### 自定义文件名

```python
generator.save_report(content, "custom_filename.md")
```

## 依赖要求

- Python 3.6+
- 标准库：`os`, `re`, `datetime`, `pathlib`

## 注意事项

1. **文件格式**：输入文件必须是UTF-8编码的markdown文件
2. **文件命名**：建议按abs1.md, abs2.md等顺序命名
3. **目录权限**：确保对输入和输出目录有读写权限
4. **文件大小**：支持处理大文件，但建议单个文件不超过100MB

## 故障排除

### 常见问题

1. **目录不存在**
   ```
   错误：目录 middle 不存在
   解决：确保middle目录存在且包含.md文件
   ```

2. **文件读取失败**
   ```
   读取文件 xxx.md 时出错：xxx
   解决：检查文件编码和权限
   ```

3. **保存失败**
   ```
   保存报告时出错：xxx
   解决：检查输出目录权限
   ```

## 更新日志

### v1.0.0 (2025-01-17)
- 初始版本发布
- 支持基本的报告生成功能
- 实现内容清理和格式标准化
- 添加完整的错误处理机制

## 贡献指南

欢迎提交Issue和Pull Request来改进这个工具。

## 许可证

本项目采用MIT许可证。 


项目使用：
1.
# 基本使用（默认往前8天）
python mongo_to_md.py

# 指定结束日期
python mongo_to_md.py --date 2025-01-22

# 指定日期范围
python mongo_to_md.py --date 2025-01-22 --days 10
2.运行python llm_md_report.py 命令，生成总结文档，到middle 目录下
3.运行python report_generator.py 命令，生成报告，到result目录下
4.使用python m2p_simple.py result\保险行业信息 周报_20250718_final.md      
将.markdown的数据转换为PDF格式

