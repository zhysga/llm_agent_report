import pymongo
from datetime import datetime, timedelta
import logging
import socket
import os
import argparse

# 从环境变量读取MongoDB配置信息
MONGO_HOST = os.environ.get('MONGO_HOST', '8.153.160.253')
MONGO_PORT = int(os.environ.get('MONGO_PORT', '3369'))
MONGO_USERNAME = os.environ.get('MONGO_USERNAME', 'root')
MONGO_PASSWORD = os.environ.get('MONGO_PASSWORD', 'your_password_here')
MONGO_AUTH_SOURCE = os.environ.get('MONGO_AUTH_SOURCE', 'admin')
MONGO_DB_NAME = os.environ.get('MONGO_DB_NAME', 'news')

def test_network_connection():
    """测试网络连接"""
    print(f"正在测试连接到 {MONGO_HOST}:{MONGO_PORT}...")
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(5)
        result = sock.connect_ex((MONGO_HOST, MONGO_PORT))
        sock.close()
        if result == 0:
            print(f"✅ 网络连接正常")
            return True
        else:
            print(f"❌ 网络连接失败")
            return False
    except Exception as e:
        print(f"❌ 网络测试失败: {e}")
        return False

def connect_mongodb():
    """连接MongoDB"""
    try:
        # 使用直接连接模式
        uri = f"mongodb://{MONGO_USERNAME}:{MONGO_PASSWORD}@{MONGO_HOST}:{MONGO_PORT}/{MONGO_DB_NAME}?authSource={MONGO_AUTH_SOURCE}&directConnection=true"
        print(f"连接URI: {uri.replace(MONGO_PASSWORD, '***')}")
        
        client = pymongo.MongoClient(
            uri,
            serverSelectionTimeoutMS=15000,
            connectTimeoutMS=15000,
            socketTimeoutMS=15000
        )
        
        # 测试连接
        client.admin.command('ping')
        db = client[MONGO_DB_NAME]
        print("✅ MongoDB连接成功")
        return client, db
        
    except Exception as e:
        print(f"❌ MongoDB连接失败: {e}")
        print("请检查：")
        print("1. 服务器地址和端口是否正确")
        print("2. 用户名密码是否正确")
        print("3. 网络连接是否正常")
        print("4. MongoDB服务是否运行")
        return None, None

def create_date_filter(start_date, end_date):
    """创建日期过滤条件，使用publish_time字段"""
    return {
        'publish_time': {
            '$gte': start_date.strftime('%Y-%m-%d %H:%M:%S'),
            '$lte': end_date.strftime('%Y-%m-%d %H:%M:%S')
        }
    }

def get_data_by_date_range(db, collection_name, start_date, end_date, filters=None):
    """根据日期范围获取数据，使用publish_time字段"""
    date_filter = create_date_filter(start_date, end_date)
    
    # 合并其他过滤条件
    if filters:
        query_filter = {'$and': [date_filter, filters]}
    else:
        query_filter = date_filter
    
    try:
        collection = db[collection_name]
        data = list(collection.find(query_filter))
        print(f"✅ {collection_name}: 在 {start_date.strftime('%Y-%m-%d')} 到 {end_date.strftime('%Y-%m-%d')} 期间找到 {len(data)} 条记录")
        return data
    except Exception as e:
        print(f"❌ 查询 {collection_name} 失败: {e}")
        return []

