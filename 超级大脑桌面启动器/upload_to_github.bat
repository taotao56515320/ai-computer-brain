@echo off
chcp 65001 >nul
title 上传项目到GitHub

echo.
echo ============================================
echo      上传AI Computer Brain到GitHub
echo ============================================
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

REM 获取GitHub仓库URL
set /p repo_url="请输入你的GitHub仓库URL: "
if "%repo_url%"=="" (
    echo [✗] 仓库URL不能为空！
    pause
    exit /b 1
)

echo.
echo 仓库URL: %repo_url%
echo.

REM 检查是否需要自定义提交信息
set /p custom_commit="是否自定义提交信息? (y/n, 默认: n): "
if /i "%custom_commit%"=="y" (
    set /p commit_msg="请输入提交信息: "
) else (
    set commit_msg=Initial commit: AI Computer Brain desktop automation system
)

echo.
echo 提交信息: %commit_msg%
echo.

REM 确认操作
set /p confirm="开始上传项目到GitHub? (y/n): "
if /i not "%confirm%"=="y" (
    echo 操作已取消。
    pause
    exit /b 0
)

echo.
echo ============================================
echo           开始上传...
echo ============================================
echo.

REM 执行PowerShell脚本
powershell -ExecutionPolicy Bypass -File "github_upload.ps1" -RepoUrl "%repo_url%" -CommitMessage "%commit_msg%"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ============================================
    echo           上传完成！🎉
    echo ============================================
    echo.
    echo 你的项目已成功上传到GitHub！
    echo 访问: %repo_url%
    echo.
    echo 接下来你可以：
    echo - 在GitHub上查看项目
    echo - 添加项目描述和话题标签
    echo - 邀请协作者
    echo - 设置GitHub Actions
    echo.
) else (
    echo.
    echo [✗] 上传失败！
    echo 请查看上面的错误信息，或查看 GITHUB_UPLOAD_GUIDE.md 获取详细帮助
    echo.
)

echo 按任意键退出...
pause >nul