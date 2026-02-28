@echo off
chcp 65001 >nul
title AI Computer Brain 一键安装脚本

echo.
echo ============================================
echo     AI Computer Brain 一键安装脚本
echo ============================================
echo.

REM 检查管理员权限
net session >nul 2>&1
if %errorLevel% == 0 (
    echo [✓] 管理员权限检查通过
) else (
    echo [✗] 请以管理员身份运行此脚本！
    echo.
    echo 右键此文件，选择"以管理员身份运行"
    pause
    exit /b 1
)

echo [1/8] 检查系统环境...
python --version >nul 2>&1
if %errorLevel% == 0 (
    echo [✓] Python 已安装
) else (
    echo [✗] Python 未安装，请先运行环境安装脚本
    echo     运行: install_environment.ps1
    pause
    exit /b 1
)

docker --version >nul 2>&1
if %errorLevel% == 0 (
    echo [✓] Docker 已安装
) else (
    echo [✗] Docker 未安装，请先运行环境安装脚本
    pause
    exit /b 1
)

echo.
echo [2/8] 创建项目目录...
if not exist "logs" mkdir logs
if not exist "projects" mkdir projects
if not exist "temp" mkdir temp
echo [✓] 项目目录创建完成

echo.
echo [3/8] 检查配置文件...
if exist ".env" (
    echo [✓] 配置文件已存在
) else (
    if exist ".env.example" (
        copy .env.example .env >nul
        echo [✓] 已从模板创建配置文件
        echo.
        echo ============================================
        echo     重要提示！
        echo ============================================
        echo 请编辑 .env 文件，配置以下必需参数：
        echo - DOUBAO_API_KEY=你的豆包API密钥
        echo - DOUBAO_SECRET_KEY=你的豆包Secret密钥
        echo.
        echo 按任意键继续配置...
        pause >nul
        notepad .env
    ) else (
        echo [✗] 未找到 .env.example 文件
        pause
        exit /b 1
    )
)

echo.
echo [4/8] 验证API配置...
findstr "DOUBAO_API_KEY=your_" .env >nul
if %errorLevel% == 0 (
    echo [✗] 请先配置豆包API密钥！
    echo 编辑 .env 文件，将 your_doubao_api_key 替换为实际密钥
    notepad .env
    goto :config_check
)

findstr "DOUBAO_SECRET_KEY=your_" .env >nul
if %errorLevel% == 0 (
    echo [✗] 请先配置豆包Secret密钥！
    echo 编辑 .env 文件，将 your_doubao_secret_key 替换为实际密钥
    notepad .env
    goto :config_check
)

echo [✓] API配置验证通过

echo.
echo [5/8] 安装Python依赖...
pip install -r requirements.txt --quiet
if %errorLevel% == 0 (
    echo [✓] Python依赖安装完成
) else (
    echo [✗] Python依赖安装失败
    echo 请检查网络连接或手动运行: pip install -r requirements.txt
    pause
    exit /b 1
)

echo.
echo [6/8] 启动Docker服务...
docker-compose up -d
if %errorLevel% == 0 (
    echo [✓] Docker服务启动成功
) else (
    echo [✗] Docker服务启动失败
    echo 请检查Docker Desktop是否正在运行
    pause
    exit /b 1
)

echo.
echo [7/8] 等待服务启动...
timeout /t 10 /nobreak >nul

echo.
echo [8/8] 验证安装...
curl -s http://localhost:5000/system_status >nul 2>&1
if %errorLevel% == 0 (
    echo [✓] 服务验证通过
    echo.
    echo ============================================
    echo     安装成功！🎉
    echo ============================================
    echo.
    echo 服务访问地址:
    echo   Web界面: http://localhost:5000
    echo   API文档: http://localhost:5000/docs
    echo.
    echo 测试命令:
    echo   curl "http://localhost:5000/send_command?prompt=你好"
    echo.
    echo 查看日志:
    echo   docker-compose logs -f
    echo.
    echo 停止服务:
    echo   docker-compose down
    echo.
    echo 按任意键打开浏览器...
    pause >nul
    start http://localhost:5000
) else (
    echo [✗] 服务验证失败
    echo 请检查日志: docker-compose logs
    echo 或手动启动: python -m src.main
    pause
)

exit /b 0

:config_check
echo.
echo 重新检查配置...
goto :eof