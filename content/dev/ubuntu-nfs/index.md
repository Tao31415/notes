---
title: Ubuntu NFS 服务端与客户端配置
linkTitle: Ubuntu Nfs
date: '2022-01-18'
categories: [dev]
tags:
- NFS
- Ubuntu
- 工具
- 教程
description: 在 Ubuntu 上搭建 NFS 服务端与客户端，记录 /etc/exports 权限选项、fstab 自动挂载与常见排障命令。
---

本文记录在一台 Ubuntu 服务端上导出目录、在客户端挂载并开机自动挂载的完整步骤。文中的 `host_ip` 与示例 IP `114.116.9.65` 需替换成你自己的服务端地址。

## 安装 {#install}

服务端安装内核 NFS 服务：

```shell
sudo apt update
sudo apt install nfs-kernel-server
```

客户端只需要挂载工具：

```shell
sudo apt update
sudo apt install nfs-common
```

## 服务端配置 {#server}

### 准备共享目录 {#server-dir}

```shell
sudo mkdir -p /var/nfs/general
sudo chown nobody:nogroup /var/nfs/general
sudo mkdir -p /nfs/data
```

默认情况下，NFS 会把客户端的 `root` 映射成服务端的 `nobody:nogroup`（即 `root_squash`），所以给 `/var/nfs/general` 设置该属主，避免客户端 root 写入时被权限拒绝。

### 配置 /etc/exports {#exports}

```shell
sudo nano /etc/exports
```

每行格式为「共享目录 客户端(选项)」。把整个 `/nfs/data/` 开放给内网：

```shell
echo "/nfs/data/ *(insecure,rw,sync,no_root_squash)" | sudo tee /etc/exports
```

常用选项含义：

| 选项 | 作用 |
| --- | --- |
| `rw` / `ro` | 允许读写 / 只读 |
| `sync` / `async` | 写入落盘后再应答 / 先应答后落盘（前者更安全） |
| `no_root_squash` | 保留客户端 root 身份，方便管理但风险较高 |
| `insecure` | 允许客户端使用大于 1024 的源端口 |
| `no_subtree_check` | 不校验父目录权限，减少导出子目录时的问题 |

> [!WARNING]
> `*` 加 `no_root_squash` 只适合可信的隔离内网。生产环境建议把 `*` 换成具体网段或客户端 IP（如 `192.168.1.0/24(rw,sync,root_squash)`），并去掉 `no_root_squash`。

修改后让导出生效。可以重启服务，也可以只重新加载导出表：

```shell
sudo systemctl restart nfs-kernel-server
sudo exportfs -rv
sudo exportfs -v
```

## 客户端挂载 {#client}

先创建本地挂载点，再临时挂载服务端的两个目录：

```shell
sudo mkdir -p /nfs/general
sudo mkdir -p /nfs/home
```

```shell
sudo mount -t nfs host_ip:/var/nfs/general /nfs/general
sudo mount -t nfs host_ip:/home /nfs/home
```

挂载前可以用 `showmount -e host_ip` 查看服务端实际导出了哪些目录。

### 开机自动挂载 {#fstab}

把共享目录写进 `/etc/fstab`：

```shell
sudo apt update ; sudo apt install nfs-common -y ; sudo mkdir -p /nfs/data ; sudo mount 114.116.9.65:/nfs/data /nfs/data
```

```text
114.116.9.65:/nfs/data    /nfs/data   nfs auto,nofail,noatime,nolock,intr,tcp,actimeo=1800 0 0
```

选项说明：`nofail` 让服务端暂时不可达时系统仍能启动；`noatime` 减少元数据写入；`actimeo=1800` 把属性缓存时间设为 30 分钟；`intr` 允许中断卡住的 NFS 请求；`tcp` 强制使用 TCP。改完可用 `sudo mount -a` 先验证配置是否正确。

## 排障备忘 {#troubleshooting}

- 查看服务端导出与端口：`exportfs -v`、`rpcinfo -p`、`ss -tulnp | grep 2049`
- 客户端查看已挂载的 NFS：`nfsstat -m`、`mount | grep nfs`
- 防火墙放行（若服务端启用了 UFW）：`sudo ufw allow from <client_ip> to any port nfs`
- 写入报 `Permission denied`：核对服务端目录属主、`/etc/exports` 的 `root_squash` 设置，以及两端用户的 UID/GID 是否一致
- 挂载卡住：先尝试 `sudo umount -f /nfs/data`，必要时 `sudo umount -l /nfs/data` 强制懒卸载

## 参考 {#refs}

1. [How To Set Up an NFS Mount on Ubuntu 20.04](https://www.digitalocean.com/community/tutorials/how-to-set-up-an-nfs-mount-on-ubuntu-20-04)
