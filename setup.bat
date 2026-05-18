@echo off
chcp 65001 >nul
echo ========================================
echo   华阳 AI - 一键环境安装
echo ========================================
echo.

:: Check Python
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [错误] 未找到 Python，请先安装 Python 3.11+
    echo 下载: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo [✓] Python 已找到

:: Check Node.js
where node >nul 2>nul
if %errorlevel% neq 0 (
    echo [错误] 未找到 Node.js，请先安装 Node.js 20+
    echo 下载: https://nodejs.org/
    pause
    exit /b 1
)
echo [✓] Node.js 已找到

:: Check CUDA
where nvidia-smi >nul 2>nul
if %errorlevel% neq 0 (
    echo [!] 未检测到 NVIDIA GPU，生图/生视频功能将不可用
) else (
    echo [✓] NVIDIA GPU 已检测到
)

echo.
echo --- 安装主后端依赖 ---
cd /d "%~dp0main-backend"
if exist .venv\Scripts\activate.bat (
    echo [✓] Python 虚拟环境已存在
) else (
    python -m venv .venv
)
call .venv\Scripts\activate.bat
pip install -r requirements.txt -q
echo [✓] 主后端依赖安装完成

echo.
echo --- 安装 GPU 推理服务依赖 ---
cd /d "%~dp0gpu-inference-server"
if exist .venv\Scripts\activate.bat (
    echo [✓] Python 虚拟环境已存在
) else (
    python -m venv .venv
)
call .venv\Scripts\activate.bat
pip install -r requirements.txt -q
echo [✓] GPU 推理服务依赖安装完成

echo.
echo --- 安装前端依赖 ---
cd /d "%~dp0frontend"
call npm install --silent
echo [✓] 前端依赖安装完成

echo.
echo ========================================
echo   安装完成！启动方式：
echo.
echo   1. 启动 GPU 推理服务:
echo      cd gpu-inference-server
echo      .venv\Scripts\activate
echo      uvicorn server:app --port 5090
echo.
echo   2. 启动主后端:
echo      cd main-backend
echo      .venv\Scripts\activate
echo      uvicorn app.main:app --port 8001
echo.
echo   3. 启动前端:
echo      cd frontend
echo      npm run dev
echo.
echo   打开浏览器访问 http://localhost:3000
echo ========================================
pause
