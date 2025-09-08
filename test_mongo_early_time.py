import pymongo
from datetime import datetime
import logging
import socket
import os

# 从环境变量读取MongoDB配置信息
MONGO_HOST = os.environ.get('MONGO_HOST', '8.153.160.253')
MONGO_PORT = int(os.environ.get('MONGO_PORT', '3369'))
MONGO_USERNAME = os.environ.get('MONGO_USERNAME', 'root')
MONGO_PASSWORD = os.environ.get('MONGO_PASSWORD', 'your_password_here')
MONGO_AUTH_SOURCE = os.environ.get('MONGO_AUTH_SOURCE', 'admin')
MONGO_DB_NAME = os.environ.get('MONGO_DB_NAME', 'news')

def test_mongo_connection():
    """测试MongoDB连接"""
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
    """连接MongoDB数据库"""
    try:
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

def analyze_collection_times(db, collection_name):
    """分析单个集合的时间字段"""
    print(f"\n📊 分析集合: {collection_name}")
    print("=" * 50)
    
    try:
        collection = db[collection_name]
        
        # 1. 检查集合是否存在
        if collection.count_documents({}) == 0:
            print(f"⚠️  集合 {collection_name} 为空或不存在")
            return None
        
        # 2. 获取一条样本数据，检查字段结构
        sample_doc = collection.find_one()
        if not sample_doc:
            print(f"⚠️  集合 {collection_name} 无法获取样本数据")
            return None
        
        print(f"📋 样本数据结构:")
        for key, value in sample_doc.items():
            if key == '_id':
                continue
            print(f"  {key}: {type(value).__name__} = {value}")
        
        # 3. 检查add_time字段是否存在
        if 'add_time' not in sample_doc:
            print(f"❌ 集合 {collection_name} 中没有找到 'add_time' 字段")
            print(f"   可用字段: {list(sample_doc.keys())}")
            return None
        
        add_time_value = sample_doc['add_time']
        print(f"✅ 找到 add_time 字段，类型: {type(add_time_value).__name__}")
        
        # 4. 查找最早的时间记录
        earliest_doc = collection.find_one(
            {'add_time': {'$exists': True}},
            sort=[('add_time', 1)]  # 1表示升序，即最早的时间
        )
        
        if earliest_doc:
            earliest_time = earliest_doc['add_time']
            print(f"🕐 最早记录时间: {earliest_time}")
            
            # 5. 查找最晚的时间记录
            latest_doc = collection.find_one(
                {'add_time': {'$exists': True}},
                sort=[('add_time', -1)]  # -1表示降序，即最晚的时间
            )
            
            if latest_doc:
                latest_time = latest_doc['add_time']
                print(f"🕐 最晚记录时间: {latest_time}")
                
                # 6. 计算时间跨度
                if isinstance(earliest_time, datetime) and isinstance(latest_time, datetime):
                    time_span = latest_time - earliest_time
                    print(f"📅 时间跨度: {time_span.days} 天")
            
            # 7. 统计不同日期的记录数量
            pipeline = [
                {
                    '$match': {
                        'add_time': {'$exists': True}
                    }
                },
                {
                    '$group': {
                        '_id': {
                            'year': {'$year': '$add_time'},
                            'month': {'$month': '$add_time'},
                            'day': {'$dayOfMonth': '$add_time'}
                        },
                        'count': {'$sum': 1}
                    }
                },
                {
                    '$sort': {'_id': 1}
                },
                {
                    '$limit': 10  # 只显示前10个日期的统计
                }
            ]
            
            daily_stats = list(collection.aggregate(pipeline))
            if daily_stats:
                print(f"📈 前10个日期的记录统计:")
                for stat in daily_stats:
                    date_info = stat['_id']
                    count = stat['count']
                    print(f"  {date_info['year']}-{date_info['month']:02d}-{date_info['day']:02d}: {count} 条记录")
            
            return {
                'collection': collection_name,
                'earliest_time': earliest_time,
                'latest_time': latest_time,
                'total_records': collection.count_documents({'add_time': {'$exists': True}}),
                'sample_doc': sample_doc
            }
        else:
            print(f"❌ 集合 {collection_name} 中没有有效的 add_time 数据")
            return None
            
    except Exception as e:
        print(f"❌ 分析集合 {collection_name} 时出错: {e}")
        return None

def main():
    """主函数"""
    print("🔍 MongoDB时间字段分析工具")
    print("=" * 60)
    
    # 1. 测试网络连接
    if not test_mongo_connection():
        return
    
    # 2. 连接MongoDB
    client, db = connect_mongodb()
    if client is None or db is None:
        return
    
    # 3. 配置日志
    log_filename = f'time_analysis_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'
    logging.basicConfig(
        filename=log_filename, 
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # 4. 定义要分析的集合
    collections = ['bid-data', 'win-bid-data', 'administrative-penalty', 'news-origin']
    
    # 5. 分析每个集合
    results = {}
    for collection_name in collections:
        result = analyze_collection_times(db, collection_name)
        if result:
            results[collection_name] = result
            logging.info(f"Collection {collection_name} analysis completed: {result}")
    
    # 6. 生成汇总报告
    print(f"\n📋 汇总报告")
    print("=" * 60)
    
    if results:
        # 找到所有集合中的最早时间
        all_earliest_times = []
        for collection_name, result in results.items():
            if result['earliest_time']:
                all_earliest_times.append((collection_name, result['earliest_time']))
        
        if all_earliest_times:
            # 按时间排序
            all_earliest_times.sort(key=lambda x: x[1])
            
            print(f"🏆 各集合最早时间排名:")
            for i, (collection_name, earliest_time) in enumerate(all_earliest_times, 1):
                print(f"  {i}. {collection_name}: {earliest_time}")
            
            # 全局最早时间
            global_earliest = all_earliest_times[0]
            print(f"\n🌍 全局最早记录:")
            print(f"   集合: {global_earliest[0]}")
            print(f"   时间: {global_earliest[1]}")
        
        # 统计信息
        print(f"\n📊 各集合统计信息:")
        for collection_name, result in results.items():
            print(f"  {collection_name}:")
            print(f"    总记录数: {result['total_records']}")
            print(f"    最早时间: {result['earliest_time']}")
            print(f"    最晚时间: {result['latest_time']}")
            
            if isinstance(result['earliest_time'], datetime) and isinstance(result['latest_time'], datetime):
                time_span = result['latest_time'] - result['earliest_time']
                print(f"    时间跨度: {time_span.days} 天")
            print()
    
    else:
        print("❌ 没有找到任何有效的集合或时间数据")
    
    # 7. 保存详细报告到文件
    report_filename = f'time_analysis_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt'
    with open(report_filename, 'w', encoding='utf-8') as f:
        f.write("MongoDB时间字段分析报告\n")
        f.write("=" * 50 + "\n")
        f.write(f"分析时间: {datetime.now()}\n\n")
        
        for collection_name, result in results.items():
            f.write(f"集合: {collection_name}\n")
            f.write(f"  最早时间: {result['earliest_time']}\n")
            f.write(f"  最晚时间: {result['latest_time']}\n")
            f.write(f"  总记录数: {result['total_records']}\n")
            f.write("-" * 30 + "\n")
    
    print(f"✅ 详细报告已保存到: {report_filename}")
    print(f"✅ 日志文件已保存到: {log_filename}")
    
    # 8. 关闭连接
    client.close()
    print("\n🎉 分析完成")

if __name__ == "__main__":
    main()