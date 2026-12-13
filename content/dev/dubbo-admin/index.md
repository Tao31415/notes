---
title: SpringBoot-DubboAdmin2.7安装与配置
date: '2020-02-15'
categories:
- Tips
draft: false
tags:
- Android
- Dubbo
- 工具
- 教程
- 机器学习
- 源码分析
description: '> > Dubbo，阿里旗下非常优秀开源RPC框架，现由Apache接管，RPC框架由生产者提供服务，消费者使用服务，中间由服务注册中心管理，一般较为常见的开源服务注册中心为ZooKeeper，ZooKeeper中注册的服务没有可视化界面查看，需要通过命令行查看，而对于基于Dubbo的服务，可以使用dubbo-admin通过可视化界面进行控制'
---

参考：

> [Apache ZooKeeper](http://zookeeper.apache.org)
> [dubbo-admin](https://github.com/apache/dubbo-admin)

Dubbo，阿里旗下非常优秀开源RPC框架，现由Apache接管，RPC框架由生产者提供服务，消费者使用服务，中间由服务注册中心管理，一般较为常见的开源服务注册中心为ZooKeeper，ZooKeeper中注册的服务没有可视化界面查看，需要通过命令行查看，而对于基于Dubbo的服务，可以使用dubbo-admin通过可视化界面进行控制。

## 1. 安装ZooKeeper

```sh
brew install zookeeper
```

通过brew安装的ZooKeeper版本可能会比官网落后一些，通过`zkServer start`与`zkServer stop`启动与关闭ZooKeeper服务

```sh
 ~ brew info zookeeper
zookeeper: stable 3.4.14 (bottled), HEAD
Centralized server for distributed coordination of services
https://zookeeper.apache.org/
/usr/local/Cellar/zookeeper/3.4.14 (431 files, 36.5MB) *
 Poured from bottle on 2020-02-13 at 22:16:27
From: https://mirrors.tuna.tsinghua.edu.cn/git/homebrew/homebrew-core.git/Formula/zookeeper.rb
==> Options
--HEAD
	Install HEAD version
==> Caveats
To have launchd start zookeeper now and restart at login:
  brew services start zookeeper
Or, if you don't want/need a background service you can just run:
  zkServer start
==> Analytics
install: 5,370 (30 days), 17,277 (90 days), 67,785 (365 days)
install-on-request: 1,497 (30 days), 5,464 (90 days), 22,372 (365 days)
build-error: 0
```

## 2. 下载dubbo-admin并编译运行

[dubbo-admin](https://github.com/apache/dubbo-admin)默认是处于develop分支，这个分支下默认的dubbo版本是2.7.3（最新的dubbo版本是2.7.5），且develop下的UI比之前版本更好看，但是功能不完善，而且对数据中心进行了划分。

下载完成后在项目的根目录下执行（maven项目，需要提前安装maven）

```sh
# -Dmaven.test.skip=true忽略测试部分的编译和运行
mvn clean package -Dmaven.test.skip=true
```

如果没有忽略测试部分，可能会报错

```sh
[ERROR] Failed to execute goal org.apache.maven.plugins:maven-surefire-plugin:2.21.0:test (default-test) on project dubbo-admin-server: There are test failures.
```

develop分支需要用到node，在编译UI部分的过程中可能会遇到

```sh
[ERROR] sh: /Users/zhoutao/Projects/OpenSource/Web/dubbo-admin-develop/dubbo-admin-ui/node/node_modules/npm/node_modules/npm-lifecycle/node-gyp-bin/node-gyp: Permission denied
```

如果这个导致UI部分无法编译，可以执行`npm install bcrypt --unsafe-perms`。

如果成功编译，则会显示如下内容

```sh
main:
     [copy] Copying 1 file to /Users/zhoutao/Projects/OpenSource/Web/dubbo-admin-develop/dubbo-admin-distribution/target
[INFO] Executed tasks
[INFO] ------------------------------------------------------------------------
[INFO] Reactor Summary for dubbo-admin 0.1:
[INFO]
[INFO] dubbo-admin ........................................ SUCCESS [  2.473 s]
[INFO] dubbo-admin-ui ..................................... SUCCESS [01:16 min]
[INFO] dubbo-admin-server ................................. SUCCESS [  8.461 s]
[INFO] dubbo-admin-distribution ........................... SUCCESS [  1.161 s]
[INFO] ------------------------------------------------------------------------
[INFO] BUILD SUCCESS
[INFO] ------------------------------------------------------------------------
[INFO] Total time:  01:28 min
[INFO] Finished at: 2020-02-15T16:17:06+08:00
[INFO] ------------------------------------------------------------------------
```

由于我们下载下来并没有修改任何dubbo-admin的配置，因此会运行在8080端口，且ZooKeeper的地址和端口都为默认的`127.0.0.1:2181`。

我们可以在`dubbo-admin-distribution/target`下找到编译完成的jar包`dubbo-admin-0.1.jar`，然后直接运行即可

```sh
java -jar dubbo-admin-0.1.jar
```

然后就可以在`http://localhost:8080`查看


## 3. 测试dubbo-admin

如果dubbo-admin正常运行，则我们编写的测试项目中生产者注册的服务以及消费者需要使用的服务会显示在网页中。

### 3.1 生产者

项目依赖`pom.xml`

```xml
<dependency>
    <groupId>org.apache.dubbo</groupId>
    <artifactId>dubbo-spring-boot-starter</artifactId>
    <version>2.7.3</version>
</dependency>

<dependency>
    <groupId>org.apache.curator</groupId>
    <artifactId>curator-recipes</artifactId>
    <version>4.2.0</version>
</dependency>
<dependency>
    <groupId>org.apache.curator</groupId>
    <artifactId>curator-client</artifactId>
    <version>4.2.0</version>
</dependency>
<dependency>
    <groupId>org.apache.curator</groupId>
    <artifactId>curator-framework</artifactId>
    <version>4.2.0</version>
</dependency>

<dependency>
    <groupId>org.apache.zookeeper</groupId>
    <artifactId>zookeeper</artifactId>
    <version>3.4.14</version>
    <exclusions>
        <exclusion>
            <groupId>org.slf4j</groupId>
            <artifactId>slf4j-log4j12</artifactId>
        </exclusion>
    </exclusions>
</dependency>
```

项目配置`application.properties`

```properties
server.port=8082
dubbo.application.name=provider-server
dubbo.registry.address=zookeeper://127.0.0.1:2181
# 定义需要扫描的包
dubbo.scan.base-packages=com.tao.service
```

定义service和实体类pojo

```java)
public interface UserService {)
    public User updateUser(User oldUser);
}

public interface TicketService {
    public String getTicket();
}

public class User implements Serializable {
    public int id;
    public String name;

    public int getId() {
        return id;
    }

    public void setId(int id) {
        this.id = id;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    @Override
    public String toString() {
        return "User{" +
                "id=" + id +
                ", name='" + name + '\'' +
                '}';
    }
}
```

以及service接口的实现类，需要注意`@Service`注解是dubbo提供的

```java
@Service // org.apache.dubbo.config.annotation.Service
@Component
public class UserServiceImpl implements UserService {
    @Override
    public User updateUser(User oldUser) {
        oldUser.setId(oldUser.getId() + 233);
        oldUser.setName(oldUser.getName() + ": updated");
        return oldUser;
    }
}

@Service // org.apache.dubbo.config.annotation.Service
@Component
public class TicketServiceImpl implements TicketService {
    @Override
    public String getTicket() {
        return "Get Ticket";
    }
}
```

只要上面这个生产者项目可以运行成功，则可以在dubbo-admin中查看提供的服务


并且可以查看方法的参数与返回值类型，还可以测试


**需要注意的是此时非常有可能出现无法查看元数据的情况**


大概率是因为dubbo-admin的dubbo版本与生产者中使用的dubbo版本不相同导致的，所以上面的`pom.xml`文件中我使用的是2.7.3版本。也有可能是因为其他原因，具体可以看issue。

### 3.2 消费者

`pom.xml`同生产者

项目配置`application.properties`

```properties
server.port=8081
dubbo.application.name=consumer-server
dubbo.registry.address=zookeeper://127.0.0.1:2181
```

**service接口和实体类pojo的包名路径必须与生产者完全相同，而且不再需要service的实现类**

测试Controller

```java
@RestController
public class HelloController {
    // 注意这里需要使用dubbo的@Reference注解)
    @Reference(check = false)
    TicketService ticketService;

    @Reference(check = false)
    UserService userService;

    @RequestMapping("/test")
    public String test() {
        User user = new User();
        user.setId(1);
        user.setName("Sam");
        return ticketService.getTicket() + " ------ " + userService.updateUser(user);
    }
}
```

最终结果，如果可以在消费者中调用到生产者提供的额服务方法即可说明RPC调用成功

