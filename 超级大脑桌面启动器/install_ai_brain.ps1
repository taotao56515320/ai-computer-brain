# AI Computer Brain 一键安装脚本 (PowerShell)
# 使用方法: 在PowerShell中以管理员身份运行此脚本

param(
    [switch]$Force,
    [switch]$SkipConfig,
    [string]$ApiKey,
    [string]$SecretKey
)

# 设置编码
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

function Write-ColorOutput {
    param([string]$Message, [string]$Color = "White")
    Write-Host $Message -ForegroundColor $Color
}

function Test-AdminRights {
    $currentUser = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($currentUser)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Test-Prerequisites {
    Write-ColorOutput "检查系统环境..." "Cyan"

    # 检查Python
    try {
        $pythonVersion = python --version 2>$null
        if ($pythonVersion -match "Python (\d+)\.(\d+)\.(\d+)") {
            $major = [int]$Matches[1]
            $minor = [int]$Matches[2]
            if ($major -ge 3 -and $minor -ge 10) {
                Write-ColorOutput "  ✓ Python $pythonVersion" "Green"
            } else {
                Write-ColorOutput "  ✗ Python版本过低，需要3.10+，当前: $pythonVersion" "Red"
                return $false
            }
        }
    } catch {
        Write-ColorOutput "  ✗ Python未安装或不在PATH中" "Red"
        return $false
    }

    # 检查Docker
    try {
        $dockerVersion = docker --version 2>$null
        Write-ColorOutput "  ✓ Docker: $dockerVersion" "Green"
    } catch {
        Write-ColorOutput "  ✗ Docker未安装或未启动" "Red"
        return $false
    }

    # 检查Docker Compose
    try {
        $composeVersion = docker-compose --version 2>$null
        Write-ColorOutput "  ✓ Docker Compose: $composeVersion" "Green"
    } catch {
        Write-ColorOutput "  ✗ Docker Compose未安装" "Red"
        return $false
    }

    return $true
}

function New-ProjectDirectories {
    Write-ColorOutput "创建项目目录..." "Cyan"
    $dirs = @("logs", "projects", "temp", "plugins", "config")
    foreach ($dir in $dirs) {
        if (!(Test-Path $dir)) {
            New-Item -ItemType Directory -Path $dir -Force | Out-Null
            Write-ColorOutput "  ✓ 创建目录: $dir" "Green"
        } else {
            Write-ColorOutput "  - 目录已存在: $dir" "Gray"
        }
    }
}

function New-ConfigFile {
    Write-ColorOutput "配置项目..." "Cyan"

    if (!(Test-Path ".env")) {
        if (Test-Path ".env.example") {
            Copy-Item ".env.example" ".env"
            Write-ColorOutput "  ✓ 从模板创建 .env 文件" "Green"
        } else {
            Write-ColorOutput "  ✗ 未找到 .env.example 文件" "Red"
            return $false
        }
    } else {
        Write-ColorOutput "  - .env 文件已存在" "Gray"
    }

    # 如果提供了API密钥，自动配置
    if ($ApiKey -and $SecretKey) {
        $envContent = Get-Content ".env" -Raw
        $envContent = $envContent -replace "DOUBAO_API_KEY=.*", "DOUBAO_API_KEY=$ApiKey"
        $envContent = $envContent -replace "DOUBAO_SECRET_KEY=.*", "DOUBAO_SECRET_KEY=$SecretKey"
        $envContent | Set-Content ".env" -Encoding UTF8
        Write-ColorOutput "  ✓ API密钥已自动配置" "Green"
        return $true
    }

    # 检查是否需要手动配置
    $envContent = Get-Content ".env" -Raw
    if ($envContent -match "DOUBAO_API_KEY=your_" -or $envContent -match "DOUBAO_SECRET_KEY=your_") {
        if ($SkipConfig) {
            Write-ColorOutput "  ⚠ 跳过配置检查，请手动编辑 .env 文件" "Yellow"
            return $true
        }

        Write-ColorOutput "" "White"
        Write-ColorOutput "============================================" "Yellow"
        Write-ColorOutput "        需要配置API密钥" "Yellow"
        Write-ColorOutput "============================================" "Yellow"
        Write-ColorOutput "请编辑 .env 文件，配置豆包API信息：" "White"
        Write-ColorOutput "- DOUBAO_API_KEY=你的豆包API密钥" "White"
        Write-ColorOutput "- DOUBAO_SECRET_KEY=你的豆包Secret密钥" "White"
        Write-ColorOutput "" "White"

        $response = Read-Host "是否现在编辑 .env 文件? (y/n)"
        if ($response -eq "y" -or $response -eq "Y") {
            notepad .env
        } else {
            Write-ColorOutput "请手动编辑 .env 文件后重新运行脚本" "Yellow"
            return $false
        }
    }

    Write-ColorOutput "  ✓ 配置检查完成" "Green"
    return $true
}

function Install-PythonDependencies {
    Write-ColorOutput "安装Python依赖..." "Cyan"

    if (!(Test-Path "requirements.txt")) {
        Write-ColorOutput "  ✗ 未找到 requirements.txt 文件" "Red"
        return $false
    }

    try {
        $process = Start-Process -FilePath "pip" -ArgumentList "install -r requirements.txt --quiet" -NoNewWindow -Wait -PassThru
        if ($process.ExitCode -eq 0) {
            Write-ColorOutput "  ✓ Python依赖安装完成" "Green"
            return $true
        } else {
            Write-ColorOutput "  ✗ Python依赖安装失败" "Red"
            return $false
        }
    } catch {
        Write-ColorOutput "  ✗ 安装过程中出错: $_" "Red"
        return $false
    }
}

function Start-DockerServices {
    Write-ColorOutput "启动Docker服务..." "Cyan"

    try {
        $process = Start-Process -FilePath "docker-compose" -ArgumentList "up -d" -NoNewWindow -Wait -PassThru
        if ($process.ExitCode -eq 0) {
            Write-ColorOutput "  ✓ Docker服务启动成功" "Green"
            return $true
        } else {
            Write-ColorOutput "  ✗ Docker服务启动失败" "Red"
            return $false
        }
    } catch {
        Write-ColorOutput "  ✗ 启动过程中出错: $_" "Red"
        return $false
    }
}

function Test-ServiceHealth {
    Write-ColorOutput "验证服务健康状态..." "Cyan"

    # 等待服务启动
    Write-ColorOutput "  等待服务启动..." "Gray"
    Start-Sleep -Seconds 15

    try {
        $response = Invoke-WebRequest -Uri "http://localhost:5000/system_status" -TimeoutSec 10 -ErrorAction Stop
        if ($response.StatusCode -eq 200) {
            Write-ColorOutput "  ✓ 服务健康检查通过" "Green"
            return $true
        }
    } catch {
        Write-ColorOutput "  ✗ 服务健康检查失败" "Red"
        Write-ColorOutput "    错误: $_" "Red"
        return $false
    }

    return $false
}

function Show-UsageInstructions {
    Write-ColorOutput "" "White"
    Write-ColorOutput "============================================" "Green"
    Write-ColorOutput "           安装成功！🎉" "Green"
    Write-ColorOutput "============================================" "Green"
    Write-ColorOutput "" "White"
    Write-ColorOutput "服务访问地址:" "White"
    Write-ColorOutput "  Web界面: http://localhost:5000" "Cyan"
    Write-ColorOutput "  API文档: http://localhost:5000/docs" "Cyan"
    Write-ColorOutput "" "White"
    Write-ColorOutput "测试命令:" "White"
    Write-ColorOutput '  curl "http://localhost:5000/send_command?prompt=你好"' "Gray"
    Write-ColorOutput "" "White"
    Write-ColorOutput "管理命令:" "White"
    Write-ColorOutput "  查看日志: docker-compose logs -f" "Gray"
    Write-ColorOutput "  停止服务: docker-compose down" "Gray"
    Write-ColorOutput "  重启服务: docker-compose restart" "Gray"
    Write-ColorOutput "" "White"

    $openBrowser = Read-Host "是否现在打开浏览器访问Web界面? (y/n)"
    if ($openBrowser -eq "y" -or $openBrowser -eq "Y") {
        Start-Process "http://localhost:5000"
    }
}

# 主函数
function Invoke-Main {
    Write-ColorOutput "=== AI Computer Brain 一键安装脚本 ===" "Green"
    Write-ColorOutput "PowerShell版本: $($PSVersionTable.PSVersion)" "Gray"
    Write-ColorOutput "" "White"

    # 检查管理员权限
    if (!(Test-AdminRights)) {
        Write-ColorOutput "请以管理员身份运行此脚本！" "Red"
        Write-ColorOutput "右键PowerShell，选择'以管理员身份运行'" "Yellow"
        return
    }

    # 检查前置条件
    if (!(Test-Prerequisites)) {
        Write-ColorOutput "请先安装必要的环境组件" "Red"
        return
    }

    # 创建项目目录
    New-ProjectDirectories

    # 配置项目
    if (!(New-ConfigFile)) {
        return
    }

    # 安装Python依赖
    if (!(Install-PythonDependencies)) {
        return
    }

    # 启动Docker服务
    if (!(Start-DockerServices)) {
        Write-ColorOutput "尝试手动启动服务..." "Yellow"
        Write-ColorOutput "运行命令: python -m src.main" "Gray"
        return
    }

    # 验证服务
    if (!(Test-ServiceHealth)) {
        Write-ColorOutput "服务启动可能有问题，请检查日志" "Yellow"
        Write-ColorOutput "查看日志: docker-compose logs" "Gray"
        return
    }

    # 显示使用说明
    Show-UsageInstructions
}

# 运行主函数
Invoke-Main