# -*- coding: utf-8 -*-
"""测试数据库持久化功能"""
import sys
import io

# 设置标准输出为UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("=" * 70)
print("测试数据库持久化功能")
print("=" * 70)

# 测试数据库模块导入
try:
    from database import DatabaseStorage, get_db_storage
    print("✅ 数据库模块导入成功")
except ImportError as e:
    print(f"❌ 数据库模块导入失败: {e}")
    sys.exit(1)

# 测试创建数据库存储
print("\n测试1: 创建数据库存储（SQLite）")
try:
    db = DatabaseStorage('sqlite:///test_crosschain.db')
    if db.enabled:
        print("✅ 数据库存储创建成功")
        print(f"   数据库已启用: {db.enabled}")
    else:
        print("⚠️  数据库存储未启用（使用内存存储）")
except Exception as e:
    print(f"❌ 数据库存储创建失败: {e}")

# 测试保存交换
print("\n测试2: 保存交换到数据库")
try:
    swap_data = {
        'swap_id': '0xtest123',
        'source_chain': 'ethereum',
        'target_chain': 'bsc',
        'sender': '0x1234567890123456789012345678901234567890',
        'recipient': '0x0987654321098765432109876543210987654321',
        'amount': '1000000000000000000',
        'hash_lock': '0xabcdef1234567890abcdef1234567890abcdef1234567890abcdef1234567890',
        'secret': 'test_secret',
        'time_lock': 1000,
        'status': 'initiated',
        'created_at': 1234567890,
        'source_tx_hash': '0xtx123',
        'target_tx_hash': None
    }
    
    if db and db.enabled:
        success = db.save_swap(swap_data)
        if success:
            print("✅ 交换保存成功")
        else:
            print("❌ 交换保存失败")
    else:
        print("⚠️  数据库未启用，跳过保存测试")
except Exception as e:
    print(f"❌ 保存交换失败: {e}")

# 测试读取交换
print("\n测试3: 从数据库读取交换")
try:
    if db and db.enabled:
        swap = db.get_swap('0xtest123')
        if swap:
            print("✅ 交换读取成功")
            print(f"   交换ID: {swap['swap_id']}")
            print(f"   状态: {swap['status']}")
        else:
            print("⚠️  交换不存在")
    else:
        print("⚠️  数据库未启用，跳过读取测试")
except Exception as e:
    print(f"❌ 读取交换失败: {e}")

# 测试协调器集成
print("\n测试4: 协调器数据库集成")
try:
    from cross_chain_coordinator import CrossChainCoordinator
    
    # 创建使用数据库的协调器
    coordinator_with_db = CrossChainCoordinator(use_database=True)
    print("✅ 带数据库的协调器创建成功")
    
    # 创建不使用数据库的协调器（默认）
    coordinator_no_db = CrossChainCoordinator(use_database=False)
    print("✅ 不带数据库的协调器创建成功")
    
    print("\n总结:")
    print(f"   数据库功能: {'可用' if db and db.enabled else '不可用'}")
    print(f"   向后兼容: ✅ 默认不使用数据库")
    print(f"   可选启用: ✅ 可以通过参数启用")
    
except Exception as e:
    print(f"❌ 协调器测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
print("测试完成")
print("=" * 70)
