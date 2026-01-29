"""
设置Python输出编码为UTF-8
在运行脚本前导入此模块可以确保中文正确显示
"""
import sys
import io

# 设置标准输出和错误输出为UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
if sys.stderr.encoding != 'utf-8':
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 设置环境变量
import os
os.environ['PYTHONIOENCODING'] = 'utf-8'

print("Python编码已设置为UTF-8")
