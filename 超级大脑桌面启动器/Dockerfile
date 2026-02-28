# AI Computer Brain - 生产环境Docker镜像
FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    # Windows GUI自动化相关（如果在容器中运行，需要X11转发）
    xvfb \
    # 图像处理相关
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    # 编译工具
    gcc \
    g++ \
    # 清理缓存
    && rm -rf /var/lib/apt/lists/*

# 复制项目文件
COPY requirements.txt .
COPY src/ ./src/
COPY tests/ ./tests/
COPY docs/ ./docs/
COPY README.md .
COPY pytest.ini .

# 创建非root用户
RUN useradd --create-home --shell /bin/bash app && chown -R app:app /app
USER app

# 创建必要的目录
RUN mkdir -p /app/logs /app/projects /app/temp

# 安装Python依赖
RUN pip install --no-cache-dir -r requirements.txt

# 设置环境变量
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1
ENV ENVIRONMENT=production

# 暴露端口（手机API端口）
EXPOSE 5000

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:5000/system_status', timeout=5)" || exit 1

# 启动命令
CMD ["python", "-m", "src.main"]