def generate_markdown_files(db, output_dir, start_date, end_date):
    """生成Markdown文件"""
    try:
        # 第一章：上海市保险项目招标投标信息汇总 - 招标信息
        with open(os.path.join(output_dir, 'crawResult1.md'), 'w', encoding='utf-8') as f1:
            f1.write('## 第一章 上海市保险项目招标投标信息汇总\n\n')
            f1.write('### 招标信息\n\n')
            bid_data_list = get_data_by_date_range(
                db, 'bid-data', start_date, end_date,
                {'region': '上海'}
            )
            if bid_data_list:
                for item in bid_data_list:
                    f1.write(f"- {item.get('title', 'N/A')}: {item.get('content', 'N/A')}\n")
                    f1.write('---\n')
            else:
                f1.write("无数据\n---\n")
        
        # 第一章：上海市保险项目招标投标信息汇总 - 中标信息
        with open(os.path.join(output_dir, 'crawResult2.md'), 'w', encoding='utf-8') as f2:
            f2.write('## 第一章 上海市保险项目招标投标信息汇总\n\n')
            f2.write('### 中标信息\n\n')
            win_bid_data_list = get_data_by_date_range(
                db, 'win-bid-data', start_date, end_date,
                {'region': '上海'}
            )
            if win_bid_data_list:
                for item in win_bid_data_list:
                    f2.write(f"- {item.get('title', 'N/A')}: {item.get('content', 'N/A')}\n")
                    f2.write('---\n')
            else:
                f2.write("无数据\n---\n")
        
        # 第二章：行政处罚情况
        with open(os.path.join(output_dir, 'crawResult3.md'), 'w', encoding='utf-8') as f3:
            f3.write('## 第二章 行政处罚情况\n\n')
            penalties_list = get_data_by_date_range(
                db, 'administrative-penalty', start_date, end_date,
                {'category': '保险'}
            )
            if penalties_list:
                for item in penalties_list:
                    if 'description' in item and item['description']:
                        f3.write(f"- {item['description']}\n")
                    else:
                        fields = [f"{k}: {v}" for k, v in item.items() if k != '_id']
                        f3.write(f"- {'; '.join(fields)}\n")
                    f3.write('---\n')
            else:
                f3.write("无数据\n---\n")
        
        # 第三章：新闻来源，分300条写入一个文件
        news_list = get_data_by_date_range(
            db, 'news-origin', start_date, end_date,
            {'category': '保险'}
        )
        batch_size = 300
        total_batches = (len(news_list) + batch_size - 1) // batch_size
        
        for batch_num in range(total_batches):
            start_idx = batch_num * batch_size
            end_idx = start_idx + batch_size
            batch_news = news_list[start_idx:end_idx]
            
            file_num = 4 + batch_num  # 从crawResult4.md开始
            filename = os.path.join(output_dir, f'crawResult{file_num}.md')
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write('## 第三章 新闻来源\n\n')
                if batch_news:
                    for item in batch_news:
                        f.write(f"- {item.get('title', 'N/A')}: {item.get('content', 'N/A')}\n")
                        f.write('---\n')
                else:
                    f.write("无数据\n---\n")
        
        print("✅ 分章节Markdown文件生成成功")
        return True

    except Exception as e:
        print(f"❌ 生成Markdown文件失败: {e}")
        return False



def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='MongoDB数据导出工具')
    parser.add_argument('--date', type=str, help='指定日期 (YYYY-MM-DD格式)')
    parser.add_argument('--days', type=int, default=8, help='往前推多少天 (默认8天)')
    
    args = parser.parse_args()
    
    # 测试网络连接
    if not test_network_connection():
        exit(1)
    
    # 连接MongoDB
    client, db = connect_mongodb()
    if client is None or db is None:
        exit(1)
    
    # 计算日期范围
    if args.date:
        end_date = datetime.strptime(args.date, '%Y-%m-%d')
    else:
        end_date = datetime.now()
    
    start_date = end_date - timedelta(days=args.days)
    
    print(f"📅 数据提取时间范围: {start_date.strftime('%Y-%m-%d')} 到 {end_date.strftime('%Y-%m-%d')} (使用publish_time字段)")
    
    # 创建输出目录
    current_date = datetime.now().strftime('%Y%m%d')
    output_dir = f'mongo2md/mongo_{current_date}/'
    os.makedirs(output_dir, exist_ok=True)
    print(f"📁 输出目录: {output_dir}")
    
    # 配置日志
    logging.basicConfig(filename='data_log.log', level=logging.INFO)
    
    # 统计并记录数据
    collections = ['bid-data', 'win-bid-data', 'administrative-penalty', 'news-origin']
    for collection_name in collections:
        try:
            collection = db[collection_name]
            count = collection.count_documents({})
            logging.info(f'{collection_name} total count: {count}')
            print(f"✅ {collection_name}: 总计 {count} 条记录")
            
            # 获取指定日期范围内的数据
            date_filter = create_date_filter(start_date, end_date)
            filtered_count = collection.count_documents(date_filter)
            print(f"📊 {collection_name}: 在指定时间范围内找到 {filtered_count} 条记录")
            
        except Exception as e:
            logging.error(f'Error accessing {collection_name}: {e}')
            print(f"❌ 访问 {collection_name} 失败: {e}")
    
    # 生成Markdown文件
    if generate_markdown_files(db, output_dir, start_date, end_date):
        print("🎉 数据导出完成")
    else:
        print("❌ 数据导出失败")
    
    client.close()

if __name__ == "__main__":
    main()
