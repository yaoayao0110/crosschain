@echo off
chcp 65001 >nul
echo ========================================
echo   上传Cross-Chain Token Pool到GitHub
echo ========================================
echo.

REM 检查是否已初始化Git仓库
if not exist ".git" (
    echo 初始化Git仓库...
    git init
    echo ✅ Git仓库已初始化
) else (
    echo ✅ Git仓库已存在
)

echo.
echo 检查.gitignore文件...
if exist ".gitignore" (
    echo ✅ .gitignore文件存在
) else (
    echo ⚠️  .gitignore文件不存在，请先创建
    pause
    exit /b 1
)

echo.
echo 检查敏感文件...
if exist ".env" (
    echo ⚠️  警告: .env文件存在
    echo    请确保.env在.gitignore中，不会被提交
    pause
) else (
    echo ✅ 未发现.env文件
)

echo.
echo 添加文件到Git...
git add .

echo.
echo 检查待提交的文件...
git status --short

echo.
echo ========================================
echo 下一步操作：
echo ========================================
echo.
echo 1. 在GitHub上创建新仓库：
echo    https://github.com/new
echo.
echo 2. 运行以下命令（替换yourusername为您的GitHub用户名）：
echo    git commit -m "Initial commit: Cross-chain token pool"
echo    git remote add origin https://github.com/yourusername/crosschain-tokenpool.git
echo    git branch -M main
echo    git push -u origin main
echo.
echo 详细步骤请参考：GITHUB_UPLOAD_GUIDE.md
echo.
pause
