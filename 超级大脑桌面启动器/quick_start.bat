@echo off
chcp 65001 >nul
title AI Computer Brain 快速启动

echo.
echo ============================================
echo       AI Computer Brain 快速启动
echo ============================================
echo.

REM 检查服务是否已经在运行
tasklist /FI "IMAGENAME eq python.exe" 2>NUL | find /I /N "python.exe">NUL
if %ERRORLEVEL% EQU 0 (
    echo [✓] 检测到服务正在运行
    goto :open_browser
)

REM 检查Docker服务
docker ps 2>NUL | find "ai-computer-brain" >NUL
if %ERRORLEVEL% EQU 0 (
    echo [✓] Docker服务正在运行
    goto :open_browser
)

REM 检查配置文件
if not exist ".env" (
    echo [✗] 未找到配置文件，请先运行完整安装脚本
    echo     运行: install_ai_brain.bat
    pause
    exit /b 1
)

REM 检查API配置
findstr "DOUBAO_API_KEY=your_" .env >nul
if %ERRORLEVEL% EQU 0 (
    echo [✗] 请先配置豆包API密钥
    echo 编辑 .env 文件，将 your_doubao_api_key 替换为实际密钥
    notepad .env
    goto :check_config
)

echo.
echo 选择启动方式:
echo [1] Docker方式 (推荐)
echo [2] 直接Python运行
echo [0] 退出
echo.

set /p choice="请输入选择 (1/2/0): "

if "%choice%"=="1" goto :docker_start
if "%choice%"=="2" goto :python_start
if "%choice%"=="0" goto :exit
goto :menu

:docker_start
echo.
echo [Docker] 检查Docker服务...
docker --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [✗] Docker未安装或未启动
    echo 请先启动 Docker Desktop
    pause
    exit /b 1
)

echo [Docker] 启动服务...
docker-compose up -d
if %ERRORLEVEL% EQU 0 (
    echo [✓] Docker服务启动成功
    goto :wait_and_test
) else (
    echo [✗] Docker服务启动失败
    echo 尝试Python方式...
    goto :python_start
)

:python_start
echo.
echo [Python] 检查Python环境...
python --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [✗] Python未安装
    pause
    exit /b 1
)

echo [Python] 检查依赖...
python -c "import flask, requests" >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [Python] 安装依赖...
    pip install -r requirements.txt --quiet
    if %ERRORLEVEL% NEQ 0 (
        echo [✗] 依赖安装失败
        pause
        exit /b 1
    )
)

echo [Python] 启动服务...
start "AI Computer Brain" python -m src.main
echo [✓] Python服务启动成功
goto :wait_and_test

:wait_and_test
echo.
echo 等待服务启动...
timeout /t 10 /nobreak >nul

echo 测试服务连接...
curl -s http://localhost:5000/system_status >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo [✓] 服务连接测试通过
) else (
    echo [⚠] 服务连接测试失败，请稍后手动检查
)

:open_browser
echo.
echo ============================================
echo           服务启动完成！
echo ============================================
echo.
echo 访问地址:
echo   Web界面: http://localhost:5000
echo   API文档: http://localhost:5000/docs
echo.
echo 管理命令:
echo   查看日志: docker-compose logs -f
echo   停止服务: docker-compose down
echo   重启服务: docker-compose restart
echo.

set /p open_browser="是否现在打开浏览器? (y/n): "
if /i "%open_browser%"=="y" (
    start http://localhost:5000
    echo 已打开浏览器
) else (
    echo 请手动打开浏览器访问: http://localhost:5000
)

echo.
echo 按任意键退出...
pause >nul
goto :exit

:menu
echo.
echo 无效选择，请重新选择。
goto :menu

:check_config
echo.
echo 配置检查完成，继续启动...
goto :menu

:exit
exit /b 0