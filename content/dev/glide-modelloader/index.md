---
title: Glide定制ModelLoader与ResourceDecoder
date: '2020-01-01'
draft: false
categories:
- dev
tags:
- Android
- Glide
- 工具
- 教程
- 机器学习
- 模型
- 源码分析
description: 参考： 通常使用Glide时的方式为： Glide.with(context) .load(myUrl) .into(imageView);
  load`方法中能够接受的参数为String类型的图片地址或者Uri类型的路径，但是针对不同的应用场景需要使用其他格式的图片数据，那么图片可能来自于一串Base64编码后的字符串，或者其他形式的数据，因此Glide提供了定制ModelLoader的方式用于自
---

参考：[编写定制的 ModelLoader](https://muyangmin.github.io/glide-docs-cn/tut/custom-modelloader.html)

## 一、使用ModelLoader

### 1. ModelLoader目的

通常使用Glide时的方式为：

```java
Glide.with(context)
    .load(myUrl)
    .into(imageView);
```

`load`方法中能够接受的参数为String类型的图片地址或者Uri类型的路径，但是针对不同的应用场景需要使用其他格式的图片数据，那么图片可能来自于一串Base64编码后的字符串，或者其他形式的数据，因此Glide提供了定制ModelLoader的方式用于自定义加载图片，并且不会影响原来可以使用的String类型地址等。

### 2. ModelLoader输入与输出

为了能够load其他类型的图片数据，需要定制ModelLoader，即ModelLoader的输入为自定义的图片数据；ModelLoader的输出Glide默认提供了三种分别是`InputStream`、`ByteBuffer`和`ParcelFileDescriptor`，前两个是输出图片数据，最后一个是输出视频数据。输出的数据还需要经过ResourceDecoder解码，最终转为Bitmap对象并被放入带ImageView中。

### 3. 示例代码

以Base64编码后的图片数据String作为输入为例，ModelLoader输出必然是`ByteBuffer`类型，输入数据如下：

```java
    private static final String DATA_URI =
            "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQEAYABgAAD//gA7Q1JFQVRPUjogZ2QtanBlZyB2MS4wICh1c2luZ"
                    + "yBJSkcgSlBFRyB2ODApLCBxdWFsaXR5ID0gNzUK/9sAQwAIBgYHBgUIBwcHCQkICgwUDQwLCwwZEhMPFB0aHx4"
                    + "dGhwcICQuJyAiLCMcHCg3KSwwMTQ0NB8nOT04MjwuMzQy/9sAQwEJCQkMCwwYDQ0YMiEcITIyMjIyMjIyMjIyM"
                    + "jIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIy/8AAEQgAZABkAwEiAAIRAQMRAf/EAB8AAAE"
                    + "FAQEBAQEBAAAAAAAAAAABAgMEBQYHCAkKC//EALUQAAIBAwMCBAMFBQQEAAABfQECAwAEEQUSITFBBhNRYQcic"
                    + "RQygZGhCCNCscEVUtHwJDNicoIJChYXGBkaJSYnKCkqNDU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN"
                    + "0dXZ3eHl6g4SFhoeIiYqSk5SVlpeYmZqio6Slpqeoqaqys7S1tre4ubrCw8TFxsfIycrS09TV1tfY2drh4uPk5"
                    + "ebn6Onq8fLz9PX29/j5+v/EAB8BAAMBAQEBAQEBAQEAAAAAAAABAgMEBQYHCAkKC//EALURAAIBAgQEAwQHBQQ"
                    + "EAAECdwABAgMRBAUhMQYSQVEHYXETIjKBCBRCkaGxwQkjM1LwFWJy0QoWJDThJfEXGBkaJicoKSo1Njc4OTpDR"
                    + "EVGR0hJSlNUVVZXWFlaY2RlZmdoaWpzdHV2d3h5eoKDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i"
                    + "5usLDxMXGx8jJytLT1NXW19jZ2uLj5OXm5+jp6vLz9PX29/j5+v/aAAwDAQACEQMRAD8A+f6KKKACiiigAoooo"
                    + "AKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAoorU8NabDrPirSNLuGkWC9vYbe"
                    + "RoyAwV3CkjIIzg+hoAy6K6HxJ4VvdH1bVxbWF++kWd/Pax3kkLFCEkKDLgBc8DPvWbpuh6trLMul6Xe3xT7wtb"
                    + "d5dv12g0AUKKmuLO6tLtcW1tcQ3KNtaKRCrKfQqeapX+garo0STajpl7aQucLLcW7xqT7EgA0AWaKTVNI1LRb02GqWU9pergtDMhVgD0JHuO9ep/D74T3PiGa31bxDbvBoq4eK2cFXuvTHTEfTnv29aAIPhl8NJfFV5HqepwmLQoXz8wwbtgT8o4+56n8B3x7xq9lp39ly2F/DAmnNGUeFsIirtxt7Yx0x0q1FDDbwpDDGkcUahERVAVQOgA7V4R8aPGR1fWh4dsJybG0bN4yHh5uyk9gnp/e+lAHmWuQ6PF4gvl0F530hZmFobg5kMYJ25OBn2OM4xnmqNXrPT7rUrhrfT7a4u7hEaUxW8ZkcKOrFVBOB69Ko0AFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFABRRRQAUUUUAFFFFAH//2Q==";
```

首先创建自定义Base64ModelLoader，泛型为`<String, ByteBuffer>`输入和输出

```java
public final class Base64ModelLoader implements ModelLoader<String, ByteBuffer> {

