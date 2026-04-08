---
title: SpringCloud-Zipkin配置
date: '2020-02-21'
categories:
- Tips
draft: false
tags:
- Zipkin
- 工具
- 教程
- 机器学习
- 源码分析
description: '> Zipkin is a distributed tracing system. It helps gather timing data
  needed to troubleshoot latency problems in service architectures. Features include
  both the collection and lookup of this data'
---

参考：

> [Zipkin](https://zipkin.io/)

Zipkin is a distributed tracing system. It helps gather timing data needed to troubleshoot latency problems in service architectures. Features include both the collection and lookup of this data.

简而言之就是可以跟踪我们的服务，获取服务运行时的一些数据，比如运行时间等等，便于后续的debug，Zipkin内置UI界面，可以直接启用。

## 1. Docker方式

最简单且官方最推荐的方式就是直接通过Docker启用Zipkin服务，而且使用的是最新的版本

```sh
docker run -d -p 9411:9411 openzipkin/zipkin
```

或者通过jar包启动。

## 2. SpringCloud项目集成

本质上还是将Zipkin作为一个微服务启动，其他服务向Zipkin进行注册，从而获取其他服务的运行数据，但是Zipkin官方已经不推荐这种方式，而且在配置Zipkin微服务时会有各种问题。

### 2.1 问题汇总

> 1. SpringBoot:2.2.4.RELEASE + SpringCloud:Hoxton.RELEASE + zipkin-server:2.12.9

配置文件以及pom.xml

```xml
<!-- pom.xml的依赖 -->
<dependencies>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-web</artifactId>
    </dependency>
    <dependency>
        <groupId>io.zipkin.java</groupId>
        <artifactId>zipkin-server</artifactId>
        <version>2.12.9</version>
        <exclusions>
            <exclusion>
                <artifactId>log4j-slf4j-impl</artifactId>
                <groupId>org.apache.logging.log4j</groupId>
            </exclusion>
        </exclusions>
    </dependency>
    <dependency>
        <groupId>io.zipkin.java</groupId>
        <artifactId>zipkin-autoconfigure-ui</artifactId>
        <version>2.12.9</version>
    </dependency>
</dependencies>
```

一般来说需要将`log4j-slf4j-impl`移除，否则会有冲突

```log
Caused by: org.apache.logging.log4j.LoggingException: log4j-slf4j-impl cannot be present with log4j-to-slf4j
```

启动类加上`@EnableZipkinServer`注解，`application.yml`暂时为空。

此时会报错

```log
Caused by: org.springframework.beans.factory.BeanCreationException: Error creating bean with name 'zipkin2.server.internal.ZipkinQueryApiV2': Bean instantiation via constructor failed; nested exception is java.lang.NoClassDefFoundError: zipkin2/internal/Buffer$Writer
```

这是因为我们的zipkin-server依赖的zipkin-2.19.0.jar中没有Buffer这个类导致的，因此需要降zipkin版本，我们将zipkin-server中的zipkin移除，然后依赖一个低版本2.12.9的zipkin

```xml
<dependencies>
    <dependency>
        <groupId>io.zipkin.java</groupId>
        <artifactId>zipkin-server</artifactId>
        <version>2.12.9</version>
        <exclusions>
            <exclusion>
                <artifactId>log4j-slf4j-impl</artifactId>
                <groupId>org.apache.logging.log4j</groupId>
            </exclusion>
            <exclusion>
                <groupId>io.zipkin.zipkin2</groupId>
                <artifactId>zipkin</artifactId>
            </exclusion>
        </exclusions>
    </dependency>
    <dependency>
        <groupId>io.zipkin.java</groupId>
        <artifactId>zipkin-autoconfigure-ui</artifactId>
        <version>2.12.9</version>
    </dependency>
    <dependency>
        <groupId>io.zipkin.zipkin2</groupId>
        <artifactId>zipkin</artifactId>
        <version>2.12.9</version>
    </dependency>
</dependencies>
```

但是依然报错，如下

```log
Description:

An attempt was made to call a method that does not exist. The attempt was made from the following location:

    zipkin2.server.internal.ZipkinHealthIndicator.<init>(ZipkinHealthIndicator.java:26)

The following method did not exist:

    org.springframework.boot.actuate.health.CompositeHealthIndicator.<init>(Lorg/springframework/boot/actuate/health/HealthAggregator;)V
```

这是由于SpringBoot中缺失了某些方法导致的，因此我们考虑降低SpringBoot的版本，降到2.1.9.RELEASE，但是依然会报错（**需要注意的是你的client服务可能无法在2.1.9.RELEASE下启动**）

```log
org.springframework.beans.factory.BeanCreationException: Error creating bean with name 'armeriaServer' defined in class path resource [com/linecorp/armeria/spring/ArmeriaAutoConfiguration.class]: Bean instantiation via factory method failed; nested exception is org.springframework.beans.BeanInstantiationException: Failed to instantiate [com.linecorp.armeria.server.Server]: Factory method 'armeriaServer' threw exception; nested exception is java.lang.NullPointerException
```

> 2. SpringBoot:2.1.9.RELEASE + SpringCloud:Hoxton.RELEASE + zipkin-server:2.12.9

此时需要修改我们的`application.yml`，使`compression`启用

```yaml
server:
  port: 8877
  compression:
    enabled: true
```

这样我们就能成功启用Zipkin，但是此时虽然设置了Zipkin的端口号为8877，但是实际上Zipkin还是在8080端口启动的，所以我们注册的client服务需要指定Zipkin端口为8080而不是8877。

此时我们的client配置如下（client的SpringBoot版本为2.2.4.RELEASE）：

```xml
<dependencies>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-web</artifactId>
    </dependency>
    <dependency>
        <groupId>org.springframework.cloud</groupId>
        <artifactId>spring-cloud-starter-zipkin</artifactId>
        <version>2.2.1.RELEASE</version>
    </dependency>
    <dependency>
        <groupId>org.springframework.cloud</groupId>
        <artifactId>spring-cloud-starter-netflix-eureka-client</artifactId>
        <version>2.2.1.RELEASE</version>
    </dependency>
</dependencies>
```

```yaml
server:
  port: 8090

spring:
  application:
    name: zipkinclient
  sleuth:
    web:
      client:
        enabled: true
    sampler:
      probability: 1.0
  zipkin:
    base-url: http://localhost:8080/
```

结果如下：

> 3. (不推荐，bug没填完，无法成功获取client信息)SpringBoot:2.1.9.RELEASE + SpringCloud:Hoxton.RELEASE + zipkin-server:2.9.4

上述配置由于Zipkin版本过高使得无法自定义端口，如果需要自定义端口，需要降低Zipkin版本至2.9.4（也可以自己尝试其他版本）

zipkin-server配置如下：

```xml
<dependencies>
    <dependency>
        <groupId>io.zipkin.java</groupId>
        <artifactId>zipkin-server</artifactId>
        <version>2.9.4</version>
        <exclusions>
            <exclusion>
                <artifactId>log4j-slf4j-impl</artifactId>
                <groupId>org.apache.logging.log4j</groupId>
            </exclusion>
        </exclusions>
    </dependency>
    <dependency>
        <groupId>io.zipkin.java</groupId>
        <artifactId>zipkin-autoconfigure-ui</artifactId>
        <version>2.9.4</version>
    </dependency>
</dependencies>
```

如果报错

```log
The bean 'characterEncodingFilter', defined in class path resource [zipkin/autoconfigure/ui/ZipkinUiAutoConfiguration.class], could not be registered. A bean with that name has already been defined in class path resource [org/springframework/boot/autoconfigure/web/servlet/HttpEncodingAutoConfiguration.class] and overriding is disabled.
```

则需要在`application.yml`中添加

```yaml
spring:
  main:
    allow-bean-definition-overriding: true
```

如果报错

```log
Error executing query: Prometheus requires that all meters with the same name have the same set of tag keys. There is already an existing meter named 'http_server_requests_seconds' containing tag keys [method, status, uri]. The meter you are attempting to register has keys [exception, method, outcome, status, uri].
```

则需要在`application.yml`中添加

```yaml
management:
  metrics:
    web:
      server:
        auto-time-requests: false
```
