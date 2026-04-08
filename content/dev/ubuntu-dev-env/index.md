---
title: Ubuntu+linuxbrew+zsh+oh-my-zsh
date: '2020-01-11'
categories:
- Tips
draft: false
tags:
- Ubuntu
- 工具
- 教程
- 源码分析
- 环境配置
description: '> > > 租一个服务器能干什么，我想大致分为两个方面：使用和学习。可以将云盘部署到服务器上，那么你就拥有了一个私有云盘，也可以将WordPress部署到服务器上，那么你就拥有了一个可以写博客的个人网站；学习JavaWeb，需要了解Tomcat、MySQL、Nginx、Redis等等，你可以在服务器上运行这些程序而不必使用宝贵的本地资源。为了后续的使用以及学习，首先需要优化一下我们的服务器配置，因'
---

参考：

> [Homebrew Documentation](https://docs.brew.sh/Homebrew-on-Linux)
> [Oh My ZSH!](https://ohmyz.sh/)
> [Installing ZSH](https://github.com/ohmyzsh/ohmyzsh/wiki/Installing-ZSH)

租一个服务器能干什么，我想大致分为两个方面：使用和学习。可以将云盘部署到服务器上，那么你就拥有了一个私有云盘，也可以将WordPress部署到服务器上，那么你就拥有了一个可以写博客的个人网站；学习JavaWeb，需要了解Tomcat、MySQL、Nginx、Redis等等，你可以在服务器上运行这些程序而不必使用宝贵的本地资源。为了后续的使用以及学习，首先需要优化一下我们的服务器配置，因为控制服务器一般都是通过命令行，所以前期优化一下，后续会更好操作。

## 1. 为什么需要标题中的工具

首先你需要一个云服务器，可以是华为云、腾讯云、阿里云等等，注册购买即可，最便宜的1核心CPU加2GB内存加40GB/50GB的硬盘存储基本足够前期的学习使用，你可以先租1个月玩玩，如果有学生优惠基本上一个月只要10元。云服务器的操作系统一般有Windows Server、CentOS以及Ubuntu等等，我最常用的是Ubuntu而且出了问题能够最容易找到解决方法，稳定性什么的以后再说。Ubuntu版本可以直接上18.04，不用考虑旧版本16.04。

得到服务器后我会先安装zsh，zsh就是命令行工具，我们在服务器上输入的指令都通过zsh执行，zsh搭配oh-my-zsh可以实现非常舒适的UI效果并且提供一些很有用的插件，比如自动提示命令等等。

然后安装Linuxbrew，这是一个包管理工具，是从Homebrew迁移而来（Homebrew只能在macOS上使用），在服务器上安装了brew之后，后续需要安装的软件就都可以通过brew安装，如果brew仓库没有再考虑自行安装。使用brew最明显的好处是你可以直接通过brew更新、删除、查看所安装的软件，而且brew可以提供快速开启某些服务的命令，比如MySQL、Redis、Tomcat等等。

## 2. Ubuntu服务器配置

我的服务器是Ubuntu18.04，拿到服务器后首先可以ssh登录上服务器，购买之后会给你用户名和首次登录密码，有些厂商给的是root用户有些是其他用户例如ubuntu

```shell
ssh ubuntu@175.24.47.141
```
第一次登录需要输入密码

![ssh.png](ssh.png)

登录成功结果

![login.png](login.png)

一般来说初始的服务器是不支持中文的，此时你将输入法调为中文也是无法打字的，而且某些文件如果里面包含中文，则会显示为乱码或者问号，所以第一步我会先配置中文支持。

### 2.1 中文支持

先给出我写好的脚本，在服务器任意目录保存为`ch.sh`，然后执行`chmod 777 ch.sh`，最后执行`sh ch.sh`，服务器会重启，之后再登录就可以用中文打字了，而且中文不会乱码。

```sh
echo "------Start to support Chinese------"
echo "------Install Chinese language pack------"
sudo apt-get install language-pack-zh-hans -y

echo "------Set environment------"
sudo sed -i '$aLANG=zh_CN.UTF-8\nLANGUAGE=zh_CN:zh:en_US:en\nLC_CTYPE="en_US.UTF-8"\nLC_ALL=en_US.UTF-8' /etc/environment

sudo locale-gen

echo "------Reboot------"
sudo reboot
```

然后再说明一下脚本里都干了些什么，首先`sudo apt-get install language-pack-zh-hans -y`安装中文支持包，然后执行

```shell
sudo sed -i '$aLANG=zh_CN.UTF-8\nLANGUAGE=zh_CN:zh:en_US:en\nLC_CTYPE="en_US.UTF-8"\nLC_ALL=en_US.UTF-8 /etc/environment
```

在`/etc/environment`末尾添加以下几行配置，这个是永久设置环境变量

```sh
LANG=zh_CN.UTF-8
LANGUAGE=zh_CN:zh:en_US:en
LC_CTYPE="en_US.UTF-8"
LC_ALL=en_US.UTF-8
```

最后是`sudo locale-gen`编译生成编码相关文件，然后`sudo reboot`重启。

### 2.2 ssh免密登录

每次ssh登录都需要输入密码，这是非常烦人的事情，可以配置ssh免密登录，需要本机和服务器做一个联动，你在本机生成一个key，然后将key保存到服务器上的某个位置，之后再从本机ssh服务器时，服务器就知道了是从哪个机器访问的服务器，如果有对应的key就直接让你连接，否则需要密码。

本机输入指令`ssh-keygen -t rsa`，然后你就可以在`/home/usera/.ssh/id_rsa.pub`中查看生成的密钥，注意这个目录是在指令执行了输出结果里出现的，不是所有人都一样

```shell
[usera@local ~]$ ssh-keygen -t rsa)
Generating public/private rsa key pair.)
Enter file in which to save the key (/home/usera/.ssh/id_rsa):
Created directory '/home/usera/.ssh'.
Enter passphrase (empty for no passphrase):
Enter same passphrase again:
Your identification has been saved in /home/usera/.ssh/id_rsa.
Your public key has been saved in /home/usera/.ssh/id_rsa.pub.
The key fingerprint is:
39:f2:fc:70:ef:e9:bd:05:40:6e:64:b0:99:56:6e:01 usera@local
The key's randomart image is:
+--[ RSA 2048]----+
|          Eo*    |
|           @ .   |
|          = *    |
|         o o .   |
|      . S     .  |
|       + .     . |
|        + .     .|
|         + . o . |
|          .o= o. |
+-----------------+
```

我们需要的是`id_rsa.pub`的内容，以`ssh-rsa`开头的文本，将`id_rsa.pub`的内容复制一份放到服务器的根目录的`.ssh/authorized_keys`文件中，如果没有`.ssh`目录及`authorized_keys`文件，那就创建一份，之后ssh就不需要密码了。

```pub
ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQDG79mJLYz80Q+kh7MNUH4uLc/sBRyJPQqjOoSEA/co2XXXXXXXXjrxcLoKySsGchi/zALeo9aTaNZSn8nNwaIcg/S+yxZeB6XuqJhjWxQGOonRbAPPcnOldxk/S0J4WS+cFbp0gCmBuu17fjaQXXXXXXXXXXXXXXXXXXXXXXXXXX+N9YXXXXXXXXXXXXXXXXm37ArgxfKoh5U0W2pZhDDdeHeriK5oPu/D8ZN36RVMQ/kxUnuA+Kpv35MjboAjPsT6sa+RnsT/Ftg/ZQXOMV/Tz7UQa7vOERjFoTzMidHhwztZuOw/cTNpDozextbPGBxoWb7rpA0sMNLNoPAX XXXXXXXXXXX
```

## 3. zsh&oh-my-zsh安装

### 3.1 zsh

接下来安装zsh和oh-my-zsh

```shell
sudo apt-get install zsh
```

然后设置默认为zsh

```shell
chsh -s /bin/zsh
```

重新ssh登录，会提示需要完成zsh配置，这里选`1`即可

```shell
This is the Z Shell configuration function for new users,
zsh-newuser-install.
You are seeing this message because you have no zsh startup files
(the files .zshenv, .zprofile, .zshrc, .zlogin in the directory
~).  This function can help you with a few settings that should
make your use of the shell easier.

You can:

(q)  Quit and do nothing.  The function will be run again next time.

(0)  Exit, creating a file ~/.zshrc containing just a comment.
     That will prevent this function being run again.

(1)  Continue to the main menu.

(2)  Populate your ~/.zshrc with the configuration recommended
     for new users of Zsh, then exit.

--- Type one of the keys in parentheses ---
```

然后会出现一些初始配置，这里直接选`0`即可

```shell
Please pick one of the following options:

(1)  Configure settings for history, i.e. command lines remembered
     and saved by the shell.  (Recommended.)

(2)  Configure the new completion system.  (Recommended.)

(3)  Configure how keys behave when editing command lines.  (Recommended.)

(4)  Pick some of the more common shell options.  These are simple "on"
     or "off" switches controlling the shell's features.

(0)  Exit, creating a blank ~/.zshrc file.

(a)  Abort all settings and start from scratch.  Note that this will overwrite
     any settings from zsh-newuser-install already in the startup file.
     It will not alter any of your other settings, however.

(q)  Quit and do nothing.  The function will be run again next time.
--- Type one of the keys in parentheses ---
```

最后安装完成的结果

```shell
The function will not be run in future, but you can run
it yourself as follows:
  autoload -Uz zsh-newuser-install
  zsh-newuser-install -f

The code added to ~/.zshrc is marked by the lines
# Lines configured by zsh-newuser-install
# End of lines configured by zsh-newuser-install
You should not edit anything between these lines if you intend to
run zsh-newuser-install again.  You may, however, edit any other part
of the file.
# 此时你的用户名会改变，且UI有变化
VM-0-9-ubuntu%
```

### 3.2 oh-my-zsh

然后安装oh-my-zsh，这里可能出现443问题`curl: (7) Failed to connect to raw.github.com port 443: Connection refused`

```shell
sh -c "$(curl -fsSL https://raw.github.com/ohmyzsh/ohmyzsh/master/tools/install.sh)"
```

翻墙查看`https://raw.github.com/ohmyzsh/ohmyzsh/master/tools/install.sh`的内容，并将内容保存为`install.sh`，然后执行`sh install.sh`即可完成安装。

安装完成结果如下：

![ohmyzsh.png](ohmyzsh.png)

oh-my-zsh安装成功会在根目录下重写`.zshrc`文件，这是zsh的配置文件，可以在其中修改主题以及增加插件等等

```shell
# 比如设置主题为agnoster
ZSH_THEME="agnoster"
```

以及安装命令提示插件`zsh-autosuggestions`，首先在终端里执行以下命令

```shell
git clone https://github.com/zsh-users/zsh-autosuggestions ${ZSH_CUSTOM:-~/.oh-my-zsh/custom}/plugins/zsh-autosuggestions
```

然后修改`.zshrc`文件，修改完记得`source .zshrc`，使配置生效

```shell
plugins=(
    git)
    zsh-autosuggestions)
```

最终效果如下，包括命令提示功能

![auto.png](auto.png)

## 4. Linuxbrew安装

**注意先安装zsh再安装linuxbrew，否则可能出现brew无法在zsh中使用**

### 4.1 创建非root用户（可选）

安装Linuxbrew参考官网不一定有效，因为Linuxbrew不能在root用户下安装，所以你如果之前登陆的是root用户需要创建一个新的非root用户，通过以下几个指令

```shell
# 创建your_user，需要设置密码
sudo adduser your_user

# 添加your_user到sudo组
sudo adduser your_user sudo
```

然后修改系统中/etc/sudoers文件的方法分配用户权限

```shell
sudo chmod +w /etc/sudoers
sudo vim /etc/sudoers
```

```shell)
# User privilege specification)
root　ALL=(ALL:ALL) ALL
# 新增your_user
your_user ALL=(ALL:ALL) ALL
```

将sudoers文件的操作权限还原只读模式

```shell
sudo chmod -w /etc/sudoers
```

最后再登录`your_user`

```shell
su - your_user
```

### 4.2 Linuxbrew

如果已经是非root用户则可以跳过以上创建新用户步骤。

按照Linuxbrew官网的指令安装brew，在这里可能会出现问题，我的华为云服务器这里会报443错误，无法访问`raw.githubusercontent.com`，而腾讯云没有问题，安装成功，需要几分钟。

```shell
sh -c "$(curl -fsSL https://raw.githubusercontent.com/Linuxbrew/install/master/install.sh)"
```

如果出现443错误`Failed to connect to raw.githubusercontent.com port 443: Operation timed out`，则直接将以下内容保存为`brew_install.rb`，然后执行`ruby brew_install.rb`即可，如果系统没有ruby，则执行

```shell
sudo apt install ruby
```

安装成功结果如下，这里需要按照提示依次执行

```shell
sudo apt-get install build-essential

echo 'eval $(/home/linuxbrew/.linuxbrew/bin/brew shellenv)' >>~/.zprofile

eval $(/home/linuxbrew/.linuxbrew/bin/brew shellenv)

brew install gcc
```

就可以正常使用brew了，最后一步安装gcc可能会非常耗时（腾讯云网络速度非常奇葩，有时快有时慢，最后从源码编译gcc花了两个小时）。

```shell
==> Installation success!

==> Homebrew has enabled anonymous aggregate formulae and cask analytics.
Read the analytics documentation (and how to opt-out) here:
  https://docs.brew.sh/Analytics

==> Homebrew is run entirely by unpaid volunteers and donations.
  https://github.com/Homebrew/brew#donations
==> Next steps:
- Install the Homebrew dependencies if you have sudo access:
  Debian, Ubuntu, etc.
    sudo apt-get install build-essential
  Fedora, Red Hat, CentOS, etc.
    sudo yum groupinstall 'Development Tools'
  See https://docs.brew.sh/linux for more information.
- Configure Homebrew in your ~/.zprofile by running
    echo 'eval $(/home/linuxbrew/.linuxbrew/bin/brew shellenv)' >>~/.zprofile
- Add Homebrew to your PATH
    eval $(/home/linuxbrew/.linuxbrew/bin/brew shellenv)
- We recommend that you install GCC by running:
  brew install gcc
- Run `brew help` to get started
- Further documentation:
    https://docs.brew.sh
Warning: /home/linuxbrew/.linuxbrew/bin is not in your PATH.
```

若brew正确安装，则可以通过`brew -v`查看brew版本信息

```shell
Homebrew 2.2.2
Homebrew/linuxbrew-core (git revision 906b; last commit 2020-01-11)
```

### 4.3 腾讯云下载问题

在安装linuxbrew时，我发现腾讯云服务器在下载[`portable-ruby-2.6.3.x86_64_linux.bottle.tar.gz`](https://linuxbrew.bintray.com/bottles-portable-ruby/portable-ruby-2.6.3.x86_64_linux.bottle.tar.gz)这个包的时候速度非常慢并且导致超时（华为云没有问题），结果brew安装失败，如果失败了可以先将linuxbrew删除（执行`sudo rm -rf /home/linuxbrew`，具体看你的linuxbrew安装目录），再通过其他方式预先把`portable-ruby-2.6.3.x86_64_linux.bottle.tar.gz`下载下来并且放到`~/.cache/Homebrew/`目录下，这样重新安装linuxbrew时就会直接从`.cache`中解压安装了。

### 4.4 brew更换源（**Ubuntu不要使用，macOS可以使用**）

brew下载某些软件时会因为网络原因非常慢，甚至导致安装失败的问题，所以可以使用国内源，比如[清华大学开源软件镜像站](https://mirror.tuna.tsinghua.edu.cn/help/homebrew/)以及[中科大镜像源](https://lug.ustc.edu.cn/wiki/mirrors/help/brew.git)，可以更换4个位置的源，分别是`brew/homebrew-core/homebrew-cask/homebrew-bottles`，前三个可以修改本地仓库的信息，最后一个需要修改`.zshrc`。

```shell
# brew自己的仓库
git -C "$(brew --repo)" remote set-url origin https://mirrors.ustc.edu.cn/brew.git
# brew可以安装的软件名称的仓库
git -C "$(brew --repo homebrew/core)" remote set-url origin https://mirrors.ustc.edu.cn/homebrew-core.git
# brew可以安装的GUI软件的仓库，如果提示没有cask，可以先执行brew cask
git -C "$(brew --repo homebrew/cask)" remote set-url origin https://mirrors.ustc.edu.cn/homebrew-cask.git

# 更新brew自己
brew update

# 更新brew安装的软件
brew upgrade

# 清楚无效连接以及本地下载的安装文件缓存
brew cleanup
```

```shell
# brew可以安装的软件的仓库
echo 'export HOMEBREW_BOTTLE_DOMAIN=https://mirrors.ustc.edu.cn/homebrew-bottles' >> ~/.zshrc
source ~/.zshrc
```

### 4.5 卸载linuxbrew

执行以下命令，同理如果出现443问题，翻墙查看并保存，然后直接运行

```shell
ruby -e "$(curl -fsSL https://raw.githubusercontent.com/Linuxbrew/install/master/uninstall)"
```
