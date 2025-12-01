#!/bin/bash

# 清理输出目录，确保干净的环境
rm -rf output/*
mkdir -p output/files

# 加载远程下载配置
if [ -f "config/user/config.sh" ]; then
    source config/user/config.sh
else
    echo "警告：未找到 config/user/config.sh，跳过远程上传"
    SKIP_UPLOAD=1
fi

# Update GFW rules
(cd rule/clash/ && python3 gfwlist.py)

# Generate autoproxy format
(cd rule/clash/ && python3 clash2autoproxy.py *.list -o ../../output/files/autoproxy.txt)

# Generate configuration files for different scenarios
python3 core/clash_rule_builder.py -my -o output/files/office.yaml -ep config/user/extraprovider.yaml
python3 core/clash_rule_builder.py -my -sci -o output/files/home.yaml
python3 core/clash_rule_builder.py -my -sci -nas -o output/files/nas.yaml
python3 core/clash_rule_builder.py -my -node -o output/files/node.yaml
python3 core/clash_rule_builder.py -o output/files/config.yaml

# Prepare download.php from template with user's token and upload
if [ "$SKIP_UPLOAD" != "1" ]; then
    # Prepare download.php from template with user's token
    sed "s/YOUR_DOWNLOAD_TOKEN_HERE/$DOWNLOAD_TOKEN/g" core/download.php > output/download.php

    # Upload entire output directory (which now contains download.php and files/ subdirectory)
    scp -r output/* "$SCP_HOST/"

    wait

    echo "${SERVER_BASE_URL}/download.php?token=${DOWNLOAD_TOKEN}&filename=home.yaml"
else
    echo "已生成配置文件在 output/files/ 目录"
fi

# Copy to local mihomo directory (use the file from output/files/)
cp output/files/config.yaml ~/builddocker/mihomo/config.yaml
