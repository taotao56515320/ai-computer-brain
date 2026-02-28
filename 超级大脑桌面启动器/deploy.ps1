# AI Computer Brain 自动化部署脚本
# 功能：一键下载、安装、配置和启动项目
# 使用方法：在PowerShell中运行： .\deploy.ps1

param(
    [string]$ProjectUrl = "https://github.com/your-repo/ai-computer-brain/archive/main.zip",
    [string]$InstallPath = "$env:USERPROFILE\Desktop\AI_Brain",
    [switch]$UseDocker = $true,
    [switch]$AutoStart = $true,
    [string]$ApiKey,
    [string]$SecretKey
)

# 设置错误处理
$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

function Write-ColorOutput {
    param([string]$Message, [string]$Color = "White")
    Write-Host $Message -ForegroundColor $Color
}

function Write-Step {
    param([string]$Message, [int]$Step, [int]$TotalSteps)
    Write-ColorOutput "`n[$Step/$TotalSteps] $Message" "Cyan"
}

function Test-InternetConnection {
    try {
        $test = Invoke-WebRequest -Uri "https://www.google.com" -TimeoutSec 5 -ErrorAction Stop
        return $true
    } catch {
        return $false
    }
}

function Install-Chocolatey {
    Write-ColorOutput "安装Chocolatey包管理器..." "Yellow"
    try {
        Set-ExecutionPolicy Bypass -Scope Process -Force
        [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
        Invoke-Expression ((New-Object System.Net.WebClient).DownloadString('https://chocolatey.org/install.ps1'))
        refreshenv
        Write-ColorOutput "  ✓ Chocolatey安装完成" "Green"
        return $true
    } catch {
        Write-ColorOutput "  ✗ Chocolatey安装失败: $_" "Red"
        return $false
    }
}

function Install-WithChocolatey {
    param([string[]]$Packages)

    if (!(Get-Command choco -ErrorAction SilentlyContinue)) {
        if (!(Install-Chocolatey)) {
            return $false
        }
    }

    foreach ($package in $Packages) {
        Write-ColorOutput "安装 $package..." "Yellow"
        try {
            & choco install $package -y --no-progress
            Write-ColorOutput "  ✓ $package 安装完成" "Green"
        } catch {
            Write-ColorOutput "  ✗ $package 安装失败: $_" "Red"
            return $false
        }
    }
    return $true
}

function Download-Project {
    param([string]$Url, [string]$Destination)

    Write-ColorOutput "下载项目文件..." "Yellow"
    try {
        if ($Url -match "\.zip$") {
            # 下载ZIP文件
            $zipPath = "$Destination\temp_project.zip"
            Invoke-WebRequest -Uri $Url -OutFile $zipPath -UseBasicParsing

            # 解压
            Write-ColorOutput "解压项目文件..." "Yellow"
            Expand-Archive -Path $zipPath -DestinationPath $Destination -Force

            # 移动文件到正确位置
            $extractedFolder = Get-ChildItem $Destination -Directory | Where-Object { $_.Name -match "ai-computer-brain" } | Select-Object -First 1
            if ($extractedFolder) {
                $sourcePath = $extractedFolder.FullName
                $files = Get-ChildItem $sourcePath
                foreach ($file in $files) {
                    Move-Item $file.FullName $Destination -Force
                }
                Remove-Item $sourcePath -Recurse -Force
            }

            Remove-Item $zipPath -Force
        } else {
            # Git克隆（如果支持）
            Write-ColorOutput "克隆Git仓库..." "Yellow"
            & git clone $Url $Destination
        }

        Write-ColorOutput "  ✓ 项目下载完成" "Green"
        return $true
    } catch {
        Write-ColorOutput "  ✗ 项目下载失败: $_" "Red"
        return $false
    }
}

function Setup-Environment {
    Write-ColorOutput "配置Python环境..." "Yellow"

    try {
        # 创建虚拟环境
        & python -m venv venv
        Write-ColorOutput "  ✓ 虚拟环境创建完成" "Green"

        # 激活虚拟环境并安装依赖
        & .\venv\Scripts\activate
        Write-ColorOutput "  ✓ 虚拟环境激活完成" "Green"

        # 升级pip
        & python -m pip install --upgrade pip
        Write-ColorOutput "  ✓ pip升级完成" "Green"

        return $true
    } catch {
        Write-ColorOutput "  ✗ 环境配置失败: $_" "Red"
        return $false
    }
}

function Install-Dependencies {
    Write-ColorOutput "安装项目依赖..." "Yellow"

    try {
        if (Test-Path "requirements.txt") {
            & pip install -r requirements.txt
            Write-ColorOutput "  ✓ Python依赖安装完成" "Green"
        } else {
            Write-ColorOutput "  ⚠ 未找到requirements.txt，跳过依赖安装" "Yellow"
        }
        return $true
    } catch {
        Write-ColorOutput "  ✗ 依赖安装失败: $_" "Red"
        return $false
    }
}

function Configure-Application {
    Write-ColorOutput "配置应用程序..." "Yellow"

    try {
        # 复制环境配置
        if (Test-Path ".env.example") {
            Copy-Item ".env.example" ".env"
            Write-ColorOutput "  ✓ 配置文件创建完成" "Green"
        }

        # 配置API密钥
        if ($ApiKey -and $SecretKey) {
            $envContent = Get-Content ".env" -Raw
            $envContent = $envContent -replace "DOUBAO_API_KEY=.*", "DOUBAO_API_KEY=$ApiKey"
            $envContent = $envContent -replace "DOUBAO_SECRET_KEY=.*", "DOUBAO_SECRET_KEY=$SecretKey"
            $envContent | Set-Content ".env" -Encoding UTF8
            Write-ColorOutput "  ✓ API密钥配置完成" "Green"
        } elseif (Test-Path ".env") {
            Write-ColorOutput "  ⚠ 请手动编辑.env文件配置API密钥" "Yellow"
        }

        return $true
    } catch {
        Write-ColorOutput "  ✗ 配置失败: $_" "Red"
        return $false
    }
}

function Start-Application {
    if ($UseDocker) {
        Write-ColorOutput "启动Docker服务..." "Yellow"
        try {
            & docker-compose up -d
            Write-ColorOutput "  ✓ Docker服务启动完成" "Green"
            return $true
        } catch {
            Write-ColorOutput "  ✗ Docker启动失败: $_" "Red"
            return $false
        }
    } else {
        Write-ColorOutput "启动应用程序..." "Yellow"
        try {
            $scriptBlock = {
                & python -m src.main
            }
            Start-Job -ScriptBlock $scriptBlock -Name "AI_Brain_App"
            Write-ColorOutput "  ✓ 应用程序启动完成" "Green"
            return $true
        } catch {
            Write-ColorOutput "  ✗ 应用程序启动失败: $_" "Red"
            return $false
        }
    }
}

function Test-Application {
    Write-ColorOutput "验证应用程序..." "Yellow"

    Start-Sleep -Seconds 10

    try {
        $response = Invoke-WebRequest -Uri "http://localhost:5000/system_status" -TimeoutSec 10
        if ($response.StatusCode -eq 200) {
            Write-ColorOutput "  ✓ 应用程序验证通过" "Green"
            return $true
        }
    } catch {
        Write-ColorOutput "  ✗ 应用程序验证失败: $_" "Red"
        return $false
    }

    return $false
}

function Show-SuccessMessage {
    Write-ColorOutput "`n" "White"
    Write-ColorOutput ("=" * 60) "Green"
    Write-ColorOutput "              部署成功！🎉" "Green"
    Write-ColorOutput ("=" * 60) "Green"
    Write-ColorOutput "`n项目路径: $InstallPath" "White"
    Write-ColorOutput "Web界面: http://localhost:5000" "Cyan"
    Write-ColorOutput "API文档: http://localhost:5000/docs" "Cyan"
    Write-ColorOutput "`n管理命令:" "White"
    Write-ColorOutput "  查看日志: docker-compose logs -f" "Gray"
    Write-ColorOutput "  停止服务: docker-compose down" "Gray"
    Write-ColorOutput "  重启服务: docker-compose restart" "Gray"
    Write-ColorOutput "`n测试命令:" "White"
    Write-ColorOutput '  curl "http://localhost:5000/send_command?prompt=你好"' "Gray"

    if ($AutoStart) {
        Start-Process "http://localhost:5000"
        Write-ColorOutput "`n已自动打开浏览器访问Web界面" "Green"
    }
}

# 主部署流程
function Invoke-MainDeployment {
    Write-ColorOutput "=== AI Computer Brain 自动化部署脚本 ===" "Green"
    Write-ColorOutput "项目URL: $ProjectUrl" "Gray"
    Write-ColorOutput "安装路径: $InstallPath" "Gray"
    Write-ColorOutput "使用Docker: $UseDocker" "Gray"
    Write-ColorOutput "" "White"

    $step = 0
    $totalSteps = 8

    # 检查网络连接
    $step++
    Write-Step "检查网络连接" $step $totalSteps
    if (!(Test-InternetConnection)) {
        Write-ColorOutput "  ✗ 网络连接失败，请检查网络设置" "Red"
        return
    }
    Write-ColorOutput "  ✓ 网络连接正常" "Green"

    # 检查管理员权限
    $step++
    Write-Step "检查管理员权限" $step $totalSteps
    if (!(Test-AdminRights)) {
        Write-ColorOutput "  ⚠ 建议以管理员身份运行以获得最佳体验" "Yellow"
    } else {
        Write-ColorOutput "  ✓ 管理员权限确认" "Green"
    }

    # 安装系统依赖
    $step++
    Write-Step "安装系统依赖" $step $totalSteps
    $packages = @("python311", "git", "docker-desktop")
    if (!(Install-WithChocolatey $packages)) {
        Write-ColorOutput "  ⚠ 部分依赖安装失败，请手动安装后继续" "Yellow"
    }

    # 创建安装目录
    $step++
    Write-Step "创建安装目录" $step $totalSteps
    if (!(Test-Path $InstallPath)) {
        New-Item -ItemType Directory -Path $InstallPath -Force | Out-Null
    }
    Set-Location $InstallPath
    Write-ColorOutput "  ✓ 安装目录创建完成" "Green"

    # 下载项目
    $step++
    Write-Step "下载项目文件" $step $totalSteps
    if (!(Download-Project $ProjectUrl $InstallPath)) {
        return
    }

    # 配置环境
    $step++
    Write-Step "配置Python环境" $step $totalSteps
    if (!(Setup-Environment)) {
        return
    }

    # 安装依赖
    $step++
    Write-Step "安装项目依赖" $step $totalSteps
    if (!(Install-Dependencies)) {
        return
    }

    # 配置应用程序
    $step++
    Write-Step "配置应用程序" $step $totalSteps
    if (!(Configure-Application)) {
        return
    }

    # 启动应用程序
    $step++
    Write-Step "启动应用程序" $step $totalSteps
    if (!(Start-Application)) {
        return
    }

    # 验证应用程序
    $step++
    Write-Step "验证应用程序" $step $totalSteps
    Test-Application

    # 显示成功信息
    Show-SuccessMessage
}

function Test-AdminRights {
    try {
        $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
        $principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
        return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    } catch {
        return $false
    }
}

# 运行主函数
try {
    Invoke-MainDeployment
} catch {
    Write-ColorOutput "`n部署过程中出错: $_" "Red"
    Write-ColorOutput "请检查错误信息并重试，或联系技术支持" "Yellow"
}