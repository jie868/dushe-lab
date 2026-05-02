#!/bin/bash
#===============================================================================
# 毒舌研究所 - 一键部署脚本
# 支持Ubuntu/CentOS/Debian
# 使用方法: bash deploy.sh
#===============================================================================

set -e  # 遇到错误立即退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志函数
log_info() { echo -e "${BLUE}[INFO]${NC} $1"; }
log_success() { echo -e "${GREEN}[SUCCESS]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# 脚本目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "=========================================="
echo "    毒舌研究所 - 一键部署脚本"
echo "=========================================="
echo ""

#-------------------------------------------------------------------------------
# 1. 检查系统环境
#-------------------------------------------------------------------------------
log_info "检查系统环境..."

# 检查是否为root用户
if [ "$EUID" -ne 0 ]; then
    log_warn "建议使用root用户运行，或使用sudo"
fi

# 检测操作系统
if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$ID
    OS_VERSION=$VERSION_ID
    log_success "检测到系统: $OS $OS_VERSION"
else
    log_error "无法识别操作系统"
    exit 1
fi

#-------------------------------------------------------------------------------
# 2. 安装Docker和Docker Compose
#-------------------------------------------------------------------------------
log_info "检查Docker安装状态..."

if command -v docker &> /dev/null; then
    DOCKER_VERSION=$(docker --version)
    log_success "Docker已安装: $DOCKER_VERSION"
else
    log_info "正在安装Docker..."
    
    if [ "$OS" == "ubuntu" ] || [ "$OS" == "debian" ]; then
        # Ubuntu/Debian
        apt-get update
        apt-get install -y ca-certificates curl gnupg lsb-release
        
        # 添加Docker GPG key
        mkdir -p /etc/apt/keyrings
        curl -fsSL https://download.docker.com/linux/$OS/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
        
        # 添加Docker仓库
        echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/$OS $(lsb_release -cs) stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null
        
        # 安装Docker
        apt-get update
        apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
        
    elif [ "$OS" == "centos" ] || [ "$OS" == "rocky" ] || [ "$OS" == "almalinux" ]; then
        # CentOS/Rocky/AlmaLinux
        yum install -y yum-utils
        yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo
        yum install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
        
    else
        log_error "不支持的操作系统: $OS"
        exit 1
    fi
    
    # 启动Docker
    systemctl start docker
    systemctl enable docker
    log_success "Docker安装完成"
fi

#-------------------------------------------------------------------------------
# 3. 配置环境变量
#-------------------------------------------------------------------------------
log_info "配置环境变量..."

# 创建.env文件
ENV_FILE="$SCRIPT_DIR/.env"
if [ ! -f "$ENV_FILE" ]; then
    cat > "$ENV_FILE" << 'EOF'
# 毒舌研究所环境配置
# 请填写您的API Key

# DeepSeek API配置（推荐）
DEEPSEEK_API_KEY=your_deepseek_api_key_here

# 可选：使用OpenAI备用
# OPENAI_API_KEY=your_openai_api_key_here

# 安全密钥（生产环境请修改）
SECRET_KEY=your-super-secret-key-change-this-in-production

# 域名配置（可选）
# DOMAIN=your-domain.com
EOF
    log_warn ".env文件已创建，请编辑填写API Key: $ENV_FILE"
else
    log_success "使用现有.env文件"
fi

#-------------------------------------------------------------------------------
# 4. 创建必要目录
#-------------------------------------------------------------------------------
log_info "创建必要目录..."
mkdir -p "$SCRIPT_DIR/data"
mkdir -p "$SCRIPT_DIR/ssl"
chmod 755 "$SCRIPT_DIR/data"
chmod 755 "$SCRIPT_DIR/ssl"
log_success "目录创建完成"

#-------------------------------------------------------------------------------
# 5. 构建Docker镜像
#-------------------------------------------------------------------------------
log_info "构建Docker镜像（首次部署需要几分钟）..."
docker-compose build --no-cache
log_success "镜像构建完成"

#-------------------------------------------------------------------------------
# 6. 启动服务
#-------------------------------------------------------------------------------
log_info "启动服务..."
docker-compose up -d
log_success "服务启动完成"

#-------------------------------------------------------------------------------
# 7. 配置防火墙
#-------------------------------------------------------------------------------
log_info "配置防火墙..."

if command -v ufw &> /dev/null; then
    # Ubuntu/Debian (UFW)
    ufw allow 22/tcp
    ufw allow 80/tcp
    ufw allow 443/tcp
    ufw reload
    log_success "UFW防火墙配置完成"
elif command -v firewall-cmd &> /dev/null; then
    # CentOS/Rocky (firewalld)
    firewall-cmd --permanent --add-port=80/tcp
    firewall-cmd --permanent --add-port=443/tcp
    firewall-cmd --reload
    log_success "firewalld防火墙配置完成"
elif command -v iptables &> /dev/null; then
    # 通用iptables
    iptables -I INPUT -p tcp --dport 80 -j ACCEPT
    iptables -I INPUT -p tcp --dport 443 -j ACCEPT
    log_success "iptables规则添加完成"
fi

#-------------------------------------------------------------------------------
# 8. 健康检查
#-------------------------------------------------------------------------------
log_info "等待服务启动..."
sleep 5

for i in {1..10}; do
    if curl -s http://localhost:5000/api/health > /dev/null 2>&1; then
        log_success "服务健康检查通过！"
        break
    fi
    if [ $i -eq 10 ]; then
        log_error "服务健康检查失败，请检查日志"
        docker-compose logs
        exit 1
    fi
    sleep 2
done

#-------------------------------------------------------------------------------
# 9. 显示部署结果
#-------------------------------------------------------------------------------
echo ""
echo "=========================================="
echo "    🎉 部署完成！"
echo "=========================================="
echo ""
echo "📱 访问地址:"
echo "   本地: http://localhost:5000"
if [ -f "$ENV_FILE" ]; then
    source "$ENV_FILE"
    if [ -n "$DOMAIN" ]; then
        echo "   域名: https://$DOMAIN"
    fi
fi
echo ""
echo "📊 管理命令:"
echo "   查看日志:   docker-compose logs -f"
echo "   重启服务:   docker-compose restart"
echo "   停止服务:   docker-compose stop"
echo "   更新部署:   docker-compose pull && docker-compose up -d"
echo ""
echo "📁 重要文件:"
echo "   配置文件:   $ENV_FILE"
echo "   数据库:     $SCRIPT_DIR/dushu.db"
echo ""
echo "⚠️  后续步骤:"
echo "   1. 编辑 $ENV_FILE 填写DeepSeek API Key"
echo "   2. 重启服务: docker-compose restart"
echo "   3. 绑定域名并配置SSL（可选）"
echo ""
