#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Clash/Mihomo Configuration Generator

Author: cndaqiang
Update: 2025-11-26
Build: 2024-10-15
Description: Generate Clash/Mihomo configuration files for different scenarios
"""

import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.clash import clash_yaml
from core.config import (
    GROUPS, RULES, RULE_DIR, SELF_HOSTED_NODES,
    PROVIDER_HEALTH_CHECK_URL, PROVIDER_HEALTH_CHECK_INTERVAL,
    DEFAULT_GROUP_TEST_URL, DEFAULT_GROUP_TEST_INTERVAL
)

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Clash/Mihomo Configuration Generator")

    # File arguments
    parser.add_argument('-f', type=str, default="clash.yaml",
                        help='Input YAML template file (default: %(default)s)')
    parser.add_argument('-p', type=str, default="config/user/provider.yaml",
                        help='Provider URL file (default: %(default)s)')
    parser.add_argument('-ep', type=str, default="None",
                        help='Extra provider URL file (default: %(default)s)')
    parser.add_argument('-o', type=str, default="output/sub.manager.yaml",
                        help='Output YAML file (default: %(default)s)')

    # Feature flags
    parser.add_argument('-sci', action='store_true',
                        help='Enable proxy for academic websites')
    parser.add_argument('-nas', action='store_true',
                        help='Configure for LAN NAS usage')
    parser.add_argument('-my', action='store_true',
                        help='Add self-hosted nodes')
    parser.add_argument('-tun', action='store_true',
                        help='Enable TUN mode')
    parser.add_argument('-node', action='store_true',
                        help='Use as SOCKS node only (no routing rules)')

    args = parser.parse_args()

    # Initialize configuration
    sub = clash_yaml(yaml_file=args.f)
    sub.set_quick()

    if args.tun:
        sub.set_tun()

    # Node-only mode: simple SOCKS proxy without routing
    if args.node:
        sub.content["rules"] = []
        sub.matchrules("DIRECT")
        sub.write(args.o)
        exit()

    # Add subscription providers
    provider = clash_yaml(yaml_file=args.p).content
    for key in provider.keys():
        # 跳过非字典类型的值
        if not isinstance(provider[key], dict):
            continue
        if "url" not in provider[key].keys():
            continue
        # 构建 provider 配置，包含 health-check
        provider_config = {
            "health-check": {
                "enable": True,
                "url": PROVIDER_HEALTH_CHECK_URL,
                "interval": PROVIDER_HEALTH_CHECK_INTERVAL
            }
        }
        # 用 provider[key] 中的配置覆盖默认配置
        provider_config.update(provider[key])
        sub.addproxies_providers(url=provider[key]["url"], prefix=key, dict_in=provider_config)

    # 统一的节点池管理 - 根据参数添加自定义节点
    # 初始为空，支持多种节点来源和排除逻辑
    nodes_pool = {}
    if args.my:
        # 根据环境参数确定要排除的标签
        exclude_tags = []
        if args.nas:
            exclude_tags.append("nas")
        # 💡 后续可以添加其他环境参数：
        # if args.office:
        #     exclude_tags.append("office")
        # if args.home:
        #     exclude_tags.append("home")

        for node_name, node_config in SELF_HOSTED_NODES.items():
            # 检查节点是否需要被排除
            node_tags = node_config.get("tags", [])
            should_exclude = any(tag in exclude_tags for tag in node_tags)

            if should_exclude:
                matched_tags = [tag for tag in node_tags if tag in exclude_tags]
                print(f"⏭️  跳过{','.join(matched_tags)}标签节点: {node_name}")
                continue

            nodes_pool[node_name] = node_config
            print(f"✓ 添加节点: {node_name}")

    # 💡 后续可以添加其他节点来源，例如：
    # if args.custom:
    #     nodes_pool.update(custom_nodes_config)
    # if args.local:
    #     nodes_pool.update(local_nodes_config)

    # Add extra providers if specified
    if args.ep != "None":
        provider = clash_yaml(yaml_file=args.ep).content
        for key in provider.keys():
            # 跳过非字典类型的值
            if not isinstance(provider[key], dict):
                continue
            if "url" not in provider[key].keys():
                continue
            # 构建 provider 配置，包含 health-check
            provider_config = {
                "health-check": {
                    "enable": True,
                    "url": PROVIDER_HEALTH_CHECK_URL,
                    "interval": PROVIDER_HEALTH_CHECK_INTERVAL
                }
            }
            # 用 provider[key] 中的配置覆盖默认配置
            provider_config.update(provider[key])
            sub.addproxies_providers(url=provider[key]["url"], prefix=key, dict_in=provider_config)

    # 构建代理分组 - 从GROUPS字典自动构建分组
    # 详见 core/config.py 中的 GROUPS 配置
    #
    # 💡 临时修改示例（修改config.py中的配置，无需改代码）：
    #
    # 在config.py的GROUPS中创建测试分组：
    # GROUPS["QG_测试分组"] = {
    #     "type": "url-test",
    #     "filter": "测试节点",
    #     "add_nodes": ["DIRECT", "QP_NAS"]
    # }
    #
    # 注意：add_nodes中的节点会在nodes_pool中检查是否存在

    # 先添加所有自定义节点到全局proxies部分，确保buildgroups可以访问
    for node_name, node_config in nodes_pool.items():
        node_config["name"] = node_name
        sub.addproxies(node_config)

    # 第一阶段：构建所有代理分组（不添加节点和分组引用）
    for group_name, group_config in GROUPS.items():
        # 构建 group 配置，设置默认的 url 和 interval
        group_dict = {
            "url": DEFAULT_GROUP_TEST_URL,
            "interval": DEFAULT_GROUP_TEST_INTERVAL
        }
        # 用 group_config 中的配置覆盖默认配置
        group_dict.update(group_config)

        sub.buildgroups(
            name=group_name,
            type=group_config["type"],
            filter=group_config.get("filter", ""),
            dict_in=group_dict  # 传递包含默认值和自定义值的配置
        )

    # 第二阶段：添加节点和分组引用（此时所有group都已创建，可以检查引用是否存在）
    for group_name, group_config in GROUPS.items():
        # 添加proxies（可以是节点或分组，Clash不区分）
        for proxy_name in group_config.get("add_proxies", []):
            # 检查是否为DIRECT、节点池中的节点、或已存在的分组
            if proxy_name == "DIRECT" or proxy_name in nodes_pool or proxy_name in GROUPS:
                sub.addproxies2group(proxy_name, group_name)
            else:
                print(f"⚠️  警告: 分组 '{group_name}' 尝试引用不存在的proxy '{proxy_name}'")

    # 构建路由规则 - 从RULES自动构建
    # 详见 core/config.py 中的 RULES 配置
    #
    # 💡 临时修改示例（修改config.py中的配置，无需改代码）：
    #
    # 在config.py的RULES中添加新规则：
    # RULES.append({"file": "QR_测试规则.list", "route": "QG_测试分组"})

    sub.content["rules"] = []

    # 先从RULES中读取所有具体规则
    for rule_config in RULES:
        rule_file = f"{RULE_DIR}/{rule_config['file']}"
        route = rule_config['route']

        # 特殊处理：sci标签的规则在未启用sci参数时路由到DIRECT
        rule_qtags = rule_config.get("qtags", [])
        if "sci" in rule_qtags and not args.sci:
            route = "DIRECT"  # 路由到DIRECT，而不是跳过
            print(f"✓ sci标签规则路由到DIRECT: {rule_config['file']}")

        # 处理tag参数（addrules已正确处理tag字段）
        tag = rule_config.get('tag')
        sub.addrules(
            rulesfile=rule_file,
            route=route,
            **({"tag": tag} if tag else {})
        )

    # 最后添加MATCH规则（兜底规则必须在最后）
    sub.matchrules("QG_漏网之鱼")

    # Write output
    sub.write(args.o)
    exit()

def main():
    """主函数：配置生成器的入口点"""
    # 如果需要单独的main函数，可以在这里实现
    pass

if __name__ == "__main__":
    main()
