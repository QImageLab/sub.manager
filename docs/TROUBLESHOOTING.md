# 使用指南

## Linux 使用配置文件

### 方法1：直接下载配置文件

1. 安装 mihomo：

```bash
# 下载最新版本
wget https://github.com/MetaCubeX/mihomo/releases/download/v1.18.3/mihomo-linux-amd64-v1.18.3.gz

# 解压
gunzip mihomo-linux-amd64-v1.18.3.gz
chmod +x mihomo-linux-amd64-v1.18.3
sudo mv mihomo-linux-amd64-v1.18.3 /usr/local/bin/mihomo

# 验证
mihomo -v
```

2. 下载配置文件：

```bash
# 从远程服务器下载配置文件
wget -O config.yaml "https://your-domain.com/download.php?token=YOUR_TOKEN&filename=files/office.yaml"
```

3. 运行 mihomo：

```bash
mihomo -f config.yaml
```

### 方法2：使用 Docker 部署

1. 准备配置文件：

```bash
# 从远程服务器下载配置文件
wget -O config.yaml "https://your-domain.com/download.php?token=YOUR_TOKEN&filename=files/config.yaml"
```

2. 创建部署脚本：

```bash
#!/bin/bash
docker rm -f mihomo
docker run -d \
  --name mihomo \
  -p 7890:7890 \
  -p 7790:7790 \
  -v "$(pwd):/root/.config/mihomo" \
  --restart=always \
  metacubex/mihomo:latest
```

说明：
- `-p 7890:7890` - 代理端口
- `-p 7790:7790` - 控制面板端口
- `-v` - 挂载配置目录，将 config.yaml 放在当前目录
- `--restart=always` - 自动重启

## Docker 使用代理

### 配置 Docker 守护进程代理

让 `docker pull` 自动走代理：

1. 创建配置文件：

```bash
sudo mkdir -p /etc/systemd/system/docker.service.d
sudo vi /etc/systemd/system/docker.service.d/http-proxy.conf
```

2. 写入内容：

```ini
[Service]
Environment="HTTP_PROXY=http://127.0.0.1:7890"
Environment="HTTPS_PROXY=http://127.0.0.1:7890"
Environment="NO_PROXY=localhost,127.0.0.1"
```

3. 重新加载配置：

```bash
sudo systemctl daemon-reload
sudo systemctl restart docker
```

4. 验证配置：

```bash
sudo systemctl show --property=Environment docker
```

### Docker 拉取失败

**错误示例：**

```
Error response from daemon: Head "https://registry-1.docker.io/v2/...":
tls: failed to verify certificate: x509: certificate is valid for *.facebook.com,
not auth.docker.io
```

**原因：** mihomo 未运行或证书验证问题

**解决：**

```bash
# 1. 检查 mihomo 是否运行
docker ps | grep mihomo

# 2. 重启 mihomo
docker restart mihomo

# 3. 查看日志
docker logs mihomo
```
