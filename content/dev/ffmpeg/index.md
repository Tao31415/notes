---
title: PCM
date: '2020-01-01'
draft: false
categories:
- dev
tags:
- FFmpeg
- 工具
- 源码分析
description: '> > PCM(Pulse Code Modulation，脉冲编码调制)音频数据是未经压缩的音频采样数据裸流，它是由模拟信号经过采样、量化、编码转换成的标准数字音频数据。
  | Name                      | 名称         | Desc                                                         |'
---

参考：

> [PCM音频数据](https://www.jianshu.com/p/fd43c1c82945)

> [WAV和PCM的关系和区别](https://www.jianshu.com/p/1d1f893e53e9)

PCM(Pulse Code Modulation，脉冲编码调制)音频数据是未经压缩的音频采样数据裸流，它是由模拟信号经过采样、量化、编码转换成的标准数字音频数据。

## PCM参数说明

| Name                      | 名称         | Desc                                                         |
| ------------------------- | ------------ | ------------------------------------------------------------ |
| Sample Rate               | 采样频率     | 一秒钟采集的数据，8kHz(电话)、44.1kHz(CD)、48kHz(DVD)。      |
| Sample Size               | 量化位数     | 通常该值为16-bit。                                           |
| Number of Channels        | 通道个数     | 常见的音频有立体声(stereo)和单声道(mono)两种类型，立体声包含左声道和右声道。另外还有环绕立体声等其它不太常用的类型。 |
| Sign                      | 符号位       | 比如用一字节表示的样本数据，有符号的话表示范围为-128 ~ 127，无符号是0 ~ 255。 |
| Byte Ordering             | 字节序       | 字节序是little-endian还是big-endian。通常均为little-endian。 |
| Integer Or Floating Point | 整形或浮点型 | 大多数格式的PCM样本数据使用整形表示，而在一些对精度要求高的应用方面，使用浮点类型表示PCM样本数据。 |

对于任何一种与时间相关的数据来说，必定存在一个对真实数据的采样过程，比如音频、视频，这是为了尽可能的平衡数据总量与数据质量之间的天平，采样率越高，音视频的连续性更强，直观感受就是质量非常好，单手不可避免的这样会导致需要存储的数据量会更多；在过去的数十年中，计算机硬件以及网络的发展（网速和硬盘），使得我们可以为了获得更佳的音视频质量采取更高的采样率。

对于音频数据的描述，一般是描述其音量，类似与图像领域的灰度，为了更佳细致的划分单个数据，可以采取不同的量化位数，位数越多则不同音量之间的过度越平滑，而图像色彩越细腻，同理数据总量也越多，一般而言计算机处理以一个字节为单位，所以一般是8的倍数。

通道数类似与RGB，为了提高声音体验，而且左右声道存储的数据可以有细微差别，从而实现更佳的体验。

符号位会影响编解码时的结果，必须提前确定。

字节序这是由于音频通常采用16bit（2byte）量化位数而产生的不同的规则，big endian是指低地址存放最高有效字节（MSB，Most Significant Bit），而little endian则是低地址存放最低有效字节（LSB，Least Significant Bit）。

下面用图像加以说明。比如数字0x12345678在两种不同字节序CPU中的存储顺序如下所示：

Big Endian

低地址                                            高地址

----------------------------------------------------------------------------->

|     12     |      34    |     56      |     78    |

Little Endian

低地址                                            高地址

----------------------------------------------------------------------------->

|     78     |      56    |     34      |     12    |

所有网络协议都是采用big endian的方式来传输数据的。所以也把big endian方式称之为网络字节序。当两台采用不同字节序的主机通信时，在发送数据之前都必须经过字节序的转换成为网络字节序后再进行传输。

## PCM数据格式

如果是单声道的音频文件，采样数据按时间的先后顺序依次存入（有的时候也会采用LRLRLR方式存储，只是另一个声道的数据为0），如果是双声道的话就按照LRLRLR的方式存储，存储的时候与字节序有关。big-endian模式如下图所示：

![https://i.loli.net/2020/06/22/apWgfqQEUSiCRky.png](https://i.loli.net/2020/06/22/apWgfqQEUSiCRky.png)

## FFmpeg支持的PCM数据格式

使用ffmpeg -formats命令，获取ffmpeg支持的音视频格式，其中我们可以找到支持的PCM格式。s是有符号，u是无符号，f是浮点数。
be是大端，le是小端。

```sh
 DE alaw            PCM A-law
 DE f32be           PCM 32-bit floating-point big-endian
 DE f32le           PCM 32-bit floating-point little-endian
 DE f64be           PCM 64-bit floating-point big-endian
 DE f64le           PCM 64-bit floating-point little-endian
 DE mulaw           PCM mu-law
 DE s16be           PCM signed 16-bit big-endian
 DE s16le           PCM signed 16-bit little-endian
 DE s24be           PCM signed 24-bit big-endian
 DE s24le           PCM signed 24-bit little-endian
 DE s32be           PCM signed 32-bit big-endian
 DE s32le           PCM signed 32-bit little-endian
 DE s8              PCM signed 8-bit
 DE u16be           PCM unsigned 16-bit big-endian
 DE u16le           PCM unsigned 16-bit little-endian
 DE u24be           PCM unsigned 24-bit big-endian
 DE u24le           PCM unsigned 24-bit little-endian
 DE u32be           PCM unsigned 32-bit big-endian
 DE u32le           PCM unsigned 32-bit little-endian
 DE u8              PCM unsigned 8-bit
```

## FFmpeg中Packed和Planar的PCM数据区别

FFmpeg中音视频数据基本上都有Packed和Planar两种存储方式，对于双声道音频来说，Packed方式为两个声道的数据交错存储；Planar方式为两个声道分开存储。假设一个L/R为一个采样点，数据存储的方式如下所示：

- Packed:   L R L R L R L R
- Planar:     L L L L R R R R

FFmpeg音频解码后的数据是存放在AVFrame结构中的。

- Packed格式，frame.data[0]或frame.extended_data[0]包含所有的音频数据中。
- Planar格式，frame.data[i]或者frame.extended_data[i]表示第i个声道的数据（假设声道0是第一个）, AVFrame.data数组大小固定为8，如果声道数超过8，需要从frame.extended_data获取声道数据。

```c
enum AVSampleFormat {
    AV_SAMPLE_FMT_NONE = -1,
    AV_SAMPLE_FMT_U8,          ///< unsigned 8 bits
    AV_SAMPLE_FMT_S16,         ///< signed 16 bits
    AV_SAMPLE_FMT_S32,         ///< signed 32 bits
    AV_SAMPLE_FMT_FLT,         ///< float
    AV_SAMPLE_FMT_DBL,         ///< double

    AV_SAMPLE_FMT_U8P,         ///< unsigned 8 bits, planar
    AV_SAMPLE_FMT_S16P,        ///< signed 16 bits, planar
    AV_SAMPLE_FMT_S32P,        ///< signed 32 bits, planar
    AV_SAMPLE_FMT_FLTP,        ///< float, planar
    AV_SAMPLE_FMT_DBLP,        ///< double, planar
    AV_SAMPLE_FMT_S64,         ///< signed 64 bits
    AV_SAMPLE_FMT_S64P,        ///< signed 64 bits, planar

    AV_SAMPLE_FMT_NB           ///< Number of sample formats. DO NOT USE if linking dynamically
};
```

说明：

- Planar模式是ffmpeg内部存储模式，我们实际使用的音频文件都是Packed模式的。
- FFmpeg解码不同格式的音频输出的音频采样格式不是一样。测试发现，其中AAC解码输出的数据为浮点型的 AV_SAMPLE_FMT_FLTP 格式，MP3解码输出的数据为 AV_SAMPLE_FMT_S16P 格式（使用的mp3文件为16位深）。具体采样格式可以查看解码后的AVFrame中的format成员或解码器的AVCodecContext中的sample_fmt成员。
- Planar或者Packed模式直接影响到保存文件时写文件的操作，操作数据的时候一定要先检测音频采样格式。

## WAV

WAVE格式音频（扩展名为".wav"）是Windows系统中最常见的一种音频。该格式的实质就是在PCM文件的前面加了一个文件头。WAVE文件是一种RIFF格式的文件。其基本块名称是"WAVE"，其中包含了两个子块"fmt"和"data"。从编程的角度简单说来就是由WAVE_HEADER、WAVE_FMT、WAVE_DATA、采样数据共4个部分组成。它的结构如下所示。

| WAVE_HEADER |
| ----------- |
| WAVE_FMT    |
| WAVE_DATA   |
| PCM数据     |

其中前3部分的结构如下所示。在写入WAVE文件头的时候给其中的每个字段赋上合适的值就可以了。但是有一点需要注意：WAVE_HEADER和WAVE_DATA中包含了一个文件长度信息的dwSize字段，该字段的值必须在写入完音频采样数据之后才能获得。因此这两个结构体最后才写入WAVE文件中。

```c
typedef struct WAVE_HEADER{
   char fccID[4];
   unsigned long dwSize;
   char fccType[4];
}WAVE_HEADER;

typedef struct WAVE_FMT{
   char  fccID[4];
   unsigned long dwSize;
   unsigned short wFormatTag;
   unsigned short wChannels;
   unsigned long dwSamplesPerSec;
   unsigned long dwAvgBytesPerSec;
   unsigned short wBlockAlign;
   unsigned short uiBitsPerSample;
}WAVE_FMT;

typedef struct WAVE_DATA{
   char       fccID[4];
   unsigned long dwSize;
}WAVE_DATA;
```
