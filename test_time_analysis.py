import pymongo
from datetime import datetime, timedelta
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
        
        # 3. 检查时间字段是否存在（优先检查publish_time，再检查add_time）
        time_field = None
        if 'publish_time' in sample_doc:
            time_field = 'publish_time'
            print(f"✅ 找到 publish_time 字段，类型: {type(sample_doc['publish_time']).__name__}")
        elif 'add_time' in sample_doc:
            time_field = 'add_time'
            print(f"✅ 找到 add_time 字段，类型: {type(sample_doc['add_time']).__name__}")
        else:
            print(f"❌ 集合 {collection_name} 中没有找到 'publish_time' 或 'add_time' 字段")
            print(f"   可用字段: {list(sample_doc.keys())}")
            return None
        
        # 4. 查找最早的时间记录（字符串排序）
        earliest_doc = collection.find_one(
            {time_field: {'$exists': True}},
            sort=[(time_field, 1)]  # 1表示升序，即最早的时间
        )
        
        if earliest_doc:
            earliest_time_str = earliest_doc[time_field]
            print(f"🕐 最早记录时间: {earliest_time_str}")
            
            # 5. 查找最晚的时间记录
            latest_doc = collection.find_one(
                {time_field: {'$exists': True}},
                sort=[(time_field, -1)]  # -1表示降序，即最晚的时间
            )
            
            if latest_doc:
                latest_time_str = latest_doc[time_field]
                print(f"🕐 最晚记录时间: {latest_time_str}")
            
            # 6. 统计总记录数
            total_records = collection.count_documents({time_field: {'$exists': True}})
            print(f"📊 总记录数: {total_records}")
            
            # 7. 对于bidding-news表，额外分析type和region字段
            if collection_name == 'bidding-news':
                print(f"\n📊 bidding-news表特殊分析:")
                
                # 统计type字段的分布
                type_pipeline = [
                    {'$group': {'_id': '$type', 'count': {'$sum': 1}}},
                    {'$sort': {'count': -1}}
                ]
                type_stats = list(collection.aggregate(type_pipeline))
                print(f"  type字段分布:")
                for stat in type_stats:
                    print(f"    {stat['_id']}: {stat['count']}条")
                
                # 统计region字段的分布（只显示前10个）
                region_pipeline = [
                    {'$group': {'_id': '$region', 'count': {'$sum': 1}}},
                    {'$sort': {'count': -1}},
                    {'$limit': 10}
                ]
                region_stats = list(collection.aggregate(region_pipeline))
                print(f"  region字段分布（前10个）:")
                for stat in region_stats:
                    print(f"    {stat['_id']}: {stat['count']}条")
                
                # 检查包含"上海"的记录数
                shanghai_count = collection.count_documents({'region': {'$regex': '上海'}})
                print(f"  包含'上海'的记录数: {shanghai_count}条")
                
                # 检查招标公告和中标公告在上海的记录数
                bid_shanghai = collection.count_documents({'type': '招标公告', 'region': {'$regex': '上海'}})
                win_shanghai = collection.count_documents({'type': '中标公告', 'region': {'$regex': '上海'}})
                print(f"  招标公告(上海): {bid_shanghai}条")
                print(f"  中标公告(上海): {win_shanghai}条")
            
            return {
                'collection': collection_name,
                'time_field': time_field,
                'earliest_time_str': earliest_time_str,
                'latest_time_str': latest_time_str,
                'total_records': total_records
            }
        else:
            print(f"❌ 集合 {collection_name} 中没有有效的 {time_field} 数据")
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
    
    # 3. 分析每个集合，添加bidding-news表
    collections = ['bid-data', 'win-bid-data', 'administrative-penalty', 'news-origin', 'bidding-news']
    results = {}
    
    for collection_name in collections:
        result = analyze_collection_times(db, collection_name)
        if result:
            results[collection_name] = result
    
    # 4. 生成汇总报告
    if results:
        print(f"\n📋 汇总报告")
        print("=" * 60)
        
        print(f"🏆 各集合最早时间:")
        for collection_name, result in results.items():
            time_field = result.get('time_field', 'unknown')
            print(f"  {collection_name} ({time_field}): {result['earliest_time_str']}")
        
        print(f"\n📊 各集合统计信息:")
        for collection_name, result in results.items():
            time_field = result.get('time_field', 'unknown')
            print(f"  {collection_name}:")
            print(f"    时间字段: {time_field}")
            print(f"    总记录数: {result['total_records']}")
            print(f"    最早时间: {result['earliest_time_str']}")
            print(f"    最晚时间: {result['latest_time_str']}")
            print()
    
    # 5. 关闭连接
    client.close()
    print("🎉 分析完成")

if __name__ == "__main__":
    main()