#!/bin/bash

# AI Computer Brain - 部署脚本
# 用于生产环境自动化部署

set -e  # 遇到错误立即退出

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检查命令是否存在
check_command() {
    if ! command -v $1 &> /dev/null; then
        log_error "$1 命令未找到，请先安装"
        exit 1
    fi
}

# 主部署函数
deploy() {
    log_info "开始部署 AI Computer Brain..."

    # 检查必要命令
    check_command "docker"
    check_command "docker-compose"

    # 创建必要的目录
    log_info "创建必要的目录..."
    mkdir -p logs projects temp backup

    # 检查环境变量
    check_environment

    # 备份现有部署
    backup_existing_deployment

    # 构建和启动服务
    log_info "构建和启动服务..."
    docker-compose down 2>/dev/null || true
    docker-compose build --no-cache
    docker-compose up -d

    # 等待服务启动
    log_info "等待服务启动..."
    sleep 30

    # 检查服务健康状态
    check_service_health

    # 显示部署信息
    show_deployment_info

    log_success "部署完成！"
}

# 检查环境变量
check_environment() {
    log_info "检查环境变量..."

    if [ -z "$DOUBAO_API_KEY" ]; then
        log_error "DOUBAO_API_KEY 环境变量未设置"
        log_info "请设置环境变量: export DOUBAO_API_KEY=your_api_key"
        exit 1
    fi

    if [ -z "$DOUBAO_SECRET_KEY" ]; then
        log_error "DOUBAO_SECRET_KEY 环境变量未设置"
        log_info "请设置环境变量: export DOUBAO_SECRET_KEY=your_secret_key"
        exit 1
    fi

    log_success "环境变量检查通过"
}

# 备份现有部署
backup_existing_deployment() {
    if [ -d "logs" ] && [ "$(ls -A logs)" ]; then
        log_info "备份现有日志..."
        timestamp=$(date +%Y%m%d_%H%M%S)
        tar -czf "backup/logs_${timestamp}.tar.gz" logs/
        log_success "日志已备份到 backup/logs_${timestamp}.tar.gz"
    fi
}

# 检查服务健康状态
check_service_health() {
    log_info "检查服务健康状态..."

    max_attempts=10
    attempt=1

    while [ $attempt -le $max_attempts ]; do
        if curl -f http://localhost:5000/system_status &>/dev/null; then
            log_success "服务健康检查通过"
            return 0
        fi

        log_warn "等待服务启动 (尝试 $attempt/$max_attempts)..."
        sleep 10
        ((attempt++))
    done

    log_error "服务健康检查失败"
    show_service_logs
    exit 1
}

# 显示服务日志
show_service_logs() {
    log_info "显示最近的容器日志："
    docker-compose logs --tail=50 ai-computer-brain
}

# 显示部署信息
show_deployment_info() {
    log_info "部署信息："
    echo "=========================================="
    echo "服务状态:"
    docker-compose ps

    echo ""
    echo "API端点:"
    echo "  系统状态: http://localhost:5000/system_status"
    echo "  发送指令: http://localhost:5000/send_command?prompt=你的指令"
    echo "  获取指令: http://localhost:5000/get_command"
    echo "  支持的指令: http://localhost:5000/supported_commands"

    echo ""
    echo "日志文件位置: ./logs/"
    echo "项目文件位置: ./projects/"
    echo "=========================================="
}

# 停止服务
stop() {
    log_info "停止 AI Computer Brain 服务..."
    docker-compose down
    log_success "服务已停止"
}

# 重启服务
restart() {
    log_info "重启 AI Computer Brain 服务..."
    docker-compose restart
    check_service_health
    log_success "服务已重启"
}

# 查看日志
logs() {
    log_info "显示服务日志..."
    docker-compose logs -f ai-computer-brain
}

# 更新服务
update() {
    log_info "更新 AI Computer Brain 服务..."

    # 备份当前版本
    backup_existing_deployment

    # 停止服务
    docker-compose down

    # 重新构建
    docker-compose build --no-cache

    # 启动服务
    docker-compose up -d

    # 检查健康状态
    check_service_health

    log_success "服务更新完成"
}

# 清理资源
cleanup() {
    log_info "清理 Docker 资源..."
    docker-compose down -v 2>/dev/null || true
    docker system prune -f
    log_success "清理完成"
}

# 显示帮助信息
show_help() {
    echo "AI Computer Brain 部署工具"
    echo ""
    echo "用法: $0 [命令]"
    echo ""
    echo "命令:"
    echo "  deploy    部署服务 (默认)"
    echo "  stop      停止服务"
    echo "  restart   重启服务"
    echo "  logs      查看日志"
    echo "  update    更新服务"
    echo "  cleanup   清理资源"
    echo "  help      显示此帮助信息"
    echo ""
    echo "环境变量:"
    echo "  DOUBAO_API_KEY     豆包API密钥 (必需)"
    echo "  DOUBAO_SECRET_KEY  豆包API密钥 (必需)"
    echo "  MOBILE_API_PORT    API端口 (默认: 5000)"
    echo ""
    echo "示例:"
    echo "  export DOUBAO_API_KEY=your_key"
    echo "  export DOUBAO_SECRET_KEY=your_secret"
    echo "  ./deploy.sh deploy"
}

# 主函数
main() {
    case "${1:-deploy}" in
        "deploy")
            deploy
            ;;
        "stop")
            stop
            ;;
        "restart")
            restart
            ;;
        "logs")
            logs
            ;;
        "update")
            update
            ;;
        "cleanup")
            cleanup
            ;;
        "help"|"-h"|"--help")
            show_help
            ;;
        *)
            log_error "未知命令: $1"
            echo ""
            show_help
            exit 1
            ;;
    esac
}

# 检查是否以root权限运行
if [ "$EUID" -eq 0 ]; then
    log_warn "不建议以root权限运行，如需使用端口80/443请配置适当权限"
fi

# 运行主函数
main "$@"