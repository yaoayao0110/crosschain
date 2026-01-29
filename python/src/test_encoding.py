# -*- coding: utf-8 -*-
"""测试编码的脚本"""
import sys
import io

# 设置标准输出为UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("测试中文显示：导入成功")
print("Test English: Import successful")

try:
    from eth_to_btc_coordinator import EthToBTCCoordinator
    print("✅ EthToBTCCoordinator 导入成功")
except Exception as e:
    print(f"❌ 导入失败: {e}")
