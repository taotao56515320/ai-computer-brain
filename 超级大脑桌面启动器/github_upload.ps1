# AI Computer Brain - GitHub上传脚本
# 使用方法: .\github_upload.ps1 -RepoUrl "https://github.com/yourusername/ai-computer-brain.git"

param(
    [Parameter(Mandatory=$true)]
    [string]$RepoUrl,

    [string]$CommitMessage = "Initial commit: AI Computer Brain desktop automation system",

    [switch]$Force
)

# 设置编码
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

function Write-ColorOutput {
    param([string]$Message, [string]$Color = "White")
    Write-Host $Message -ForegroundColor $Color
}

function Test-GitAvailable {
    try {
        $version = git --version 2>$null
        Write-ColorOutput "  ✓ Git版本: $version" "Green"
        return $true
    } catch {
        Write-ColorOutput "  ✗ Git未安装或不在PATH中" "Red"
        Write-ColorOutput "    请先安装Git: https://git-scm.com/downloads" "Yellow"
        return $false
    }
}

function Initialize-GitRepository {
    Write-ColorOutput "检查Git仓库状态..." "Cyan"

    if (Test-Path ".git") {
        Write-ColorOutput "  ✓ Git仓库已存在" "Green"
        return $true
    }

    Write-ColorOutput "  初始化Git仓库..." "Yellow"
    $result = git init 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-ColorOutput "  ✓ Git仓库初始化成功" "Green"
        return $true
    } else {
        Write-ColorOutput "  ✗ Git仓库初始化失败: $result" "Red"
        return $false
    }
}

function Configure-GitUser {
    Write-ColorOutput "配置Git用户信息..." "Cyan"

    # 检查是否已配置用户名
    $userName = git config user.name 2>$null
    if (!$userName) {
        $name = Read-Host "请输入你的Git用户名"
        git config user.name "$name"
        Write-ColorOutput "  ✓ Git用户名已设置: $name" "Green"
    } else {
        Write-ColorOutput "  ✓ Git用户名: $userName" "Green"
    }

    # 检查是否已配置邮箱
    $userEmail = git config user.email 2>$null
    if (!$userEmail) {
        $email = Read-Host "请输入你的Git邮箱"
        git config user.email "$email"
        Write-ColorOutput "  ✓ Git邮箱已设置: $email" "Green"
    } else {
        Write-ColorOutput "  ✓ Git邮箱: $userEmail" "Green"
    }
}

function Add-RemoteRepository {
    param([string]$Url)

    Write-ColorOutput "配置远程仓库..." "Cyan"

    # 检查是否已有origin远程仓库
    $remotes = git remote 2>$null
    if ($remotes -contains "origin") {
        $currentUrl = git remote get-url origin 2>$null
        if ($currentUrl -eq $Url) {
            Write-ColorOutput "  ✓ 远程仓库已正确配置" "Green"
            return $true
        } else {
            if ($Force) {
                Write-ColorOutput "  强制更新远程仓库URL..." "Yellow"
                git remote set-url origin $Url
            } else {
                Write-ColorOutput "  ⚠ 远程仓库已存在且URL不同" "Yellow"
                $choice = Read-Host "是否更新远程仓库URL? (y/n)"
                if ($choice -eq "y" -or $choice -eq "Y") {
                    git remote set-url origin $Url
                } else {
                    return $false
                }
            }
        }
    } else {
        $result = git remote add origin $Url 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-ColorOutput "  ✓ 远程仓库添加成功" "Green"
        } else {
            Write-ColorOutput "  ✗ 远程仓库添加失败: $result" "Red"
            return $false
        }
    }

    return $true
}

function Add-FilesToGit {
    Write-ColorOutput "添加文件到Git..." "Cyan"

    # 检查.gitignore是否存在
    if (!(Test-Path ".gitignore")) {
        Write-ColorOutput "  ⚠ 未找到.gitignore文件，建议创建以排除不必要的文件" "Yellow"
    }

    # 添加所有文件
    $result = git add . 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-ColorOutput "  ✓ 文件添加成功" "Green"
    } else {
        Write-ColorOutput "  ✗ 文件添加失败: $result" "Red"
        return $false
    }

    # 显示将要提交的文件
    Write-ColorOutput "  将要提交的文件:" "Gray"
    $status = git status --porcelain 2>$null
    if ($status) {
        $status | ForEach-Object { Write-ColorOutput "    $_" "Gray" }
    } else {
        Write-ColorOutput "    无文件变更" "Gray"
    }

    return $true
}

