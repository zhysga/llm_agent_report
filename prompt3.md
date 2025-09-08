# 保险行业数据提取任务记录

## 任务概述
本次任务是从MongoDB数据库中提取保险行业相关数据，并生成结构化的Markdown报告。

## 任务参数
- **数据提取时间范围**: 2025-07-13 到 2025-07-21
- **输出目录**: mongo2md/mongo_20250721/
- **执行时间**: 2025-07-21 12:04:51

## 数据源分析
根据 `mongo_db_time_analyse.log` 分析，发现以下关键信息：

### 时间字段结构
所有MongoDB集合都使用 `add_time` 字段作为时间标识，格式为字符串：`YYYY-MM-DD HH:MM:SS`

### 各集合时间范围
1. **bid-data**: 2025-07-08 15:30:03 到 2025-07-21 09:01:46
2. **win-bid-data**: 2025-07-08 17:09:28 到 2025-07-18 17:55:20
3. **administrative-penalty**: 2025-07-07 10:50:16 到 2025-07-19 09:09:20
4. **news-origin**: 2025-05-08 14:08:01 到 2025-07-21 10:42:52

## 核心分析

### 1. 时间字段处理策略
由于MongoDB中的时间字段是字符串格式，需要：
- 使用字符串比较进行日期过滤
- 避免使用MongoDB的日期聚合函数（会导致错误）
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

### 3. 目录结构设计
- 每次执行创建以日期命名的子目录
- 格式：`mongo_YYYYMMDD`
- 确保数据隔离和版本管理

## 解决方案

### 1. 动态目录创建
```python
def create_output_directory():
    current_date = datetime.now().strftime('%Y%m%d')
    output_dir = f'mongo2md/mongo_{current_date}/'
    os.makedirs(output_dir, exist_ok=True)
    return output_dir
```

### 2. 日期范围计算
```python
def calculate_date_range(target_date=None, days_back=8):
    if target_date:
        end_date = datetime.strptime(target_date, '%Y-%m-%d')
    else:
        end_date = datetime.now()
    
    start_date = end_date - timedelta(days=days_back)
    return start_date, end_date
```

### 3. 数据查询优化
- 使用索引优化查询性能
- 分批处理大量数据
- 错误处理和日志记录

## 技术要点

### 1. MongoDB连接优化
- 使用直接连接模式
- 设置合理的超时时间
- 网络连接测试

### 2. 数据格式处理
- 统一处理缺失字段
- 内容长度控制
- 编码格式确保UTF-8

### 3. 文件生成策略
- 按章节分文件
- 大数据集分批处理
- 保持原有格式不变

## 执行结果
- ✅ 网络连接测试通过
- ✅ MongoDB连接成功
- ✅ 数据查询和过滤正常
- ✅ Markdown文件生成完成
- ✅ 目录结构创建成功

## 注意事项
1. 时间字段为字符串格式，避免使用日期聚合函数
2. 确保网络连接稳定性
3. 大数据量时考虑分批处理
4. 定期清理临时文件

---
*本文件由AI助手自动生成，记录本次数据提取任务的完整信息*
