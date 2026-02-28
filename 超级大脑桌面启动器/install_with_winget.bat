@echo off
chcp 65001 >nul
title 使用Winget安装AI Computer Brain

echo.
echo ============================================
echo    使用Winget安装AI Computer Brain
echo ============================================
echo.

REM 检查Winget是否可用
winget --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [✗] Winget不可用，请确保Windows版本为Windows 10 1709+ 或 Windows 11
    echo     下载地址: https://github.com/microsoft/winget-cli/releases
    pause
    exit /b 1
)

echo [✓] Winget可用
echo.

REM 安装选项菜单
echo 选择安装方式:
echo [1] 完整安装 (推荐) - 安装Python, Docker, Git等
echo [2] 基础安装 - 只安装Python和必要工具
echo [3] 自定义安装 - 手动选择组件
echo [0] 退出
echo.

:menu
set /p choice="请输入选择 (1/2/3/0): "

if "%choice%"=="1" goto :full_install
if "%choice%"=="2" goto :basic_install
if "%choice%"=="3" goto :custom_install
if "%choice%"=="0" goto :exit

echo 无效选择，请重新输入
goto :menu

:full_install
echo.
echo [完整安装] 即将安装以下组件:
echo   - Python 3.11
echo   - Docker Desktop
echo   - Git
echo   - VS Code (可选的IDE)
echo.
set /p confirm="是否继续? (y/n): "
if /i not "%confirm%"=="y" goto :menu

echo.
echo 安装Python 3.11...
winget install Python.Python.3.11 --accept-source-agreements --accept-package-agreements

echo.
echo 安装Docker Desktop...
winget install Docker.DockerDesktop --accept-source-agreements --accept-package-agreements

echo.
echo 安装Git...
winget install Git.Git --accept-source-agreements --accept-package-agreements

echo.
echo 安装VS Code (可选)...
set /p install_vscode="是否安装VS Code? (y/n): "
if /i "%install_vscode%"=="y" (
    winget install Microsoft.VisualStudioCode --accept-source-agreements --accept-package-agreements
)

goto :setup_project

:basic_install
echo.
echo [基础安装] 即将安装以下组件:
echo   - Python 3.11
echo   - Git
echo.
set /p confirm="是否继续? (y/n): "
if /i not "%confirm%"=="y" goto :menu

echo.
echo 安装Python 3.11...
winget install Python.Python.3.11 --accept-source-agreements --accept-package-agreements

echo.
echo 安装Git...
winget install Git.Git --accept-source-agreements --accept-package-agreements

goto :setup_project

:custom_install
echo.
echo [自定义安装] 可选组件:
echo   [1] Python 3.11
echo   [2] Docker Desktop
echo   [3] Git
echo   [4] VS Code
echo   [5] Node.js
echo   [6] PowerShell 7
echo   [0] 开始安装
echo.

set python_install=0
set docker_install=0
set git_install=0
set vscode_install=0
set nodejs_install=0
set pwsh_install=0

:custom_menu
set /p component="选择要安装的组件 (输入数字，多个用空格分隔，0开始安装): "
for %%i in (%component%) do (
    if "%%i"=="1" set python_install=1
    if "%%i"=="2" set docker_install=1
    if "%%i"=="3" set git_install=1
    if "%%i"=="4" set vscode_install=1
    if "%%i"=="5" set nodejs_install=1
    if "%%i"=="6" set pwsh_install=1
    if "%%i"=="0" goto :start_custom_install
)

echo 当前选择:
if %python_install%==1 echo   ✓ Python 3.11
if %docker_install%==1 echo   ✓ Docker Desktop
if %git_install%==1 echo   ✓ Git
if %vscode_install%==1 echo   ✓ VS Code
if %nodejs_install%==1 echo   ✓ Node.js
if %pwsh_install%==1 echo   ✓ PowerShell 7
echo.
goto :custom_menu

:start_custom_install
if %python_install%==1 (
    echo 安装Python 3.11...
    winget install Python.Python.3.11 --accept-source-agreements --accept-package-agreements
)
if %docker_install%==1 (
    echo 安装Docker Desktop...
    winget install Docker.DockerDesktop --accept-source-agreements --accept-package-agreements
)
if %git_install%==1 (
    echo 安装Git...
    winget install Git.Git --accept-source-agreements --accept-package-agreements
)
if %vscode_install%==1 (
    echo 安装VS Code...
    winget install Microsoft.VisualStudioCode --accept-source-agreements --accept-package-agreements
)
if %nodejs_install%==1 (
    echo 安装Node.js...
    winget install OpenJS.NodeJS --accept-source-agreements --accept-package-agreements
)
if %pwsh_install%==1 (
    echo 安装PowerShell 7...
    winget install Microsoft.PowerShell --accept-source-agreements --accept-package-agreements
)

goto :setup_project

:setup_project
echo.
echo ============================================
echo           环境安装完成！
echo ============================================
echo.
echo 接下来需要设置AI Computer Brain项目。
echo.

REM 检查项目是否已存在
if exist "src" (
    echo [✓] 项目文件已存在
) else (
    echo [下载] 下载项目文件...
    REM 这里可以添加项目下载逻辑
    echo 请手动下载项目文件到当前目录
    echo 项目地址: https://github.com/your-repo/ai-computer-brain
    echo.
    pause
)

REM 检查是否运行项目安装脚本
if exist "install_ai_brain.bat" (
    echo 发现项目安装脚本，是否运行?
    set /p run_install="运行 install_ai_brain.bat? (y/n): "
    if /i "%run_install%"=="y" (
        call install_ai_brain.bat
    )
) else (
    echo 未找到项目安装脚本，请确保项目文件完整
)

goto :exit

:exit
echo.
echo 安装完成！按任意键退出...
pause >nul
exit /b 0