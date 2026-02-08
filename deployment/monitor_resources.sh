#!/bin/bash
# 监控Docker容器资源使用
# 适用于2核8GB CPU服务器

echo "=== 资源监控脚本启动 $(date) ==="
echo "监控目标：2核8GB CPU服务器"
echo "建议阈值：CPU < 80%, 内存 < 85%"
echo "----------------------------------------"

while true; do
    clear
    echo "=== 资源监控 $(date) ==="
    
    # 显示系统整体资源
    echo "🖥️  系统资源:"
    echo "CPU使用率: $(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | awk -F'%' '{print $1}')"
    echo "内存使用: $(free -h | awk '/^Mem:/ {printf "%.0f%%", $3/$2 * 100.0}' | sed 's/i//g')"
    
    echo ""
    echo "🐳 Docker容器状态:"
    # 显示运行中的容器资源使用
    docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}" 2>/dev/null | head -10
    
    echo ""
    echo "⚠️  内存警告阈值:"
    echo "   正常: < 80% (< 6.4GB)"
    echo "   警告: 80-90% (6.4-7.2GB)"
    echo "   危险: > 90% (> 7.2GB)"
    
    echo ""
    echo "按 Ctrl+C 退出监控"
    sleep 5
done