---
title: Android 11更新
date: '2020-01-01'
draft: false
categories:
- dev
tags:
- Android
- 工具
- 教程
- 机器学习
- 源码分析
description: 前4个属于较大改动，需要考虑代码更改，第5个属于新增功能，不确定之前是否采用，所以先列出来以便后续更新。 参考 在Android10中已经适配了分区存储并使用MediaStore
  API操作媒体文件，使用SAF框架操作其他文件，Android11无法再使用  和  intent 操作访问某些目录
---

前4个属于较大改动，需要考虑代码更改，第5个属于新增功能，不确定之前是否采用，所以先列出来以便后续更新。

## 1. 存储更新

参考 [https://developer.android.google.cn/preview/privacy/storage?hl=zh-cn#scoped-storage](https://developer.android.google.cn/preview/privacy/storage?hl=zh-cn#scoped-storage)

### 1.1 强制执行分区存储（可能需要修改）

在Android10中已经适配了分区存储并使用MediaStore API操作媒体文件，使用SAF框架操作其他文件，Android11无法再使用 [`ACTION_OPEN_DOCUMENT`](https://developer.android.google.cn/reference/android/content/Intent?hl=zh-cn#ACTION_OPEN_DOCUMENT) 和 [`ACTION_OPEN_DOCUMENT_TREE`](https://developer.android.google.cn/reference/android/content/Intent?hl=zh-cn#ACTION_OPEN_DOCUMENT_TREE) intent 操作访问某些目录

### 1.2 媒体文件存储访问权限（无需修改）

在Android10适配时，不能通过直接路径访问外部存储，在Android11中取消此设定，现在可以通过直接文件路径访问媒体文件，但是与MediaStore API对比，直接使用路径性能会略有下降。

### 1.3 权限变更（需要考虑修改）

[`READ_EXTERNAL_STORAGE`](https://developer.android.google.cn/reference/android/Manifest.permission?hl=zh-cn#READ_EXTERNAL_STORAGE) 权限显示的对话框会指示您的应用正在请求访问照片、视频、音频剪辑和文件 ；

当target为Android11时，`WRITE_EXTERNAL_STORAGE` 权限和 `WRITE_MEDIA_STORAGE` 特许权限将不再提供任何其他访问权限；

如果需要写入共享存储空间（共享存储空间的文件可以被其他应用使用而且应用卸载后文件依然存在，比如需要把图片保存到本地，此时可以使用共享存储空间，即Pictures目录下，同理还有Music、Movies等目录），需要权限[`MANAGE_EXTERNAL_STORAGE`](https://developer.android.google.cn/reference/android/Manifest.permission?hl=zh-cn#MANAGE_EXTERNAL_STORAGE)，通过使用 [`ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION`](https://developer.android.google.cn/reference/android/provider/Settings?hl=zh-cn#ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION) intent 操作将用户引导至一个系统设置页面，在该页面上，用户可以为您的应用启用以下选项：**授予所有文件的管理权限**。

## 2. 权限更新

参考 [https://developer.android.google.cn/preview/privacy/permissions?hl=zh-cn](https://developer.android.google.cn/preview/privacy/permissions?hl=zh-cn)

### 2.1 一次性权限（需要修改）

![one-time-perm-myapp.png](https://developer.android.google.cn/preview/images/one-time-perm-myapp.png?hl=zh-cn)

在 Android 11 中，每当应用请求与位置信息、麦克风或摄像头相关的权限时，面向用户的权限对话框就会包含**仅限这一次**选项，如图所示。如果用户在对话框中选择此选项，系统会向您的应用授予临时的一次性权限。当您应用的 Activity 可见时，您的应用可以继续访问相关数据。如果用户随后将您的应用转到后台，则您的应用对相关数据的访问权限会在一小段时间后被撤消。

如果您在 Activity 可见时启动了一项前台服务，并且用户随后将您的应用转到后台，则您的应用可以继续访问相关数据，直到该前台服务停止。

**如果用户在您的应用失去对相关数据的访问权限后没有让您的应用回到前台，或者如果用户撤消了一次性权限，则系统会终止您应用的进程。** 需要测试PBX后台开启

## 3. 前台服务类型（需要修改）

参考[https://developer.android.google.cn/preview/privacy/foreground-service-types?hl=zh-cn](https://developer.android.google.cn/preview/privacy/foreground-service-types?hl=zh-cn)

前台服务访问摄像头和麦克风（PBX和Meeting可能需要修改）需要在该前台服务的声明的 `foregroundServiceType` 属性中添加新的 `camera` 和 `microphone` 类型：

```xml
<manifest>
  ...
  <service ...
           android:foregroundServiceType="camera|microphone" />
</manifest>
```

## 4. 自定义Toast更新（可能需要修改）

参考[https://developer.android.google.cn/preview/privacy/toasts?hl=zh-cn](https://developer.android.google.cn/preview/privacy/toasts?hl=zh-cn)

target为Android11时，如果使用了[`setView()`](https://developer.android.google.cn/reference/kotlin/android/widget/Toast?hl=zh-cn#setview)自定义Toast，则系统会屏蔽这些Toast，常规使用[`Toast.makeText()`](https://developer.android.google.cn/reference/kotlin/android/widget/Toast?hl=zh-cn#maketext)创建的Toast可以继续使用

## 5. 其他更新

参考[https://developer.android.google.cn/preview/behavior-changes-all?hl=zh-cn](https://developer.android.google.cn/preview/behavior-changes-all?hl=zh-cn)

### 5.1 JobScheduler API 调用限制调试（新功能）

JobScheduler可以实现定制自动化任务，Android5开始提供的API。Android 11 为应用提供调试支持，以便确定有可能超过特定速率限制的 `JobScheduler` API 调用。开发者可以利用此服务发现潜在的性能问题。对于 `debuggable` 清单属性设置为 true 的应用，超出速率限制的 `JobScheduler` API 调用将返回 [`RESULT_FAILURE`](https://developer.android.google.cn/reference/android/app/job/JobScheduler?hl=zh-cn#RESULT_FAILURE)。应设置适当的限制，以使正当合理的用例不会受到影响。

### 5.2 因 OTA 更新而重启设备后在未提供用户凭据的情况下执行文件级加密（可能需要修改）

设备接收 OTA 更新并重启后，放在受凭据保护的存储空间中的凭据加密密钥可立即用来执行[文件级加密 (FBE)](https://source.android.google.cn/security/encryption/file-based?hl=zh-cn) 操作。因此，设备重启后，在用户输入其 PIN 码、密码或绘制解锁图案以解锁设备之前，您的应用可以执行与文件级加密相关的操作。

### 5.3 后台位置信息访问权限（无需修改）

如果您的应用以 Android 11 为目标平台，则无法直接请求始终都能在后台访问位置信息。即使您的应用以 Android 10（API 级别 29）或更低版本为目标平台，用户看到的系统对话框也会包含相应按钮，用于控制前台位置信息访问权限。

### 5.4 应用使用情况统计信息隐私保护（无需修改）

为了更好地保护用户，Android 11 将每个用户的应用使用情况统计信息存储在[凭据加密存储空间](https://source.android.google.cn/security/encryption/file-based?hl=zh-cn)中。因此，系统和任何应用都无法访问该数据，除非 [`isUserUnlocked()`](https://developer.android.google.cn/reference/android/os/UserManager?hl=zh-cn#isUserUnlocked(android.os.UserHandle)) 返回 `true`，这发生在出现以下某种情况之后：

- 用户在系统启动后首次解锁其设备。
- 用户在设备上切换到自己的帐号。

如果您的应用已绑定到 [`UsageStatsManager`](https://developer.android.google.cn/reference/android/app/usage/UsageStatsManager?hl=zh-cn) 的实例，请检查您是否是在用户解锁其设备后在此对象上调用方法。如果并非如此，该 API 现在会返回 null 或空值。

### 5.5 MANAGE_OVERLAY_PERMISSION intent 始终会将用户转至系统权限屏幕（可能需要修改）

从 Android 11 开始，[`ACTION_MANAGE_OVERLAY_PERMISSION`](https://developer.android.google.cn/reference/android/provider/Settings?hl=zh-cn#ACTION_MANAGE_OVERLAY_PERMISSION) intent 始终会将用户转至顶级**设置**屏幕，用户可在其中授予或撤消应用的 [`SYSTEM_ALERT_WINDOW`](https://developer.android.google.cn/reference/android/Manifest.permission?hl=zh-cn#SYSTEM_ALERT_WINDOW) 权限。intent 中的任何 `package:` 数据都会被忽略。

在更低版本的 Android 中，`ACTION_MANAGE_OVERLAY_PERMISSION` intent 可以指定一个文件包，它会将用户转至应用专用屏幕来管理权限。Android 11 不再支持此功能，而是必须由用户先选择要对其授予或撤消权限的应用。此变更可以让权限的授予更有目的性，从而达到保护用户的目的。

### 5.6 在元数据文件中声明"无障碍"按钮使用情况（可能需要修改）

从 Android 11 开始，您的无障碍服务无法在运行时声明与系统的"无障碍"按钮的关联。如果您将 `AccessibilityServiceInfo.FLAG_REQUEST_ACCESSIBILITY_BUTTON` 附加到 `AccessibilityServiceInfo` 对象的 `flags` 属性，则框架不会将"无障碍"按钮回调事件传递给您的服务。

应在您的无障碍服务元数据文件（通常为 `res/raw/accessibilityservice.xml`）中使用 [`flagRequestAccessibilityButton`](https://developer.android.google.cn/reference/kotlin/android/accessibilityservice/AccessibilityServiceInfo?hl=zh-cn#android:accessibilityflags) 标记来声明您的无障碍服务与"无障碍"按钮的关联。

### 5.7 限制非 SDK 接口（需要测试后修改）

Android 11 包含更新后的受限制非 SDK 接口列表（基于与 Android 开发者之间的协作以及最新的内部测试）。在限制使用非 SDK 接口之前，我们会尽可能确保提供公开替代方案。

如果您的应用并非以 Android 11 为目标平台，那么其中一些变更可能不会立即对您产生影响。虽然您目前仍然可以使用灰名单中的一些非 SDK 接口（取决于您的应用的[目标 API 级别](https://developer.android.google.cn/guide/topics/manifest/uses-sdk-element?hl=zh-cn#target)），但如果您使用任何非 SDK 方法或字段，则应用无法运行的风险终归较高。

如果您不确定自己的应用是否使用了非 SDK 接口，则可以[测试该应用](https://developer.android.google.cn/distribute/best-practices/develop/restrictions-non-sdk-interfaces?hl=zh-cn#test-for-non-sdk)，进行确认。如果您的应用依赖于非 SDK 接口，则应该开始计划迁移到 SDK 替代方案。不过，我们知道某些应用具有使用非 SDK 接口的有效用例。如果您无法为应用中的某项功能找到使用非 SDK 接口的替代方案，则应该[请求新的公共 API](https://developer.android.google.cn/distribute/best-practices/develop/restrictions-non-sdk-interfaces?hl=zh-cn#feature-request)。

要详细了解此 Android 版本中的变更，请参阅 [Android 11 中有关限制非 SDK 接口的更新](https://developer.android.google.cn/preview/non-sdk-11?hl=zh-cn)。要全面了解有关非 SDK 接口的详细信息，请参阅[对非 SDK 接口的限制](https://developer.android.google.cn/distribute/best-practices/develop/restrictions-non-sdk-interfaces?hl=zh-cn)。

### 5.8 文件描述符排错程序 (fdsan)（不确定）

Android 10 引入了 `fdsan`（文件描述符排错程序）。`fdsan` 检测错误处理文件描述符所有权的错误，例如 use-after-close 和 double-close。在 Android 11 中，`fdsan` 的默认模式发生了变化。现在，`fdsan` 会在检测到错误时中止，而以前的行为则是记录警告并继续。如果您在应用中发现由于 `fdsan` 而导致的崩溃，请参阅 [`fdsan documentation`](https://android.googlesource.com/platform/bionic/+/master/docs/fdsan.md)。

### 5.9 Scudo Hardened Allocator（不确定）

Android 11 在内部使用 [Scudo Hardened Allocator](https://source.android.google.cn/devices/tech/debug/scudo?hl=zh-cn) 来为堆分配提供服务。Scudo 能够检测并减轻某些类型的内存安全违规行为。如果您在原生代码崩溃报告中发现与 Scuro 相关的崩溃（例如 `Scuro ERROR:`），请参阅 [Scuro 问题排查](https://source.android.google.cn/devices/tech/debug/scudo?hl=zh-cn#Troubleshooting)文档。

### 5.10 SSL 套接字默认情况下使用 Conscrypt SSL 引擎（不确定）

在 Android 11 中，默认的 `SSLSocket` 实现使用 [Conscrypt SSLEngine](https://github.com/google/conscrypt)。

### 5.11 Open Mobile API 变更（不确定）

从 Android 11 开始，Open Mobile API (OMAPI) 有了额外的功能：

- 解析运营商权限的规则。
- 使用以下一项或多项来自定义嵌入式安全元件 (eSE) 访问权限或配置 eSE：
  - 系统特许权限
  - 可配置的访问规则应用主数据 (ARA-M) 应用标识符 (AID)
  - 用于重置 OMAPI 读取器的系统 API
- 为读取器提供清晰的指示符，以便应用过滤设备功能。

### 5.12 支持并发使用多个摄像头（不确定）

Android 11 添加了 API 来查询对同时使用多个摄像头（包括前置摄像头和后置摄像头）的支持。

要在运行应用的设备上检查支持情况，请使用以下方法：

- [`getConcurrentStreamingCameraIds()`](https://developer.android.google.cn/reference/android/hardware/camera2/CameraManager?hl=zh-cn#getConcurrentStreamingCameraIds()) 可返回摄像头 ID 组合 `Set`，这些组合可与有保证的数据流组合并发进行流式传输（如果它们是由同一应用进程配置的）。
- [`isConcurrentSessionConfigurationSupported()`](https://developer.android.google.cn/reference/android/hardware/camera2/CameraManager?hl=zh-cn#isConcurrentSessionConfigurationSupported(java.util.Map)) 可查询摄像头设备是否可以并发支持相应的会话配置。

### 5.13 随机分配 MAC 地址（不确定）

在以 Android 10（API 级别 29）及更低版本为目标平台的应用中，MAC 地址的随机分配是基于每个 SSID 进行的，因为 [Passpoint](https://www.wi-fi.org/discover-wi-fi/passpoint) 可以连接到同一资料的不同 SSID。而在以 Android 11（API 级别"R"）及更高版本为目标平台的应用中，Passpoint 网络的 MAC 地址随机分配将更改为针对每个完全限定域名 (FQDN) 进行分配。

### 5.14 Netlink MAC 地址限制（不确定）

对于以 API 级别"R"及更高级别为目标平台的应用，非特权应用将无法访问设备的 MAC 地址；只有具有 IPv4 地址的网络接口可见。这会影响 [`getifaddrs()`](https://android.googlesource.com/platform/bionic/+/master/libc/include/ifaddrs.h#83) 和 [`NetworkInterface.getHardwareAddress()`](https://developer.android.google.cn/reference/java/net/NetworkInterface?hl=zh-cn#getHardwareAddress()) 方法，以及 `RTM_GETLINK` netlink 消息的发送。

下面列出了此变更会以哪些方式来影响应用：

- `NetworkInterface.getHardwareAddress()` 会针对每个接口返回 null。
- 应用无法对 `NETLINK_ROUTE` 套接字使用 `bind()` 函数。
- `IP` 命令不会返回有关接口的信息。

这些变更强制执行[不要使用 MAC 地址](https://developer.android.google.cn/training/articles/user-data-ids?hl=zh-cn#mac-addresses)中提供的指导。

请注意，大多数开发者应使用级别较高的 [`ConnectivityManager`](https://developer.android.google.cn/reference/android/net/ConnectivityManager?hl=zh-cn) API 而不是级别较低的 `NetworkInterface`/`getifaddrs()` API。

### 5.15 Firebase JobDispatcher 和 GCMNetworkManager（不确定）

如果您的应用以 API 级别"R"或更高级别为目标平台，则在搭载 Android 6.0（API 级别 23）或更高版本的设备上会停用 Firebase JobDispatcher 和 GcmNetworkManager API 调用。如需了解迁移，请参阅[从 Firebase JobDispatcher 迁移到 WorkManager](https://developer.android.google.cn/topic/libraries/architecture/workmanager/migrating-fb?hl=zh-cn) 和[从 GCMNetworkManager 迁移到 WorkManager](https://developer.android.google.cn/topic/libraries/architecture/workmanager/migrating-gcm?hl=zh-cn)。

### 5.16 堆指针标记（不确定）

现在，堆指针在最高有效字节 (MSB) 中有一个非零标记。错误地使用指针的应用（包括修改 MSB 的应用）现在会崩溃或遇到其他问题。这是支持未来启用了 ARM 内存标记扩展 (MTE) 的硬件所必需的变更。要了解详情，请参阅[已加标记的指针](https://source.android.google.cn/devices/tech/debug/tagged-pointers?hl=zh-cn)。

要停用此功能，请参阅 [`allowNativeHeapPointerTagging`](https://developer.android.google.cn/guide/topics/manifest/application-element?hl=zh-cn#allowNativeHeapPointerTagging) 清单文档。

### 5.17 高性能 VPN（不确定）

以 API 级别"R"及更高级别为目标平台的应用或在搭载 API 级别 29 及更高级别的设备上运行的应用可以将 IKEv2/IPsec 应用于 VPN（包括用户配置的 VPN 和基于应用的 VPN）。

VPN 本身在操作系统上运行，从而简化了在应用中建立 IKEv2/IPset VPN 连接所需的代码。

### 5.18 限制对 APN 数据库的读取访问（不确定）

以 Android 11 为目标平台的应用现在必须具备 [`Manifest.permission.WRITE_APN_SETTINGS`](https://developer.android.google.cn/reference/android/Manifest.permission?hl=zh-cn#WRITE_APN_SETTINGS) 特权才能读取或访问[电话](https://developer.android.google.cn/reference/android/provider/Telephony?hl=zh-cn)提供程序 APN 数据库。如果在不具备此权限的情况下尝试访问 APN 数据库，会生成安全异常。

### 5.19 每个进程的网络访问控制（不确定）

从 Android 11 开始，处理敏感用户数据的应用可以向每个进程授予网络访问权限。通过明确指定允许哪些进程访问网络，您可以隔离不需要上传数据的所有代码。

虽然不能保证防止您的应用意外上传数据，但该功能可让您降低应用中的错误导致数据泄露的几率。

下面显示了使用这项新功能的清单文件的示例：

```xml
<processes>
  <process />
  <deny-permission android:name="android.permission.INTERNET" />
  <process android:process=":withoutnet1" />
  <process android:process="com.android.cts.useprocess.withnet1">
    <allow-permission android:name="android.permission.INTERNET" />
  </process>
  <allow-permission android:name="android.permission.INTERNET" />
  <process android:process=":withoutnet2">
    <deny-permission android:name="android.permission.INTERNET" />
  </process>
  <process android:process="com.android.cts.useprocess.withnet2" />
</processes>

```

### 5.20 允许安装的多种 Passpoint 配置具有相同的 FQDN（不确定）

从 Android 11 开始，您可以使用 [`PasspointConfiguration.getUniqueId()`](https://developer.android.google.cn/reference/android/net/wifi/hotspot2/PasspointConfiguration?hl=zh-cn#getUniqueId()) 来获取 `PasspointConfiguration` 对象的唯一标识符，这样可让您应用的用户安装多个具有相同完全限定域名 (FQDN) 的配置文件。

当运营商在其网络上部署多个移动设备国家/地区代码 (MCC) 和移动网络代码 (MNC) 组合，但只有一个 FQDN 时，此功能非常有用。在 Android 11 及更高版本中，当用户安装具有 MCC 或 MNC 的 SIM 卡时，可以安装多个具有相同 FQDN（它将与家庭网络服务提供商提供的网络匹配）的配置文件。
