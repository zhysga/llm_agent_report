# LLM Markdown 报告生成工具使用说明

## 功能概述

`llm_md_report.py` 是一个用于处理 MongoDB 导出的数据并生成结构化 Markdown 报告的工具。它会自动读取最新的 `mongo_YYYYMMDD` 目录下的数据文件，通过大模型处理后生成分析报告。

## 新增功能

### 1. 自动目录检测
- 自动查找 `mongo2md` 目录下最新的 `mongo_YYYYMMDD` 目录
- 按目录名排序，获取最新的数据目录
- 支持多个历史数据目录的管理

### 2. 智能文件处理
- 自动检测数据文件的存在性
- 处理缺失文件的情况
- 提供详细的日志记录

### 3. 错误处理增强
- 完善的错误处理和日志记录
- 数据为空时的友好提示
- 文件读取异常的处理

## 工作流程

### 1. 目录检测
```python
def get_latest_mongo_dir():
    """
    获取最新的 mongo_YYYYMMDD 目录
    """
    # 查找所有 mongo_ 开头的目录
    # 按目录名排序，获取最新的
    # 返回最新目录的完整路径
```

### 2. 数据处理
- 读取指定目录下的 `crawResult*.md` 文件
- 按章节配置处理数据
- 分批处理大量数据以避免 token 限制

### 3. 报告生成
- 生成 `middle/abs*.md` 文件
- 记录所有 prompt 和 response 到 `prompt.md`
- 支持表格和段落两种输出格式

## 目录结构

```
finagent4/
├── mongo2md/
│   ├── mongo_20250121/          # 最新数据目录
│   │   ├── crawResult1.md       # 招标信息
│   │   ├── crawResult2.md       # 中标信息
│   │   ├── crawResult3.md       # 行政处罚情况
│   │   ├── crawResult4.md       # 新闻来源（第1批）
│   │   └── ...
│   └── mongo_20250120/          # 历史数据目录
├── middle/                      # 输出目录
│   ├── abs1.md                  # 第一章处理结果
│   ├── abs2.md                  # 第二章处理结果
│   └── ...
├── prompt.md                    # 所有 prompt 记录
└── llm_md_report.py            # 主程序
```

## 章节配置

### 第一章：上海市保险项目招标投标信息汇总
- **1.1 本周招标汇总**: 处理 `crawResult1.md`
- **1.2 本周中标汇总**: 处理 `crawResult2.md`

### 第二章：行政处罚情况
- **2.1 总局机关行政处罚**: 处理 `crawResult3.md`
- **2.2 监管局本级行政处罚**: 处理 `crawResult3.md`
- **2.3 监管分局本级行政处罚**: 处理 `crawResult3.md`

### 第三章：新产品动态
- **3.1 新产品动态**: 处理 `crawResult4.md`, `crawResult5.md`, `crawResult6.md`

### 第四章：行业重要新闻动态
- **4.1 行业新闻**: 处理 `crawResult4.md`, `crawResult5.md`, `crawResult6.md`

### 第五章：保险公司最新动态
- **5.1 公司动态**: 处理 `crawResult4.md`, `crawResult5.md`, `crawResult6.md`

## 使用方法

### 基本用法
```bash
# 运行程序，自动处理最新数据
python llm_md_report.py
```

### 前置条件
1. 确保 `mongo2md` 目录存在
2. 确保有 `mongo_YYYYMMDD` 格式的数据目录
3. 确保数据目录中包含 `crawResult*.md` 文件
4. 确保 `fallback_llm.py` 依赖文件存在

## 输出文件

### 1. middle/abs*.md 文件
- **abs1.md**: 第一章处理结果
- **abs2.md**: 第二章处理结果
- **abs3.md**: 第三章处理结果
- **abs4.md**: 第四章处理结果
- **abs5.md**: 第五章处理结果

### 2. prompt.md 文件
记录所有与 AI 模型的交互内容，包括：
- 章节信息
- Prompt 内容
- Response 内容

## 技术特点

### 1. 智能目录检测
```python
# 自动查找最新目录
mongo_dirs = []
for item in os.listdir(MONGO2MD_DIR):
    if os.path.isdir(item_path) and item.startswith('mongo_'):
        mongo_dirs.append(item)
mongo_dirs.sort(reverse=True)
latest_dir = mongo_dirs[0]
```

### 2. 分批处理
- 按 token 数量分批处理数据
- 避免超出模型输入限制
- 每批最多 20000 tokens

### 3. 错误处理
- 文件不存在时的友好提示
- 数据为空时的处理
- 详细的日志记录

## 配置参数

### Token 限制
```python
MAX_INPUT_TOKENS = 30000    # 最大输入 token
BATCH_TOKENS = 20000        # 每批处理 token 上限
```

### 目录配置
```python
MONGO2MD_DIR = 'mongo2md'   # 数据目录
MIDDLE_DIR = 'middle'        # 输出目录
PROMPT_MD = 'prompt.md'      # Prompt 记录文件
```

## 测试

运行测试脚本验证功能：
```bash
python test_llm_md_report.py
```

测试内容包括：
1. 目录检测功能测试
2. 程序运行测试
3. 输出文件生成测试
4. prompt.md 文件生成测试

## 注意事项

1. **数据目录**: 确保 `mongo2md` 目录下有 `mongo_YYYYMMDD` 格式的目录
2. **文件格式**: 确保数据文件为 `crawResult*.md` 格式
3. **依赖文件**: 确保 `fallback_llm.py` 文件存在
4. **网络连接**: 确保能够访问大模型服务
5. **Token 限制**: 注意数据量过大时的分批处理

## 故障排除

### 常见问题
1. **目录不存在**: 检查 `mongo2md` 目录和 `mongo_` 开头的子目录
2. **文件缺失**: 检查 `crawResult*.md` 文件是否存在
3. **依赖缺失**: 检查 `fallback_llm.py` 文件
4. **网络问题**: 检查大模型服务连接

### 日志文件
- 程序运行日志会输出到控制台
- 详细的错误信息会记录在日志中

## 版本历史

- **v2.0**: 添加自动目录检测、智能文件处理、错误处理增强
- **v1.0**: 基础数据处理和报告生成功能

---
*本工具由AI助手开发，用于保险行业数据分析和报告生成* 