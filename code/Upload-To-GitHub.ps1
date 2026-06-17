<#
.SYNOPSIS
    一键上传代码到 GitHub - 通用脚本（可在任何项目中使用）
.DESCRIPTION
    自动完成：Git初始化 → 添加文件 → 提交 → 创建GitHub仓库 → 推送
.PARAMETER RepoName
    GitHub 仓库名称（必填）
.PARAMETER Description
    仓库描述（可选）
.PARAMETER Private
    是否设为私有仓库（默认公开）
.PARAMETER CommitMessage
    提交信息（可选，默认"初始提交"）
.PARAMETER Proxy
    代理地址（可选，国内网络需要时使用，如 http://127.0.0.1:7890）
.PARAMETER Token
    GitHub Personal Access Token（可选，默认使用已保存的 Token）
.EXAMPLE
    .\Upload-To-GitHub.ps1 -RepoName "my-project" -Description "我的项目" -Private -Proxy "http://127.0.0.1:7890"
.EXAMPLE
    .\Upload-To-GitHub.ps1 -RepoName "my-project" -CommitMessage "初始化项目"
#>

param(
    [Parameter(Mandatory = $true, HelpMessage = "GitHub 仓库名称")]
    [string]$RepoName,

    [Parameter(Mandatory = $false)]
    [string]$Description = "",

    [Parameter(Mandatory = $false)]
    [switch]$Private = $false,

    [Parameter(Mandatory = $false)]
    [string]$CommitMessage = "初始提交",

    [Parameter(Mandatory = $false)]
    [string]$Proxy = "",

    [Parameter(Mandatory = $false)]
    [string]$Token = ""
)

# ============================================
# 配置区 - 修改这里设置默认值
# ============================================
$GITHUB_USERNAME = "dujie2024"
$GITHUB_EMAIL = "158682035@qq.com"
$DEFAULT_TOKEN = "YOUR_GITHUB_TOKEN_HERE"  # 请替换为你的 GitHub Token
$DEFAULT_PROXY = "http://127.0.0.1:7890"

# ============================================
# 主逻辑
# ============================================
function Write-Color {
    param($Color, $Message)
    Write-Host $Message -ForegroundColor $Color
}

function Main {
    # 使用参数或默认值
    $token = if ($Token) { $Token } else { $DEFAULT_TOKEN }
    $proxy = if ($Proxy) { $Proxy } else { $DEFAULT_PROXY }
    $visibility = if ($Private) { "true" } else { "false" }
    $visibilityText = if ($Private) { "私有" } else { "公开" }

    Write-Color Cyan "========================================"
    Write-Color Cyan "  🚀 一键上传代码到 GitHub"
    Write-Color Cyan "========================================"
    Write-Host ""
    Write-Color Yellow "  仓库名称  : $RepoName"
    Write-Color Yellow "  描述      : $Description"
    Write-Color Yellow "  可见性    : $visibilityText"
    Write-Color Yellow "  提交信息  : $CommitMessage"
    Write-Host ""

    # 步骤1：检查是否在 Git 仓库中
    Write-Color Green "[1/6] 检查 Git 仓库状态..."
    $isGitRepo = Test-Path ".git"
    if (-not $isGitRepo) {
        Write-Color Yellow "  → 未初始化，正在初始化..."
        git init
        Write-Color Green "  ✅ Git 仓库已初始化"
    } else {
        Write-Color Green "  ✅ 已是 Git 仓库"
    }

    # 步骤2：配置 Git 用户信息
    Write-Color Green "[2/6] 配置 Git 用户信息..."
    git config user.name $GITHUB_USERNAME
    git config user.email $GITHUB_EMAIL
    Write-Color Green "  ✅ 用户: $GITHUB_USERNAME / $GITHUB_EMAIL"

    # 步骤3：添加所有文件
    Write-Color Green "[3/6] 添加文件到暂存区..."
    git add --all
    $fileCount = (git status --porcelain).Length
    Write-Color Green "  ✅ 已添加文件变更"

    # 步骤4：提交代码
    Write-Color Green "[4/6] 提交代码..."
    git commit -m $CommitMessage
    if ($LASTEXITCODE -ne 0) {
        # 可能没有变更需要提交
        Write-Color Yellow "  ⚠ 没有新的变更需要提交，继续执行..."
    } else {
        Write-Color Green "  ✅ 提交成功"
    }

    # 步骤5：通过 API 创建 GitHub 仓库
    Write-Color Green "[5/6] 创建 GitHub 仓库..."
    try {
        $body = @{
            name = $RepoName
            description = $Description
            private = $Private
            auto_init = $false
        } | ConvertTo-Json

        $headers = @{
            "Authorization" = "token $token"
            "Content-Type" = "application/json"
        }

        # 设置代理（如果指定）
        if ($proxy) {
            $proxyObj = New-Object System.Net.WebProxy($proxy)
            $response = Invoke-WebRequest -Uri "https://api.github.com/user/repos" `
                -Method POST -Headers $headers -Body $body -Proxy $proxyObj
        } else {
            $response = Invoke-WebRequest -Uri "https://api.github.com/user/repos" `
                -Method POST -Headers $headers -Body $body
        }

        $result = $response.Content | ConvertFrom-Json
        $repoUrl = "https://github.com/$GITHUB_USERNAME/$RepoName.git"
        Write-Color Green "  ✅ 仓库创建成功: $($result.html_url)"
    } catch {
        # 可能是仓库已存在
        Write-Color Yellow "  ⚠ 仓库可能已存在，尝试直接推送..."
        $repoUrl = "https://github.com/$GITHUB_USERNAME/$RepoName.git"
    }

    # 步骤6：推送到 GitHub
    Write-Color Green "[6/6] 推送到 GitHub..."

    # 设置远程仓库
    $remoteUrl = "https://$GITHUB_USERNAME`:$token@github.com/$GITHUB_USERNAME/$RepoName.git"
    $remoteExists = git remote
    if ($remoteExists -contains "origin") {
        git remote set-url origin $remoteUrl
    } else {
        git remote add origin $remoteUrl
    }

    # 设置代理并推送
    if ($proxy) {
        git config http.proxy $proxy
        git config https.proxy $proxy
    }

    # 推送
    try {
        git push -u origin master
        if ($LASTEXITCODE -eq 0) {
            Write-Color Green "  ✅ 推送成功！"
        } else {
            # 尝试推送 main 分支
            git branch -M main
            git push -u origin main
            if ($LASTEXITCODE -eq 0) {
                Write-Color Green "  ✅ 推送成功！(main分支)"
            }
        }
    } catch {
        Write-Color Red "  ❌ 推送失败，请检查网络连接或代理设置"
    }

    # 清理代理设置
    if ($proxy) {
        git config --unset http.proxy
        git config --unset https.proxy
    }

    Write-Host ""
    Write-Color Cyan "========================================"
    Write-Color Cyan "  ✅ 全部完成！"
    Write-Color Cyan "========================================"
    Write-Host ""
    Write-Color Green "  仓库地址: https://github.com/$GITHUB_USERNAME/$RepoName"
    Write-Host ""
    Write-Host "  下次更新只需运行："
    Write-Host "    git add ."
    Write-Host '    git commit -m "更新说明"'
    Write-Host "    git push"
    Write-Host ""
}

# 执行主函数
Main