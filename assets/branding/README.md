# DiskSize 应用图标

`disksize-icon-source.png` 是选定的 1024 × 1024 透明 PNG 原图，来源于
本地生成候选图 `output/imagegen/disksize-icons-v1/transparent/01-flat-treemap.png`。
选定原图已随源码保存，重新生成启动器资源不依赖候选图目录。

在项目根目录执行以下命令可重新生成 Android 启动器图标（需要 Pillow）：

```powershell
python tools/generate-android-icons.py --preview .local/disksize-launcher-icon-preview.png
```

| 密度 | 普通图标 | 自适应前景 |
| --- | --- | --- |
| mdpi | 48 × 48 | 108 × 108 |
| hdpi | 72 × 72 | 162 × 162 |
| xhdpi | 96 × 96 | 216 × 216 |
| xxhdpi | 144 × 144 | 324 × 324 |
| xxxhdpi | 192 × 192 | 432 × 432 |

生成资源位于 `android/app/src/main/res/mipmap-*`。裁去原图多余留白后居中缩放，普通图标填充纯白背景。
自适应图标使用纯白背景层和透明前景层，透明源图作为原始素材保留。
自适应图标的前景使用 108 dp 画布，图形限制在半径 32 dp 的安全圆内，避免不同启动器裁切放大镜手柄。
当前应用最低支持 Android 10，普通和圆形启动器均使用自适应图标，无需额外的旧版圆形位图。
Android 13 及以上另提供基于前景透明度的主题图标。
预览展示纯白图标在浅色与深色环境中的显示效果。
