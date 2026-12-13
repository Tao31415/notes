---
title: YUV与RGB
date: '2020-01-01'
draft: false
categories:
- dev
description: '> > > YUV类似于RGB，也是描述像素的一种颜色空间，与RGB不同的是，YUV是为了兼容彩色电视与黑白电视之间的信号，下面将从YUV的定义开始说明其具体编码规则。
  我们很熟悉RGB的规则，图片中一个像素由三种色彩叠加而成，分别是红（R）、绿（G）、蓝（B），对于三个通道而言，其数值在0-255之间（0是最黑的，255是最白的）。对于单个通道而言，数值的含义仅仅是当前通道颜色分量的大小，以`R'
---

参考：

> [视音频数据处理入门：RGB、YUV像素数据处理](https://blog.csdn.net/leixiaohua1020/article/details/50534150)

> [YUV颜色编码解析](https://www.jianshu.com/p/a91502c00fb0)

> [YUV 格式与 RGB 格式的相互转换公式及C++ 代码](https://blog.csdn.net/liyuanbhu/article/details/68951683)

YUV类似于RGB，也是描述像素的一种颜色空间，与RGB不同的是，YUV是为了兼容彩色电视与黑白电视之间的信号，下面将从YUV的定义开始说明其具体编码规则。

## RGB简要说明

我们很熟悉RGB的规则，图片中一个像素由三种色彩叠加而成，分别是红（R）、绿（G）、蓝（B），对于三个通道而言，其数值在0-255之间（0是最黑的，255是最白的）。对于单个通道而言，数值的含义仅仅是当前通道颜色分量的大小，以`R:G:B = 255:255:255`为例，这个像素虽然每种颜色的分量很多，但是实际显示效果却是白色；而`R:G:B = 255:0:0`，红色分量很大且其他颜色分量为0，则显示效果为红色。

对于一张RGB图片来说，我们可以根据三个通道将其分解为三张图片，分别是R、G、B通道，此时三张图片都是灰度图像，越白的地方表示当前颜色通道的分量越高，所以草莓在第一张图片中比其他图片要更白

![https://i.loli.net/2020/06/11/Fmf7CDtBpbO4Xn1.jpg](https://i.loli.net/2020/06/11/Fmf7CDtBpbO4Xn1.jpg)

## RGB编码

| 编码   | 说明                                                         |
| ------ | ------------------------------------------------------------ |
| RGB565 | 每个像素用16位表示，RGB分量分别使用5位、6位、5位             |
| RGB555 | 每个像素用16位表示，RGB分量都使用5位（剩下1位不用）          |
| RGB24  | 每个像素用24位表示，RGB分量各使用8位                         |
| RGB32  | 每个像素用32位表示，RGB分量各使用8位（剩下8位不用）          |
| ARGB32 | 每个像素用32位表示，RGB分量各使用8位（剩下的8位用于表示Alpha通道值） |

RGB565，总计需要使用16位表示一个像素，编码格式为`R R R R R G G G    G G G B B B B B`总计2byte，前8位是高字节；

RGB555，总计需要16位，编码格式为`X R R R R G G    G G G B B B B B`，X表示不用，可以忽略，前8位是高字节；

RGB24，总计需要24位，编码格式为`BGR BGR BGR...`，一般来说在bmp格式的图片文件RGB信息是以`BGR`顺序存放的；

同理对RGB32和ARGB32，都是32位，Alpha通道表示透明度，编码格式为`BGRA BGRA BGRA...`，A在RGB32用作保留字节。

## YUV简要说明

Y表示亮度，也就是灰度值；UV一起表示色度，作用是描述影像色彩及饱和度，用于指定像素的颜色。YUV本质上也是Y'CbCr，Cb、Cr分量代表当前颜色对蓝色和红色的偏移程度。

![https://i.loli.net/2020/06/11/69dcwSoAGOm2Y4e.png](https://i.loli.net/2020/06/11/69dcwSoAGOm2Y4e.png)

由于亮度信息Y与色彩信息UV被分离，因此仅仅只传输Y信息也是可以输出黑白图像的，因此非常适合兼容黑白电视。从上到下依次是原图、Y、U、V

![https://i.loli.net/2020/06/11/ksZvKMuVw9d1elB.jpg](https://i.loli.net/2020/06/11/ksZvKMuVw9d1elB.jpg)

## YUV编码

YUV编码与YUV采样方式相关，与RGB有明显不同，这也是为什么YUV在视频流中占用字节数相对较少的原因。

### YUV采样

色度抽样方式用J:A:B表示
J:最小水平抽样的的宽度，一般为4
A:最小水平抽样区域第一行的色度抽样
B:最小水平抽样区域第二行的色度抽样

![https://i.loli.net/2020/06/11/eXFDEkqxrNamCSY.png](https://i.loli.net/2020/06/11/eXFDEkqxrNamCSY.png)

以`4:2:0`为例，这是一个8个像素的集合，对于Y分量来说，每一个像素都有其对应的Y值，如果以8位来描述Y、U、V分量的值，则共需要8byte的Y值，而对于UV来说以一对的形式$(U, V)$描述色彩（一般来说UV范围在$[-128, 127]$之间，但是在存储时范围为$[0, 255]$），很显然左边4个像素共用了一对$(U_1, V_1)$，右边4个像素共用了另一对$(U_2, V_2)$，因此需要4byte的UV值。也就是说，为了描述8个相邻的像素需要12byte（96位），平均一下是一个像素12位，比RGB24节省了一半的空间，所以说YUV编码的视频流占用的字节数会少很多。

### YUV存储方式

以上面提到的RGB24为代表，其存储方式是一个像素的RGB接上下一个像素的RGB，一般称之为packed格式；还有一种方式是planar，先连续存储所有像素点的Y，紧接着存储所有像素点的U，随后是所有像素点的V。

1. **YUVY 格式 （属于YUV422，packed）**

![https://i.loli.net/2020/06/11/fe2XRroENWtHVIS.png](https://i.loli.net/2020/06/11/fe2XRroENWtHVIS.png)

2. **UYVY 格式 （属于YUV422，packed）**

![https://i.loli.net/2020/06/11/Uz7WtmT2w9HCESp.png](https://i.loli.net/2020/06/11/Uz7WtmT2w9HCESp.png)

3. **YUV422P（属于YUV422，planar）**

![https://i.loli.net/2020/06/11/hUfrZi4QbRnqDS6.png](https://i.loli.net/2020/06/11/hUfrZi4QbRnqDS6.png)

4. **YV12，YU12格式（属于YUV420，planar）**

![https://i.loli.net/2020/06/11/yZOsAmFkohvdwJl.png](https://i.loli.net/2020/06/11/yZOsAmFkohvdwJl.png)

5. **NV12、NV21（属于YUV420，planar）**

![https://i.loli.net/2020/06/11/j3K2NgD8riGu4Zs.png](https://i.loli.net/2020/06/11/j3K2NgD8riGu4Zs.png)

YUV420 planar数据， 以720×488大小图象YUV420 planar为例，

其存储格式是： 共大小为(720×480×3>>1)字节，

分为三个部分:Y,U和V

Y分量：  (720×480)个字节

U(Cb)分量：(720×480>>2)个字节

V(Cr)分量：(720×480>>2)个字节

三个部分内部均是行优先存储，三个部分之间是Y,U,V 顺序存储。

即YUV数据的0––720×480字节是Y分量值，

720×480––720×480×5/4字节是U分量

720×480×5/4 ––720×480×3/2字节是V分量。

假设一个分辨率为8X4的YUV图像，

**YUV420sp格式如下图**：



![https://i.loli.net/2020/06/11/EvXNJblo4rQuFUO.png](https://i.loli.net/2020/06/11/EvXNJblo4rQuFUO.png)

**YUV420p数据格式如下图**

![https://i.loli.net/2020/06/11/IM2g7vzW93CKkt8.png](https://i.loli.net/2020/06/11/IM2g7vzW93CKkt8.png)

I420: YYYYYYYY UU VV  =>YUV420P
YV12: YYYYYYYY VV UU  =>YUV420P
NV12: YYYYYYYY UVUV   =>YUV420SP
NV21: YYYYYYYY VUVU   =>YUV420SP

## 转换

YUV格式由于其压缩了数据，适合传输时使用，但是对于在终端设备上显示来说还是RGB更加方便，因此最后的渲染阶段需要把YUV转为RGB。

![https://i.loli.net/2020/06/12/fWkN7pEsg59PaOC.jpg](https://i.loli.net/2020/06/12/fWkN7pEsg59PaOC.jpg)

上面这个式子需要根据实际情况进行修正以及优化。一般来说计算方式如下：

```c++
y = (unsigned char)( ( 66 * r + 129 * g +  25 * b + 128) >> 8) + 16  ;
u = (unsigned char)( ( -38 * r -  74 * g + 112 * b + 128) >> 8) + 128 ;
v = (unsigned char)( ( 112 * r -  94 * g -  18 * b + 128) >> 8) + 128 ;
```
