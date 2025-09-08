# MongoDB数据导出工具使用说明

## 功能概述

`mongo_to_md.py` 是一个用于从MongoDB数据库中提取保险行业相关数据并生成结构化Markdown报告的工具。

## 新增功能

### 1. 动态目录创建
- 每次执行时自动创建以日期命名的子目录
- 格式：`mongo2md/mongo_YYYYMMDD/`
- 确保数据隔离和版本管理

### 2. 日期范围过滤
- 支持指定日期范围的数据提取
- 默认提取今天往前8天的数据
- 支持自定义日期和天数参数

### 3. 任务记录文件
- 自动生成 `prompt3.md` 文件
- 记录本次任务的完整信息
- 包含核心分析和解决方案

## 使用方法

### 基本用法
```bash
# 使用默认参数（今天往前8天）
python mongo_to_md.py

# 指定日期和天数
python mongo_to_md.py --date 2025-07-15 --days 5

# 只指定天数（以今天为结束日期）
python mongo_to_md.py --days 10
```

### 参数说明
- `--date`: 指定结束日期，格式为 YYYY-MM-DD
- `--days`: 往前推多少天，默认为8天

### 示例
```bash
# 提取2025-07-15往前5天的数据
python mongo_to_md.py --date 2025-07-15 --days 5

# 提取今天往前10天的数据
python mongo_to_md.py --days 10

# 提取2025-07-20往前3天的数据
python mongo_to_md.py --date 2025-07-20 --days 3
```

## 输出结构

### 目录结构
```
finagent4/
├── mongo2md/
│   └── mongo_20250121/          # 动态创建的日期目录
│       ├── crawResult1.md       # 招标信息
│       ├── crawResult2.md       # 中标信息
│       ├── crawResult3.md       # 行政处罚情况
│       ├── crawResult4.md       # 新闻来源（第1批）
│       ├── crawResult5.md       # 新闻来源（第2批）
│       └── ...
├── prompt3.md                   # 任务记录文件
└── mongo_to_md.py              # 主程序
```

### 生成的文件
1. **crawResult1.md**: 上海市保险项目招标信息
2. **crawResult2.md**: 上海市保险项目中标信息
3. **crawResult3.md**: 保险行业行政处罚情况
4. **crawResult4.md**: 保险行业新闻来源（分批处理，每批300条）

## 数据源分析

根据 `mongo_db_time_analyse.log` 分析，工具支持以下数据集合：

### 时间字段结构
- 所有集合使用 `add_time` 字段作为时间标识
- 格式：`YYYY-MM-DD HH:MM:SS`（字符串格式）

### 各集合时间范围
1. **bid-data**: 2025-07-08 15:30:03 到 2025-07-21 09:01:46
2. **win-bid-data**: 2025-07-08 17:09:28 到 2025-07-18 17:55:20
3. **administrative-penalty**: 2025-07-07 10:50:16 到 2025-07-19 09:09:20
4. **news-origin**: 2025-05-08 14:08:01 到 2025-07-21 10:42:52

## 技术特点

### 1. 时间字段处理
- 使用字符串比较进行日期过滤
- 避免MongoDB日期聚合函数（防止错误）
- 在应用层进行日期范围验证

### 2. 数据过滤逻辑
```python
def create_date_filter(start_date, end_date):
    return {
        'add_time': {
            '$gte': start_date.strftime('%Y-%m-%d %H:%M:%S'),
            '$lte': end_date.strftime('%Y-%m-%d %H:%M:%S')
        }
    }
```

### 3. 错误处理
- 网络连接测试
- MongoDB连接验证
- 数据查询异常处理
- 文件生成错误处理

## 测试

运行测试脚本验证功能：
```bash
python test_mongo_to_md.py
```

测试内容包括：
1. 基本功能测试
2. 自定义日期测试
3. 目录创建测试
4. prompt3.md文件创建测试

## 注意事项

1. **时间字段格式**: 所有时间字段为字符串格式，避免使用日期聚合函数
2. **网络连接**: 确保MongoDB服务器连接稳定
3. **数据量**: 大数据量时考虑分批处理
4. **文件清理**: 定期清理临时文件和旧版本目录

## 故障排除

### 常见问题
1. **连接失败**: 检查网络连接和MongoDB服务状态
2. **数据为空**: 检查日期范围是否在有效数据范围内
3. **文件生成失败**: 检查目录权限和磁盘空间

### 日志文件
- `data_log.log`: 程序执行日志
- `prompt3.md`: 任务记录和错误分析

## 版本历史

- **v2.0**: 添加日期过滤、动态目录创建、prompt3.md生成功能
- **v1.0**: 基础数据导出功能

---
*本工具由AI助手开发，用于保险行业数据提取和分析* 