    @Override
    public LoadData<ByteBuffer> buildLoadData(@NonNull String s, int width, int height, @NonNull Options options) {
        // 返回一个LoadData对象，其中需要key和value，key会被用在Glide缓存策略中，value为Base64DataFetcher，Base64DataFetcher为实际处理输入数据的类，将String转为ByteBuffer输出
        return new LoadData<>(new ObjectKey(s), new Base64DataFetcher(s));
    }

    @Override
    public boolean handles(@NonNull String s) {
        // true则表明通过自定义Base64ModelLoader处理此数据，false则表明通过Glide默认处理
        return s.startsWith("data:");
    }
}
```

创建Base64DataFetcher处理数据

```java
public class Base64DataFetcher implements DataFetcher<ByteBuffer> {

    private final String model;

    Base64DataFetcher(String model) {
        this.model = model;
    }

    @Override
    public void loadData(@NonNull Priority priority, DataCallback<? super ByteBuffer> callback) {
        // 数据处理过程很简单，通过Base64.decode
        String base64Section = getBase64SectionOfModel();
        byte[] data = Base64.decode(base64Section, Base64.DEFAULT);
        ByteBuffer byteBuffer = ByteBuffer.wrap(data);
        callback.onDataReady(byteBuffer);
    }

    private String getBase64SectionOfModel() {
        int startOfBase64Section = model.indexOf(',');
        return model.substring(startOfBase64Section + 1);
    }

    @Override
    public void cleanup() {
        // Intentionally empty only because we're not opening an InputStream or another I/O resource!
    }

    @Override
    public void cancel() {
        // Intentionally empty.
    }

    @NonNull
    @Override
    public Class<ByteBuffer> getDataClass() {
        // 返回输出数据类型
        return ByteBuffer.class;
    }

    @NonNull
    @Override
    public DataSource getDataSource() {
        // 表明属于本地数据，与Glide缓存策略相关，如果是远程图片链接，则为DataSource.REMOTE
        return DataSource.LOCAL;
    }
}

```

将自定义的Base64ModelLoader注册到Glide中，需要AppGlideModule和ModelLoaderFactory工厂类

```java
@GlideModule
public class MyAppGlideModule extends AppGlideModule {
    @Override
    public void registerComponents(@NonNull Context context, @NonNull Glide glide, @NonNull Registry registry) {
        // 输入与输出类型
        registry.prepend(String.class, ByteBuffer.class, new Base64ModelLoaderFactory());
    }
}
```

```java
public class Base64ModelLoaderFactory implements ModelLoaderFactory<String, ByteBuffer> {

    @NonNull
    @Override
    public ModelLoader<String, ByteBuffer> build(@NonNull MultiModelLoaderFactory multiFactory) {
        return new Base64ModelLoader();
    }

    @Override
    public void teardown() {

    }
}
```

最终使用，直接传入Base64编码数据即可

```java
@Override
protected void onCreate(Bundle savedInstanceState) {
    super.onCreate(savedInstanceState);
    setContentView(R.layout.activity_main);
    imageView = findViewById(R.id.imageView);

    Glide.with(this)
        .load(DATA_URI)
        .apply(RequestOptions.diskCacheStrategyOf(DiskCacheStrategy.NONE))
        .into(imageView);
}
```

## 二、使用ResourceDecoder

### 1. ResourceDecoder目的


ResourceDecoder处理最后一步将之前得到的数据转为Bitmap，通常来说Glide自带的各种Decoder会帮助我们自动处理，但是如果有应用场景，则可以自定义Decoder，比如优化内存、资源复用等等。

### 2. 示例

以ByteBuffer为输入，Bitmap为输出，此示例仅演示解码过程，ResourceDecoder泛型为`<ByteBuffer, Bitmap>`

```java
public class MyResourceDecoder implements ResourceDecoder<ByteBuffer, Bitmap> {

    private BitmapPool bitmapPool;

    public MyResourceDecoder(BitmapPool bitmapPool) {
        this.bitmapPool = bitmapPool;
    }

    @Override
    public boolean handles(@NonNull ByteBuffer source, @NonNull Options options) throws IOException {
        // 同ModelLoader，此处仅演示，所以返回true
        return true;
    }

    @Nullable
    @Override
    public Resource<Bitmap> decode(@NonNull ByteBuffer source, int width, int height, @NonNull Options options) throws IOException {
        // 处理解码，返回值必须为Resource
        InputStream inputStream = new ByteArrayInputStream(source.array());
        // 为了演示，仅将ByteBuffer转为InputStream，然后通过BitmapFactory解码为Bitmap
        Bitmap bitmap = BitmapFactory.decodeStream(inputStream);
        Log.i("MyResourceDecoder", "decoded");
        return new BitmapResource(bitmap, bitmapPool);
    }
}
```

注入到Glide配置中

```java
@GlideModule
public class MyAppGlideModule extends AppGlideModule {
    @Override
    public void registerComponents(@NonNull Context context, @NonNull Glide glide, @NonNull Registry registry) {
        registry.prepend(String.class, ByteBuffer.class, new Base64ModelLoaderFactory());
        // MyResourceDecoder的注入
        registry.prepend(Registry.BUCKET_BITMAP, ByteBuffer.class, Bitmap.class, new MyResourceDecoder(glide.getBitmapPool()));
    }
}
```

Activity中代码未修改。
