# PowerShell脚本：设置UTF-8编码并运行ETH到BTC演示
# 使用方法: .\run_eth_to_btc_demo.ps1

# 设置控制台编码为UTF-8
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
[Console]::InputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

# 设置代码页为UTF-8
chcp 65001 | Out-Null

# 设置Python环境变量
$env:PYTHONIOENCODING = 'utf-8'

# 设置Python路径，确保可以正确导入模块
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$env:PYTHONPATH = "$scriptDir;$scriptDir\..\.."

# 切换到脚本目录
Set-Location $scriptDir

# 运行演示脚本
Write-Host "正在运行ETH到BTC跨链转移演示..." -ForegroundColor Green
Write-Host ""

# 运行Python脚本，捕获错误
try {
    python eth_to_btc_demo.py
    if ($LASTEXITCODE -ne 0) {
        Write-Host "`n脚本执行出错，退出码: $LASTEXITCODE" -ForegroundColor Red
        Write-Host "请检查错误信息 above" -ForegroundColor Yellow
    }
} catch {
    Write-Host "`n发生错误: $_" -ForegroundColor Red
    Write-Host "请确保:" -ForegroundColor Yellow
    Write-Host "  1. 已安装所有依赖: pip install -r ../requirements.txt" -ForegroundColor Yellow
    Write-Host "  2. 已安装ecpy: pip install ecpy" -ForegroundColor Yellow
    Write-Host "  3. Hardhat节点正在运行: npx hardhat node" -ForegroundColor Yellow
}
