# PowerShell编码修复脚本
# 用于修复Windows PowerShell中文字符显示问题

# 设置控制台代码页为UTF-8
chcp 65001 | Out-Null

# 设置PowerShell编码
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
[Console]::InputEncoding = [System.Text.Encoding]::UTF8
$OutputEncoding = [System.Text.Encoding]::UTF8

# 设置Python环境变量
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONUTF8 = '1'

Write-Host "编码设置完成！" -ForegroundColor Green
Write-Host "当前代码页: $(chcp.com | Select-String -Pattern '\d+')" -ForegroundColor Cyan
Write-Host "输出编码: $([Console]::OutputEncoding.EncodingName)" -ForegroundColor Cyan
Write-Host ""
Write-Host "测试中文显示：导入成功" -ForegroundColor Yellow