function Commit-Changes {
    param([string]$Message)

    Write-ColorOutput "提交代码变更..." "Cyan"

    # 检查是否有变更
    $changes = git status --porcelain 2>$null
    if (!$changes) {
        Write-ColorOutput "  ⚠ 没有变更需要提交" "Yellow"
        return $true
    }

    $result = git commit -m "$Message" 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-ColorOutput "  ✓ 代码提交成功" "Green"
        Write-ColorOutput "    提交信息: $Message" "Gray"
        return $true
    } else {
        Write-ColorOutput "  ✗ 代码提交失败: $result" "Red"
        return $false
    }
}

function Push-ToGitHub {
    Write-ColorOutput "推送代码到GitHub..." "Cyan"

    # 推送主分支
    $result = git push -u origin main 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-ColorOutput "  ✓ 代码推送成功" "Green"
        return $true
    } else {
        # 尝试推送到master分支（旧版GitHub默认分支）
        Write-ColorOutput "  尝试推送到master分支..." "Yellow"
        $result = git push -u origin master 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-ColorOutput "  ✓ 代码推送成功 (master分支)" "Green"
            return $true
        } else {
            Write-ColorOutput "  ✗ 代码推送失败: $result" "Red"
            Write-ColorOutput "  可能的原因:" "Yellow"
            Write-ColorOutput "    1. 仓库不存在或没有推送权限" "Gray"
            Write-ColorOutput "    2. 需要先在GitHub上创建仓库" "Gray"
            Write-ColorOutput "    3. SSH密钥未配置（推荐使用HTTPS URL）" "Gray"
            return $false
        }
    }
}

function Show-RepositoryInfo {
    Write-ColorOutput "`n" "White"
    Write-ColorOutput ("=" * 60) "Green"
    Write-ColorOutput "              上传成功！🎉" "Green"
    Write-ColorOutput ("=" * 60) "Green"
    Write-ColorOutput "`n项目已成功上传到GitHub！" "White"
    Write-ColorOutput "仓库地址: $RepoUrl" "Cyan"

    # 显示Git状态
    Write-ColorOutput "`nGit信息:" "White"
    Write-ColorOutput "  当前分支: $(git branch --show-current)" "Gray"
    Write-ColorOutput "  最后提交: $(git log -1 --oneline 2>$null)" "Gray"

    Write-ColorOutput "`n接下来你可以:" "White"
    Write-ColorOutput "  1. 在GitHub上查看项目" "Gray"
    Write-ColorOutput "  2. 添加项目描述和README" "Gray"
    Write-ColorOutput "  3. 配置GitHub Actions (CI/CD)" "Gray"
    Write-ColorOutput "  4. 邀请协作者" "Gray"

    Write-ColorOutput "`n常用Git命令:" "White"
    Write-ColorOutput "  git status          # 查看状态" "Gray"
    Write-ColorOutput "  git log --oneline   # 查看提交历史" "Gray"
    Write-ColorOutput "  git pull            # 拉取更新" "Gray"
    Write-ColorOutput "  git push            # 推送变更" "Gray"
}

# 主函数
function Invoke-Main {
    Write-ColorOutput "=== AI Computer Brain - GitHub上传脚本 ===" "Green"
    Write-ColorOutput "仓库URL: $RepoUrl" "Gray"
    Write-ColorOutput "" "White"

    # 检查Git是否可用
    if (!(Test-GitAvailable)) {
        return
    }

    # 初始化Git仓库
    if (!(Initialize-GitRepository)) {
        return
    }

    # 配置Git用户信息
    Configure-GitUser

    # 配置远程仓库
    if (!(Add-RemoteRepository $RepoUrl)) {
        return
    }

    # 添加文件
    if (!(Add-FilesToGit)) {
        return
    }

    # 提交变更
    if (!(Commit-Changes $CommitMessage)) {
        return
    }

    # 推送到GitHub
    if (!(Push-ToGitHub)) {
        return
    }

    # 显示成功信息
    Show-RepositoryInfo
}

# 运行主函数
try {
    Invoke-Main
} catch {
    Write-ColorOutput "`n上传过程中出错: $_" "Red"
    Write-ColorOutput "请检查错误信息并重试" "Yellow"
}