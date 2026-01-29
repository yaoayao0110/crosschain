@echo off
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
echo 正在运行ETH到BTC跨链转移演示...
echo.
python eth_to_btc_demo.py
pause
