# -*- coding: utf-8 -*-
"""测试错误处理功能"""
import sys
import io

# 设置标准输出为UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("=" * 70)
print("测试错误处理功能")
print("=" * 70)

# 测试错误处理模块导入
try:
    from error_handler import (
        ErrorHandler, ErrorCategory, retry, ErrorContext,
        handle_error, is_retryable_error, classify_error
    )
    print("✅ 错误处理模块导入成功")
except ImportError as e:
    print(f"❌ 错误处理模块导入失败: {e}")
    sys.exit(1)

# 测试错误分类
print("\n测试1: 错误分类")
test_errors = [
    (ConnectionError("Connection timeout"), ErrorCategory.NETWORK),
    (ValueError("Invalid transaction"), ErrorCategory.BLOCKCHAIN),
    (ValueError("Invalid parameter"), ErrorCategory.VALIDATION),
]

for error, expected_category in test_errors:
    category = classify_error(error)
    status = "✅" if category == expected_category else "⚠️"
    print(f"{status} {type(error).__name__}: {category.value} (期望: {expected_category.value})")

# 测试可重试判断
print("\n测试2: 可重试判断")
retryable_errors = [
    ConnectionError("Connection timeout"),
    TimeoutError("Request timeout"),
]

non_retryable_errors = [
    ValueError("Invalid parameter"),
    KeyError("Missing key"),
]

for error in retryable_errors:
    is_retry = is_retryable_error(error)
    status = "✅" if is_retry else "❌"
    print(f"{status} {type(error).__name__}: 可重试={is_retry}")

for error in non_retryable_errors:
    is_retry = is_retryable_error(error)
    status = "✅" if not is_retry else "❌"
    print(f"{status} {type(error).__name__}: 可重试={is_retry}")

# 测试错误格式化
print("\n测试3: 错误格式化")
try:
    raise ValueError("Test error message")
except Exception as e:
    error_msg = handle_error(e, {'operation': 'test', 'param': 'value'})
    print(f"✅ 错误格式化: {error_msg[:80]}...")

# 测试错误上下文
print("\n测试4: 错误上下文管理器")
try:
    with ErrorContext("测试操作", param1="value1", param2="value2"):
        # 模拟操作
        pass
    print("✅ 错误上下文管理器工作正常")
except Exception as e:
    print(f"❌ 错误上下文管理器测试失败: {e}")

# 测试重试装饰器
print("\n测试5: 重试装饰器")
attempt_count = [0]

@retry(max_attempts=3, delay=0.1, backoff=1.0)
def test_retry_function():
    attempt_count[0] += 1
    if attempt_count[0] < 3:
        raise ConnectionError("Simulated network error")
    return "Success"

try:
    result = test_retry_function()
    if result == "Success" and attempt_count[0] == 3:
        print(f"✅ 重试装饰器工作正常 (尝试了{attempt_count[0]}次)")
    else:
        print(f"⚠️  重试装饰器结果异常: result={result}, attempts={attempt_count[0]}")
except Exception as e:
    print(f"❌ 重试装饰器测试失败: {e}")

# 测试模块集成
print("\n测试6: 模块集成")
try:
    from web3_manager import web3_manager
    print("✅ Web3Manager集成成功")
except Exception as e:
    print(f"⚠️  Web3Manager集成测试: {e}")

try:
    from cross_chain_coordinator import cross_chain_coordinator
    print("✅ CrossChainCoordinator集成成功")
except Exception as e:
    print(f"⚠️  CrossChainCoordinator集成测试: {e}")

print("\n" + "=" * 70)
print("测试完成")
print("=" * 70)
