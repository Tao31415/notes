---
title: Camera2
date: '2020-01-01'
draft: false
categories:
- dev
tags:
- Android
- Camera2
- 工具
- 源码分析
description: '> > > > Camera2适用于替代Camera API而设计的，目前Camera API已被弃用，而CameraX API还在开发中，因此需要使用Camera2过渡，用于实现对手机相机的细节操控，包括但不限于拍摄预览、闪光灯控制、相机特性获取'
---

参考：

> [CameraX](https://developer.android.google.cn/training/camerax)
>
> [Camera2 API](https://developer.android.google.cn/reference/android/hardware/camera2/package-summary)
>
> [Android平台Camera开发实践指南](https://juejin.im/post/5a33a5106fb9a04525782db5#heading-13)
>
> [camera-samples github](https://github.com/android/camera-samples)

Camera2适用于替代Camera API而设计的，目前Camera API已被弃用，而CameraX API还在开发中，因此需要使用Camera2过渡，用于实现对手机相机的细节操控，包括但不限于拍摄预览、闪光灯控制、相机特性获取。

## 1. 获取相机属性

```java
// Build.VERSION_CODES.N主要是后面使用了Stream API，可以使用循环或者其他方式来替代就不需要N以上，与此同时需要处理CameraAccessException异常
@RequiresApi(api = Build.VERSION_CODES.N)
List<FormatItem> getCameras() throws CameraAccessException {
    CameraManager cameraManager =
            (CameraManager) this.getSystemService(Context.CAMERA_SERVICE);
	// 获取设备相机信息需要CameraManager，这里使用assert断言，仅做测试使用，实际需要通过if判断做决策
    assert cameraManager != null;
    return enumerateCameras(cameraManager);
}

/**
 * 这个方法可以将相机信息中方向信息转为String，便于测试及封装，输入为int
 * @param value 方向信息
 * @return String
 */
private String lensOrientationString(int value) {
    switch (value) {
        case CameraCharacteristics.LENS_FACING_BACK:
            return "Back";
        case CameraCharacteristics.LENS_FACING_FRONT:
            return "Front";
        case CameraCharacteristics.LENS_FACING_EXTERNAL:
            return "External";
        default:
            return "Unknown";
    }
}

/**
 * 这个方法可以将所有相机信息封装为FormatItem，这里包括前置、后置相机
 * @param cameraManager CameraManager
 * @return List<FormatItem>
 */
@RequiresApi(api = Build.VERSION_CODES.N)
private List<FormatItem> enumerateCameras(CameraManager cameraManager) throws CameraAccessException {
    List<FormatItem> availableCameras = new ArrayList<>();

    // 这里使用Stream API，也可以选择循环或其他方式，Stream API效率较高且使用简便，这里将可以被使用的相机ID返回
    // cameraManager.getCameraIdList()可以返回相机ID数组，通过ID获取更加详细的信息
    List<String> cameraIds = Arrays.stream(cameraManager.getCameraIdList()).filter(it -> {
        // CameraCharacteristics是相机信息的封装类，一个Map类型，根据不同的字段映射不同的相机信息
        CameraCharacteristics characteristics = null;
        try {
            characteristics = cameraManager.getCameraCharacteristics(it);
        } catch (CameraAccessException e) {
            e.printStackTrace();
        }
        // 所有的assert断言都是简单测试，实际请做出null处理
        assert characteristics != null;
        // CameraCharacteristics.REQUEST_AVAILABLE_CAPABILITIES映射的是相机的各种能力，用数组保存，比如是否支持Raw格式照片、是否支持深度信息照片、是否支持运动捕捉等等，其中最基础的是CameraMetadata.REQUEST_AVAILABLE_CAPABILITIES_BACKWARD_COMPATIBLE，没有这个属性说明此相机无法使用Camera API操控，因此也无法使用。
        int[] capabilities = characteristics.get(
                CameraCharacteristics.REQUEST_AVAILABLE_CAPABILITIES);
        if (capabilities != null) {
            return Arrays.stream(capabilities).anyMatch(capability ->
                    capability == CameraMetadata.REQUEST_AVAILABLE_CAPABILITIES_BACKWARD_COMPATIBLE);
        }
        return false;
    }).collect(Collectors.toList());


    // 对相机ID来说，信息还是太少了，因此需要根据ID获取更加详细的信息，并进行封装
    cameraIds.forEach(id -> {
        try {
            CameraCharacteristics characteristics = cameraManager.getCameraCharacteristics(id);
            // CameraCharacteristics.LENS_FACING映射的是相机方向，前置后置
            Integer facing = characteristics.get(CameraCharacteristics.LENS_FACING);
            assert facing != null;
            String orientation = lensOrientationString(facing);
            int[] capabilities = characteristics.get(
                    CameraCharacteristics.REQUEST_AVAILABLE_CAPABILITIES);
            // CameraCharacteristics.SCALER_STREAM_CONFIGURATION_MAP映射的是相机格式、图片支持Size以及硬件水平等信息，这里仅需要getOutputFormats，输出格式
            StreamConfigurationMap map = characteristics.get(
                    CameraCharacteristics.SCALER_STREAM_CONFIGURATION_MAP);
            assert map != null;
            int[] outputFormats = map.getOutputFormats();
            // JPEG是默认都支持的，所以直接加入
            availableCameras.add(new FormatItem(
                    orientation + " JPEG " + id, id, ImageFormat.JPEG));
            // 其它格式，比如相机如果支持输出Raw格式照片，那么必须同时在capability和outputFormats都支持Raw才可以将其加入到可用相机List中
            assert capabilities != null;
            if (Arrays.stream(capabilities).anyMatch(capability ->
                    capability == CameraCharacteristics.REQUEST_AVAILABLE_CAPABILITIES_RAW) &&
                    Arrays.stream(outputFormats).anyMatch(format -> format == ImageFormat.RAW_SENSOR)) {
                availableCameras.add(new FormatItem(
                        orientation + " RAW " + id, id, ImageFormat.RAW_SENSOR));
            }

            // 同理对包含深度信息相机
            if (Arrays.stream(capabilities).anyMatch(capability ->
                    capability == CameraCharacteristics.REQUEST_AVAILABLE_CAPABILITIES_DEPTH_OUTPUT) &&
                    Arrays.stream(outputFormats).anyMatch(format -> format == ImageFormat.DEPTH_JPEG)) {
                availableCameras.add(new FormatItem(
                        orientation + " DEPTH " + id, id, ImageFormat.DEPTH_JPEG));
            }
        } catch (CameraAccessException e) {
            e.printStackTrace();
        }

    });
    return availableCameras;
}
// FormatItem{title='Back JPEG 0', cameraId='0', format=256}
// FormatItem{title='Front JPEG 1', cameraId='1', format=256}
private static class FormatItem {
    private String title;
    private String cameraId;
    private int format;

    FormatItem(String title, String cameraId, int format) {
        this.title = title;
        this.cameraId = cameraId;
        this.format = format;
    }

    @NonNull
    @Override
    public String toString() {
        return "FormatItem{" +
                "title='" + title + '\'' +
                ", cameraId='" + cameraId + '\'' +
                ", format=" + format +
                '}';
    }
}
```

## 2. 初始化及预览

```java
@RequiresApi(api = Build.VERSION_CODES.N)
@Override
protected void onCreate(Bundle savedInstanceState) {
    super.onCreate(savedInstanceState);
    setContentView(R.layout.activity_camera);
    // 这里Log打印相机信息仅做测试使用，实际需要根据需求选择对应的相机，后面的代码中被写死了cameras.get(0).cameraId
    // 使用第一个相机，在测试设备小米6上第一个是后置相机
    try {
        cameras = getCameras();
        cameras.forEach(formatItem -> Log.i(TAG, formatItem.toString()));
    } catch (CameraAccessException e) {
        e.printStackTrace();
    }
	// 同理需要CameraManager，并获取相机信息characteristics，并处理异常
    cameraManager = (CameraManager) this.getSystemService(Context.CAMERA_SERVICE);
    try {
        assert cameraManager != null;
        characteristics = cameraManager.getCameraCharacteristics(cameras.get(0).cameraId);
    } catch (CameraAccessException e) {
        e.printStackTrace();
    }
    // overlay用于切换视图时避免闪屏
    overlay = findViewById(R.id.overlay);
    // viewFinder是一个自定义SurfaceView，用于预览图像
    viewFinder = findViewById(R.id.view_finder);
    viewFinder.getHolder().addCallback(new SurfaceHolder.Callback() {
        @Override
        public void surfaceCreated(SurfaceHolder holder) {
            Size previewSize = CameraUtils.getPreviewOutputSize(
                    viewFinder.getDisplay(), characteristics, SurfaceHolder.class, null);
            Log.d(TAG, "View finder size: " + viewFinder.getWidth() + " x " + viewFinder.getHeight());
            Log.d(TAG, "Selected preview size: " + previewSize.toString());
            viewFinder.setAspectRatio(previewSize.getWidth(), previewSize.getHeight());
            viewFinder.post(() -> {
                try {
                    initializeCamera();
                } catch (CameraAccessException e) {
                    e.printStackTrace();
                }
            });
        }

        @Override
        public void surfaceChanged(SurfaceHolder holder, int format, int width, int height) {

        }

        @Override
        public void surfaceDestroyed(SurfaceHolder holder) {

        }
    });
  // todo 旋转设备导致的图片拍摄最终方向信息需要被写入图片信息中
}
```

```java
@RequiresApi(api = Build.VERSION_CODES.N)
private void initializeCamera() throws CameraAccessException {
    Log.d(TAG, "init camera and preview");

    cameraThread = new HandlerThread("Camera2");
    cameraThread.start();
    cameraHandler = new Handler(cameraThread.getLooper());

    // 开启相机
    camera = openCamera(cameraManager, cameras.get(0).cameraId, cameraHandler);

    // 获取能够在当前屏幕显示且相机支持的最大分辨率，用这个Size初始化ImageReader，这里用Stream API，实际使用中需要修改并处理异常和null
    Optional<Size> optionalSize = Arrays.stream(Objects.requireNonNull(
            characteristics.get(CameraCharacteristics.SCALER_STREAM_CONFIGURATION_MAP))
            .getOutputSizes(cameras.get(0).format)).max((o1, o2) -> o1.getHeight() * o1.getWidth() - o2.getHeight() * o2.getWidth());

    optionalSize.ifPresent(size -> imageReader = ImageReader.newInstance(
            size.getWidth(), size.getHeight(), cameras.get(0).format, IMAGE_BUFFER_SIZE));

    // 相机产生的帧需要输出到Surface上，这里就需要预览的SurfaceView的Surface和用于保存的ImageReader的Surface
    List<Surface> targets = Arrays.asList(viewFinder.getHolder().getSurface(), imageReader.getSurface());
	// 调用createCaptureSession开启session
    camera.createCaptureSession(targets, new CameraCaptureSession.StateCallback() {
        @Override
        public void onConfigured(@NonNull CameraCaptureSession cameraCaptureSession) {
            try {
                CaptureRequest.Builder captureRequest = camera.createCaptureRequest(
                        CameraDevice.TEMPLATE_PREVIEW);
                captureRequest.addTarget(viewFinder.getHolder().getSurface());
                session = cameraCaptureSession;
                // 通过session发送请求，CameraDevice.TEMPLATE_PREVIEW预览请求
                session.setRepeatingRequest(captureRequest.build(), null, cameraHandler);
            } catch (CameraAccessException e) {
                e.printStackTrace();
            }

        }

        @Override
        public void onConfigureFailed(@NonNull CameraCaptureSession session) {
            Log.e(TAG, "Camera session configuration failed");
        }
    }, cameraHandler);


    findViewById(R.id.capture_button).setOnClickListener(v -> {
        v.setEnabled(false);
        try {
            takePicture();
        } catch (CameraAccessException e) {
            e.printStackTrace();
        }
    });
}
```

## 3. 开始拍照及保存

```java
// google demo中使用Kotlin协程做线程切换，理论上来说保存图片等操作需要在IO线程中进行，这里仅做测试
private void takePicture() throws CameraAccessException {

    imageReaderThread = new HandlerThread("ImageReaderThread");
    imageReaderThread.start();
    imageReaderHandler = new Handler(imageReaderThread.getLooper());

    // imageReader监听图片是否准备就绪
    imageReader.setOnImageAvailableListener(reader -> {
        Image image = reader.acquireNextImage();
        File output = saveImage(image);
        if (output != null) {
            Log.d(TAG, "Image saved: " + output.getAbsolutePath());
            // 这里需要判断图片是否为jpg格式，此处不严谨
            if (output.getAbsolutePath().contains("jpg")) {
                try {
                    // 将图片的EXIF信息写入
                    ExifInterface exif = new ExifInterface(output.getAbsolutePath());
                    // 方向信息，这里写死了为6，也就是正向垂直方向，3是向右横向，需要通过onCaptureCompleted里获取信息并计算得到
                    exif.setAttribute(
                            ExifInterface.TAG_ORIENTATION, "6");
                    exif.saveAttributes();
                } catch (IOException e) {
                    e.printStackTrace();
                }
            }
            startImageView(output.getAbsolutePath());
        }
    }, imageReaderHandler);

    CaptureRequest.Builder captureRequest = session.getDevice().createCaptureRequest(
            CameraDevice.TEMPLATE_STILL_CAPTURE);
    captureRequest.addTarget(imageReader.getSurface());
    // 通过session发送捕获请求CameraDevice.TEMPLATE_STILL_CAPTURE，目标是imageReader的Surface
    session.capture(captureRequest.build(), new CameraCaptureSession.CaptureCallback() {
        @Override
        public void onCaptureStarted(@NonNull CameraCaptureSession session, @NonNull CaptureRequest request, long timestamp, long frameNumber) {
            super.onCaptureStarted(session, request, timestamp, frameNumber);
            viewFinder.post(animationTask);
        }

        @Override
        public void onCaptureCompleted(@NonNull CameraCaptureSession session, @NonNull CaptureRequest request, @NonNull TotalCaptureResult result) {
            super.onCaptureCompleted(session, request, result);
            // 理论上来说需要在这里处理超时异常，并获取图片方向信息、时间戳信息等等EXIF，后续在保存图片是需要设置这些属性
        }
    }, cameraHandler);
}
```

```java
private File saveImage(Image image) {
    ByteBuffer buffer = image.getPlanes()[0].getBuffer();
    try {
        // NIO方式保存图片
        File output = createFile(getApplicationContext(), "jpg");
        FileOutputStream fe = new FileOutputStream(output, true);
        FileChannel fc = fe.getChannel();
        fc.write(buffer);
        return output;
    } catch (Exception e) {
        Log.e(TAG, "Unable to write JPEG image to file");
        e.printStackTrace();
    }
    return null;
}

private File createFile(Context context, String extension) {
    SimpleDateFormat sdf = new SimpleDateFormat("yyyy_MM_dd_HH_mm_ss_SSS", Locale.US);
    String child = "IMG_" + sdf.format(new Date()) + "." + extension;
    return new File(context.getFilesDir(), child);
}
```

## 4. 资源释放

```java
@Override
protected void onStop() {
    super.onStop();
    try {
        camera.close();
    } catch (Throwable throwable) {
        Log.e(TAG, "Error closing camera", throwable);
    }
}

@Override
protected void onDestroy() {
    super.onDestroy();
    cameraThread.quitSafely();
    imageReaderThread.quitSafely();
}
```
