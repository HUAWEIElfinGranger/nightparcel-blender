# 雨巷拾件 · NightParcel 1.1

一件 Blender 电影动画试作。雨夜小巷里，快递员失手掉箱，流浪机器人抢先夹起包裹。两者争抢同一只纸箱，机器人松爪撤退，快递员取回包裹。

打开 `07_output/NightParcel.mp4` 查看无声成片。4 镜、24 秒、24 fps，576 帧，1024 × 576。打开 `01_project/NightParcel.blend` 查看 Blender 5.0.0 原生工程。用数字键盘 0 进入相机视图，在 1 至 576 帧间播放。镜头切换由时间轴标记绑定，单一场景，米制，单位比例 1.0。

## 镜头与动作

|镜头|帧号，含首尾|秒数范围|可观察动作|
|---|---|---|---|
|SH01 / Drop|1–144|0–6|跟随快递员降机位，纸箱从手中滑落，94 帧落地，98 帧回弹。|
|SH02 / Reach|145–288|6–12|两组平行夹爪张开接近，173–182 帧合拢，夹住直径 52 毫米的握柄。快递员第 250 帧抓回另一端。|
|SH03 / Tug|289–432|12–18|相机压低跟移，双方屈身反向拉扯，箱子从冷色店面向暖色灯下移动。|
|SH04 / Release|433–576|18–24|夹紧保持到第 445 帧。第 446–451 帧主动张爪，机械臂撤回，462 帧后夹指回位。双方隔街相望。|

## 1.1 的机械爪与画质

机器人骨架 Bracket 的 Clamp.L 和 Clamp.R 控制腕部。四个 Tine 对象的局部 Z 关键帧控制开合，各自带有接触垫 Pad 和端部零件。Slider 与 Slider inlay 伸缩，Jack.L 和 Jack.R 的位置、方向与伸长量使前臂连接腕部外壳。Magnet 对象的原点用作握柄对齐基准，实体电机位于握柄外侧。编辑夹爪时按侧别联动对应上、下夹指及导轨。无需 Python 驱动或启动脚本。

左右爪按两块夹垫的内表面测量净开口。第 162 帧为 248 毫米，第 182–445 帧为 52 毫米，第 446、447、449、451 帧分别为 68、110、210、248 毫米，最后回到待机的 82 毫米。共同握持从第 250 帧持续到第 445 帧。核对数据见 test.json，pads_mm_frame_R_L 的列依次是帧号、右爪与左爪净开口。

全片以 Cycles 固定 32 采样重新渲染，关闭自适应采样。工程和脚本均使用 OpenImageDenoise、颜色加反照率和法线、Accurate 预过滤，AgX Medium High Contrast，曝光 +0.28，Gamma 1。输出为 16 位 RGB PNG。保存的默认设备为 CPU，正式出片使用 NVIDIA OptiX 计算后由 OpenImageDenoise 降噪。不同硬件和驱动的像素结果可能有细微差别。

## 离线复核

在完整解压后的 NightParcel 目录运行。第一行用 Python 3.10 或更高版本标准库核对文件。第二行用 Blender 自带 Python 检查全部 576 帧，在新文件 fresh.json 写入结果，可与 test.json 比对。前两行不更改原始工程。

~~~text
python check_files.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P verify.py -- fresh.json
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P render.py -- NightParcel sample 94 162 182 250 445 449 451 467 cpu
~~~

第三行将独立核对帧放入 review 目录，已有同名文件会停止写入。具备 OptiX 的机器可把最后的 cpu 改为 gpu。可选填显卡型号片段选择设备。没有匹配的 OptiX 设备时请使用 cpu。

重渲全片时，单独复制 01_project 和 render.py 到一个新目录，在该目录执行以下命令。脚本按 SH01 至 SH04 自动分目录，已有图像不会覆盖。工程本身的默认相对路径指向第一镜目录。仅核对一个帧段时将 1 与 576 换为该段首尾帧号。

~~~text
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P render.py -- NightParcel 1 576 gpu
~~~

## 文件索引

01_project 保存原生工程。02_assets、03_cache、05_edit、06_audio 各自说明适用情况。模型、材质和动画均内置，雨线及涟漪是关键帧几何，无外部模拟和剪辑依赖。04_render 下每镜 144 张图。07_output 含成片及解码日志。08_preview 含各镜低码率视频、首中尾联系表和 12 张同帧 PNG。

shotlist.csv 提供分镜和核对帧号。manifest.json 包含制作参数、资源清单、授权文件和校验索引。SHA256SUMS.txt 覆盖除自身外的每个文件。verification.log 与 test.json 记录工程校验。rights.md 为与本版文件逐项关联的创作及授权附件。
