#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Configuration Constants for sub.manager

This module contains all hard-coded constants used throughout the project.
Only define variables that are actually used in the code.
"""

# ======================================
# Self-hosted Nodes Configuration
# ======================================

# 自建节点配置 - 需要通过参数启用
# tags可以包含多种类型：地点、功能、性能等，但排除逻辑只使用地点tags
SELF_HOSTED_NODES = {
    "AAP1_scivmnode": {"server": "10.9.9.150", "port": 7890, "type": "socks5", "tags": ["office", "sci"]},  # sci直连（最高优先级）
    "ABP1_sciGPUzero": {"server": "192.168.192.10", "port": 7891, "type": "socks5", "tags": ["office", "sci"]},  # sci穿透
    "ABP2_scivmnodezero": {"server": "192.168.192.150", "port": 7890, "type": "socks5", "tags": ["office", "sci"]},  # sci穿透
    "ACP1_NAS": {"server": "10.8.8.120", "port": 7890, "type": "socks5", "tags": ["nas"]},  # NAS直连
    "ACP2_NASzero": {"server": "192.168.192.120", "port": 7890, "type": "socks5", "tags": ["nas"]},  # NAS穿透
    "ADP1_HPzero": {"server": "192.168.192.31", "port": 7890, "type": "socks5", "tags": ["office"]},  # 办公室其他节点
    "AFP1_oracle": {"server": "192.168.192.10", "port": 7890, "type": "socks5", "tags": ["oracle"]},  # 特殊节点
    "AFP2_local": {"server": "localhost", "port": 7890, "type": "socks5", "tags": ["local"]},  # 调试节点
}

# ======================================
# Proxy Group Configuration
# ======================================

# 分组配置字典 - 所有分组信息集中管理，一目了然
# 使用中文命名，直接可读，无需跳转多处文件
# 按照优先级排序：高优先级（具体）→ 低优先级（通用）
#
# 配置说明：
# - add_proxies: 添加节点或分组引用（如 "DIRECT", "ACP1_NAS", "QG_自动选择"）
#   Clash不区分节点和分组，统一在proxies字段中引用
# - 构建过程分两阶段：先创建所有分组，再添加引用
GROUPS = {
    # 谷歌服务：专门用于谷歌服务（最高优先级）使用fallback避免频繁切换IP导致安全验证
    "🧰QG_谷歌不好用.展开这个.测速.选择数字最小的": {
        "type": "fallback",
        "filter": "(?i)美|us|US|unitedstates|united states|美国|🇺🇸",
    },

    # 学术网站：优先使用内网学术节点，失败时自动切换到备用节点或直连
    "🎓QG_学术网站": {
        "type": "fallback",
        # 不使用filter，通过add_proxies手动指定节点顺序
        # sci节点是办公室内网电脑，不能翻墙，需要用国内可访问的测速URL
        "url": "http://www.msftconnecttest.com/connecttest.txt",  # 微软连通性测试，国内可访问
        # fallback按优先级顺序：sci直连 > sci穿透 > NAS直连 > NAS穿透 > DIRECT
        # zero是内网穿透，优先级最低
        "add_proxies": [
            "AAP1_scivmnode",      # sci直连节点（最高优先级）
            "ABP1_sciGPUzero",     # sci穿透节点
            "ABP2_scivmnodezero",  # sci穿透节点
            "ACP1_NAS",            # NAS直连节点
            "ACP2_NASzero",        # NAS穿透节点
            "DIRECT"               # 直连兜底（最低优先级）
        ],
    },

    # ChatGPT：使用fallback避免频繁切换IP导致安全验证
    "🤖QG_AI对话站": {
        "type": "fallback",
        "filter": "(?i)chat|gpt|美|us|US|unitedstates|united states|美国|🇺🇸",
        "url": "https://www.cloudflare.com/cdn-cgi/trace",  # AI站都套CF，测CF更准确；返回轻量trace信息
    },

    # 固定线路：使用fallback保持固定IP，避免频繁切换（当前筛选美国节点）
    "QG_固定线路": {
        "type": "fallback",
        "filter": "(?i)美|us|US|unitedstates|united states|美国|🇺🇸",
    },

    # 最快线路：自动测速选择最快节点
    "QG_最快线路": {
        "type": "url-test",
        "filter": "(?i)^(?!.*(?:A\w+P|重置|官网|到期|流量|剩余|QG|GPT|gpt)).*",
    },

    # 节点信息：显示节点信息，不参与代理
    "QG_节点信息": {
        "type": "select",
        "filter": "(?i)重置|官网|到期|流量|剩余|A\w+P|QG",
    },

    # 带宽测速：测试所有节点真实带宽，interval设置很长避免自动测速，主要用于手动参考
    "📊QG_带宽测速": {
        "type": "url-test",
        "filter": "(?i)^(?!.*(?:重置|官网|到期|流量|剩余|A\w+P|QG)).*",  # 排除信息节点
        "url": "https://speed.cloudflare.com/__down?bytes=500000",  # 下载500KB测试带宽
        "interval": 604800,  # 7天（604800秒），避免自动测速消耗流量，主要用于手动触发
    },

    # 欧美日韩：自动选择全球节点
    "QG_欧美日韩": {
        "type": "url-test",
        "filter": "(?i)美|us|US|unitedstates|united states|美国|🇺🇸|日本|韩国|加拿大",
    },

    # IPv6节点：专门用于IPv6流量
    "QG_IPV6": {
        "type": "url-test",
        "filter": "(?i)IPv6|ipv6",
        "add_proxies": ["DIRECT"],
    },

    # 微软服务：自动选择美国节点
    "QG_微软服务": {
        "type": "url-test",
        "filter": "(?i)美|us|US|unitedstates|united states|美国|🇺🇸",
        "add_proxies": ["DIRECT"],
    },

    # 全局代理：手动选择所有节点和分组
    "GLOBAL": {
        "type": "select",
        "filter": ".*",
        "add_proxies": ["DIRECT"],  # 可以添加节点和分组，如 ["DIRECT", "QG_自动选择", "🤖QG_AI对话站"]
    },

    # 漏网之鱼：手动选择，包含所有节点但排除纯信息节点（最低优先级）
    "QG_漏网之鱼": {
        "type": "select",
        "filter": "(?i)^(?!.*(?:重置|官网|到期|流量|剩余)).*",
        "add_proxies": ["DIRECT"],  # 可以添加节点和分组引用
    },
}

# ======================================
# Rule Configuration
# ======================================

# 规则配置列表 - 所有规则集中管理
# 按照优先级排序：高优先级（具体）→ 低优先级（通用）
# QR_开头的规则是本项目创建的高优先级规则（Rule）
# tag: Clash原生字段（如IP-CIDR）
# qtags: 自定义条件标签（如sci），用于条件控制
RULES = [
    # QR_专用规则 - 最高优先级（本项目创建的核心规则）
    {"file": "QR_谷歌服务.list", "route": "🧰QG_谷歌不好用.展开这个.测速.选择数字最小的"},  # 谷歌服务（Gemini等需要美国IP）
    {"file": "QR_学术网站.list", "route": "🎓QG_学术网站", "qtags": ["sci"]},  # 学术网站（Nature/PubMed等，需学校IP或代理）
    {"file": "QR_AI官方站.list", "route": "🤖QG_AI对话站"},  # AI官方站（ChatGPT/Grok/Claude等AI Agent网站）
    {"file": "QR_地域限制.list", "route": "QG_固定线路"},  # 地域限制（Docker等要求非中国区/非亚洲区的服务）
    {"file": "QR_微软服务.list", "route": "QG_微软服务"},  # 微软服务（有时需国内，有时需国外，单独处理）
    {"file": "QR_通用代理.list", "route": "QG_最快线路"},  # 通用代理（任意非大陆IP可访问：Telegram/Discord/GitHub等）
    {"file": "QR_ipv6.list", "route": "QG_IPV6"},  # IPv6专用（只能通过IPv6节点访问的网站）
    {"file": "QR_DIRECT.list", "route": "DIRECT"},  # 强制直连（禁止代理或检测代理的网站）

    # 第三方规则 - 中等优先级（从其他配置复制的通用规则）
    {"file": "sanmao.gfw.list", "route": "QG_最快线路"},
    {"file": "sanmao.ip.list", "route": "QG_最快线路"},
    {"file": "gfwlist_proxy.list", "route": "QG_最快线路"},

    # IP和直连规则 - 最低优先级（兜底规则）
    {"file": "direct.ip.list", "route": "DIRECT"},
    {"file": "LidaoNote_OpenCode_china_ip.txt", "route": "DIRECT", "tag": "IP-CIDR"},
    {"file": "sanmao.direct.list", "route": "DIRECT"},
]

# ======================================
# Health Check Configuration
# ======================================

# 可选测试URL：
# - https://www.gstatic.com/generate_204  (Google CDN，Android默认，推荐)
# - http://cp.cloudflare.com/generate_204 (Cloudflare，轻量但可能不稳定)
# - https://www.google.com/generate_204   (Google主站，稳定)
# - http://www.msftconnecttest.com/connecttest.txt (微软，国内可访问)

# proxy-providers 健康检查 - 检测订阅源节点可用性（统一配置）
PROVIDER_HEALTH_CHECK_URL = "https://www.gstatic.com/generate_204"
PROVIDER_HEALTH_CHECK_INTERVAL = 300  # seconds (5分钟)

# proxy-groups 默认测速配置 - 大部分 group 使用此配置
# 特殊 group 可在 GROUPS 中通过 url/interval 字段覆盖
DEFAULT_GROUP_TEST_URL = "https://www.gstatic.com/generate_204"
DEFAULT_GROUP_TEST_INTERVAL = 300  # seconds (5分钟)

# ======================================
# Path Configuration
# ======================================

# Rule files directory - 规则文件目录
RULE_DIR = "rule/clash"
