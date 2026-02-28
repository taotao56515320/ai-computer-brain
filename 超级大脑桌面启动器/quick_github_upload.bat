@echo off
chcp 65001 >nul
title 快速上传到GitHub

echo.
echo ============================================
echo      快速上传AI Computer Brain到GitHub
echo ============================================
echo.
echo 此脚本将自动创建仓库URL并上传项目
echo.

REM 检查Git是否安装
git --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [✗] Git未安装！
    echo 请先安装Git: https://git-scm.com/downloads
    echo.
    pause
    exit /b 1
)

echo [✓] Git已安装
echo.

REM 获取GitHub用户名
set /p github_username="请输入你的GitHub用户名: "
if "%github_username%"=="" (
    echo [✗] 用户名不能为空！
    pause
    exit /b 1
)

REM 设置仓库名称
set repo_name=ai-computer-brain
set /p custom_repo_name="仓库名称 (默认: ai-computer-brain): "
if not "%custom_repo_name%"=="" set repo_name=%custom_repo_name%

REM 构造仓库URL
set repo_url=https://github.com/%github_username%/%repo_name%.git

echo.
echo 仓库信息:
echo   用户名: %github_username%
echo   仓库名: %repo_name%
echo   完整URL: %repo_url%
echo.

REM 确认信息
set /p confirm="信息是否正确? (y/n): "
if /i not "%confirm%"=="y" (
    echo 操作已取消。
    pause
    exit /b 0
)

echo.
echo ============================================
echo     重要提醒：请先在GitHub上创建仓库
echo ============================================
echo.
echo 1. 访问: https://github.com
echo 2. 点击 "New repository"
echo 3. 仓库名称: %repo_name%
echo 4. 描述: AI Computer Brain - 智能桌面自动化系统
echo 5. 保持公开或设为私有
echo 6. 不要勾选任何初始化选项
echo 7. 点击 "Create repository"
echo.
set /p ready="是否已创建GitHub仓库? (y/n): "
if /i not "%ready%"=="y" (
    echo.
    echo 请先创建仓库，然后重新运行此脚本。
    echo 浏览器将打开GitHub创建仓库页面...
    start https://github.com/new
    pause
    exit /b 0
)

echo.
echo 开始上传项目...
echo.

REM 执行上传
powershell -ExecutionPolicy Bypass -File "github_upload.ps1" -RepoUrl "%repo_url%"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ============================================
    echo           上传成功！🎉
    echo ============================================
    echo.
    echo 项目已上传到: https://github.com/%github_username%/%repo_name%
    echo.
    echo 在浏览器中查看项目...
    start https://github.com/%github_username%/%repo_name%
    echo.
) else (
    echo.
    echo [✗] 上传失败！
    echo 可能的解决方案：
    echo 1. 检查仓库URL是否正确
    echo 2. 确认你在GitHub上创建了仓库
    echo 3. 检查网络连接
    echo 4. 查看详细错误信息
    echo.
    echo 或者查看 GITHUB_UPLOAD_GUIDE.md 获取更多帮助
)

echo.
echo 按任意键退出...
pause >nul