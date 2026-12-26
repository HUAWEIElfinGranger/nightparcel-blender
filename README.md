# 雨巷拾件 · NightParcel 1.1

在霓虹灯照亮的雨巷，快递员手中的纸箱滑落。流浪机器人抢先攥住箱子，直到快递员夺回包裹。

[观看或下载成片](NightParcel/07_output/NightParcel.mp4) · [打开 Blender 工程](NightParcel/01_project/NightParcel.blend) · [下载完整交付分卷](https://github.com/HUAWEIElfinGranger/nightparcel-blender/releases/tag/v1.1) · [授权附件](NightParcel/rights.md)

![双方拉扯纸箱的第三镜中间帧](NightParcel/08_preview/SH03-match-0360.png)

24 秒无声动画，1024 × 576，24 fps。Blender 5.0.0 原生场景、两套角色骨架、四台绑定时间轴标记的相机。Cycles 固定 32 采样，OpenImageDenoise，AgX Medium High Contrast。工程自带全部模型、程序材质和关键帧，无需安装插件。

## 先看镜头

| 镜头及小样 | 帧范围 | 动作核对 | 首中尾联系表 |
| --- | --- | --- | --- |
| [SH01](NightParcel/08_preview/SH01.mp4) | 1–144 | 第 94 帧着地，98 帧回弹 | [查看](NightParcel/08_preview/SH01-contact.png) |
| [SH02](NightParcel/08_preview/SH02.mp4) | 145–288 | 第 182 帧双爪夹紧，250 帧快递员抓住另一侧 | [查看](NightParcel/08_preview/SH02-contact.png) |
| [SH03](NightParcel/08_preview/SH03.mp4) | 289–432 | 镜头跟随双方拉扯同一纸箱，背景由冷转暖 | [查看](NightParcel/08_preview/SH03-contact.png) |
| [SH04](NightParcel/08_preview/SH04.mp4) | 433–576 | 446–451 帧夹垫从 52 毫米张开至 248 毫米，机器人撤臂 | [查看](NightParcel/08_preview/SH04-contact.png) |

## 取得完整 613 个文件

仓库中的 [NightParcel](NightParcel/) 提供工程、成片、预览、脚本和清单，便于单独检查。576 张 16 位 PNG 原图随 **v1.1 发布附件** 提供。GitHub 自动生成的 Source code 压缩包仅含仓库内容。完整包保留八个交付目录及每镜 144 张原图。

1. 下载此版本仓库并解压，或把 [fetch.py](parts/fetch.py)、[join.py](parts/join.py) 和 [index.json](parts/index.json) 放在同一目录。仅需 Python 3.10 或更新版本的标准库。准备约 5 GB 可用空间。
2. 在三个文件所在目录运行下面的第一条命令。它会匿名下载 [v1.1](https://github.com/HUAWEIElfinGranger/nightparcel-blender/releases/tag/v1.1) 的 33 个分卷，跳过已验证的分卷，按清单逐卷校验并合并。手动下载时请把 .001 至 .033 放到索引旁，改用 `python join.py` 合并。
3. 后两条命令把完整工程解压到新目录并按 [清单](NightParcel/manifest.json) 校验所有内容。若要检查原图或运行 check_files.py，请使用这个新目录。

~~~sh
python fetch.py
python -m zipfile -e NightParcel-1.1.zip complete
python complete/NightParcel/check_files.py
~~~

完整包共 1,654,692,342 字节。[SHA-256](parts/NightParcel-1.1.sha256) 为 `1fc341325ce48c494a6019c7c5cb05595fbeaf8fd7d759de7090ed73504a9c4c`。

## 核对动作与工程

用 Blender 5.0.0 打开工程，按小键盘 0 查看相机视图。在含 verify.py 的 NightParcel 目录运行下面的命令即可逐帧核对。该检查独立于渲染原图。另见[工程说明](NightParcel/README.md)、[分镜表](NightParcel/shotlist.csv)与[真实运行记录](NightParcel/verification.log)。

~~~sh
blender -b -t 4 --factory-startup --disable-autoexec --python-exit-code 1 -P verify.py -- fresh.json
~~~

[夹爪逐帧测量](qa/grip.csv) · [工程数据](qa/scene.json) · [另存重开](qa/edit-reopen.json) · [四镜复渲](qa/rerender.json) · [媒体检查](qa/video-check.json)

工程与成片的使用范围见[创作及授权附件](NightParcel/rights.md)。
