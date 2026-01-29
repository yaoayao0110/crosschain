# PowerShell脚本：上传项目到GitHub
# 使用方法：右键点击此文件，选择"使用PowerShell运行"

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  上传Cross-Chain Token Pool到GitHub" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 检查是否已初始化Git仓库
if (-not (Test-Path ".git")) {
    Write-Host "初始化Git仓库..." -ForegroundColor Yellow
    git init
    Write-Host "✅ Git仓库已初始化" -ForegroundColor Green
} else {
    Write-Host "✅ Git仓库已存在" -ForegroundColor Green
}

Write-Host ""
Write-Host "检查.gitignore文件..." -ForegroundColor Yellow
if (Test-Path ".gitignore") {
    Write-Host "✅ .gitignore文件存在" -ForegroundColor Green
} else {
    Write-Host "⚠️  .gitignore文件不存在，请先创建" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "检查敏感文件..." -ForegroundColor Yellow
if (Test-Path ".env") {
    Write-Host "⚠️  警告: .env文件存在" -ForegroundColor Yellow
    Write-Host "   请确保.env在.gitignore中，不会被提交" -ForegroundColor Yellow
    $confirm = Read-Host "是否继续？(y/n)"
    if ($confirm -ne "y") {
        exit 0
    }
} else {
    Write-Host "✅ 未发现.env文件" -ForegroundColor Green
}

Write-Host ""
Write-Host "添加文件到Git..." -ForegroundColor Yellow
git add .

Write-Host ""
Write-Host "检查待提交的文件..." -ForegroundColor Yellow
$status = git status --short
if ($status) {
    Write-Host "以下文件将被提交:" -ForegroundColor Cyan
    Write-Host $status
    Write-Host ""
    
    $commitMsg = Read-Host "请输入提交信息（直接回车使用默认信息）"
    if ([string]::IsNullOrWhiteSpace($commitMsg)) {
        $commitMsg = "Initial commit: Cross-chain token pool with ETH-BSC and ETH-BTC support"
    }
    
    Write-Host ""
    Write-Host "提交更改..." -ForegroundColor Yellow
    git commit -m $commitMsg
    
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host "下一步操作：" -ForegroundColor Cyan
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "1. 在GitHub上创建新仓库：" -ForegroundColor Yellow
    Write-Host "   https://github.com/new" -ForegroundColor White
    Write-Host ""
    Write-Host "2. 添加远程仓库并推送：" -ForegroundColor Yellow
    Write-Host "   git remote add origin https://github.com/yourusername/crosschain-tokenpool.git" -ForegroundColor White
    Write-Host "   git branch -M main" -ForegroundColor White
    Write-Host "   git push -u origin main" -ForegroundColor White
    Write-Host ""
    Write-Host "或者运行以下命令（替换yourusername为您的GitHub用户名）：" -ForegroundColor Yellow
    Write-Host ""
    $username = Read-Host "请输入您的GitHub用户名"
    if ($username) {
        $repoName = Read-Host "请输入仓库名称（直接回车使用crosschain-tokenpool）"
        if ([string]::IsNullOrWhiteSpace($repoName)) {
            $repoName = "crosschain-tokenpool"
        }
        
        Write-Host ""
        Write-Host "添加远程仓库..." -ForegroundColor Yellow
        git remote add origin "https://github.com/$username/$repoName.git" 2>$null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✅ 远程仓库已添加" -ForegroundColor Green
        } else {
            Write-Host "⚠️  远程仓库可能已存在，尝试更新..." -ForegroundColor Yellow
            git remote set-url origin "https://github.com/$username/$repoName.git"
        }
        
        Write-Host ""
        Write-Host "设置主分支..." -ForegroundColor Yellow
        git branch -M main
        
        Write-Host ""
        Write-Host "推送到GitHub..." -ForegroundColor Yellow
        Write-Host "（可能需要输入GitHub用户名和密码/Token）" -ForegroundColor Yellow
        git push -u origin main
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host ""
            Write-Host "========================================" -ForegroundColor Green
            Write-Host "✅ 上传成功！" -ForegroundColor Green
            Write-Host "========================================" -ForegroundColor Green
            Write-Host ""
            Write-Host "仓库地址: https://github.com/$username/$repoName" -ForegroundColor Cyan
        } else {
            Write-Host ""
            Write-Host "========================================" -ForegroundColor Red
            Write-Host "❌ 推送失败" -ForegroundColor Red
            Write-Host "========================================" -ForegroundColor Red
            Write-Host ""
            Write-Host "可能的原因：" -ForegroundColor Yellow
            Write-Host "1. GitHub仓库尚未创建" -ForegroundColor White
            Write-Host "2. 认证失败（需要使用Personal Access Token）" -ForegroundColor White
            Write-Host "3. 网络问题" -ForegroundColor White
            Write-Host ""
            Write-Host "请手动执行推送命令：" -ForegroundColor Yellow
            Write-Host "git push -u origin main" -ForegroundColor White
        }
    }
} else {
    Write-Host "✅ 没有需要提交的文件" -ForegroundColor Green
    Write-Host "   所有文件都已是最新状态" -ForegroundColor Green
}

Write-Host ""
Write-Host "按任意键退出..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
