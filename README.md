# 东南大学九龙湖校区三维共建

[领取任务](../../issues) · [分工和验收](CONTRIBUTING.md) · [室内精修图](preview/李文正图书馆·全馆预览/展廊·精修.png)

这是独立协作快照。校园初版、全馆 Blender 工程、离线漫游和精修图来自不同制作阶段。主创工作目录不会自动同步。

安装 Git 和 Git LFS 后执行

~~~sh
git lfs install
git clone https://github.com/BewusstseinEwigkeit/seu-jiulonghu-3d.git
cd seu-jiulonghu-3d
git lfs pull
git lfs fsck
~~~

- 直接双击 preview/李文正图书馆·自由漫游.html。若只有几百字节，请先拉取 LFS。
- 用 Blender 打开 scenes/李文正图书馆·全馆.blend。旧校园沙盘在 preview/九龙湖·东南大学.blend。
- 首次参与请从 Issues 选一个区域，先阅读 CONTRIBUTING.md。下面保留早期南阶工作流说明。
- 校园轮廓数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，按 ODbL 1.0 使用。其他来源见 assets 和 sources，保留原署名。
# 九龙湖 · 李文正图书馆南阶

先看 [昼夜对照页](昼夜对照.html)。拖动分界线可比较同一机位的晴天和雨后。点击机位名称换景，滚轮能放大局部。页面直接读上一级的原图，在本机断网也能打开。移动整个交付时请保留上级图片与本目录的相对位置。

要继续创作，直接打开 [可编辑的 Blender 工程](scenes/李文正图书馆·南阶.blend)。贴图、环境光和植物均已打包，无需下载插件或运行脚本。文件由 Blender 5.3.0 制作和验收。

## 怎么看

打开后是轻量实体视图，方便绕着建筑检查结构。在横幅场景按左右方向键即可切换 4 个机位。想看成片效果可直接打开下面的 PNG，或在 Blender 按 `F12` 渲染当前帧。选择竖幅时，用窗口顶部的场景选择器切到“02  映门 · 竖幅”。

| 画面 | 场景与帧 | 可观察的细节 |
|---|---|---|
| [树影](../李文正图书馆·树影.png) · [暮阶](../李文正图书馆·暮阶.png) | 中庭，横幅第 1 帧与第 4 帧 | 树荫落在侧墙上，傍晚檐下和临阶的灯亮起 |
| [正阶](../李文正图书馆·正阶.png) | 横幅 2，正阶 | 正中轴的三跑台阶、护墙、柱距和檐线 |
| [仰望](../李文正图书馆·仰望.png) | 横幅 3，仰望 | 雨棚开口、驳接幕墙与题字 |
| [檐下](../李文正图书馆·檐下.png) · [雨读](../李文正图书馆·雨读.png) | 雨读，横幅第 1 帧与第 4 帧 | 幕墙上的云、门内的书架、闸机、苏铁和潮湿地面 |
| [晴阶](../李文正图书馆·晴阶.png) · [映门](../李文正图书馆·映门.png) | 映门，第 1 帧与第 4 帧，竖幅 | 低角度正对入口，雨后浅水里的题字和涟漪 |

八张图来自同一组模型。五个默认视角可以直接切换。三张额外对照图固定同一机位，用下方命令覆盖时间轴的相机绑定。第 4 帧同时切换环境光、灯具、地面湿度和积水。时间轴用于独立静帧选景。用鼠标中键拖动能离开相机检查物体，用小键盘 0 返回。修改时建议先另存一份。直接按 F12 使用当前 Blender 的本机偏好，下面的后台流程会单独启用 OptiX，并且执行资源预检。

[建模范围与照片](sources/依据与范围.md) · [素材出处](assets/README.md) · [实测记录](验收/实测记录.md) · [长期约定](AGENTS.md) · [基础测试画面](验收/测试渲染.png)

## 继续制作

下面供负责技术实现的人使用。日常看图不需要这些步骤。命令在本目录的原生 Windows PowerShell 中运行，主机 Python 3.12 与 Blender 内置 Python 各自独立。外部工具依赖见 [requirements.txt](requirements.txt)，可在项目虚拟环境中安装。Blender 路径自动查找，也可用环境变量 `BLENDER_BIN` 指向可执行文件。

```powershell
python studio.py env
python studio.py check 'scenes/李文正图书馆·南阶.blend'
python studio.py plan 'scenes/李文正图书馆·南阶.blend' --frames 1 --width 960 --height 640 --samples 12
python studio.py render 'scenes/李文正图书馆·南阶.blend' --frames 1 --width 960 --height 640 --samples 12
python studio.py render 'scenes/李文正图书馆·南阶.blend' --scene-name '02  映门 · 竖幅' --frames 4 --width 720 --height 960 --samples 12
```

**额外对照图的渲染方式**

```powershell
python studio.py render 'scenes/李文正图书馆·南阶.blend' --camera 中庭 --frames 4 --width 2400 --height 1600 --samples 128 --denoiser OPTIX
python studio.py render 'scenes/李文正图书馆·南阶.blend' --camera 雨读 --frames 1 --width 2400 --height 1600 --samples 128 --denoiser OPTIX
python studio.py render 'scenes/李文正图书馆·南阶.blend' --camera 映门 --frames 1 --width 720 --height 960 --samples 24 --denoiser OPTIX
```

这里单独选用 OptiX 降噪，在这台电脑上可降低主内存峰值并增加显存用量。原五张图按场景默认降噪，横幅 2400 × 1600，竖幅 1680 × 2240，均为 80 次采样。补充的《晴阶》是 720 × 960 的竖屏比较样图，未插值放大。若有充足的内存与显存，可在计划中改成 1680 × 2240、128 次采样，重新评估后再出高分辨率对照图。每条只出一个静帧。

- 手工修改工程后执行 `check`。脚本构建和渲染会自动执行检查。所有命令都可在子命令前加 `--json` 取得结构化结果。默认状态在 `.runtime`，可用 `STUDIO_STATE` 指到其他本地工作盘。目录内的 `jobs` 是逐次检查、预算和渲染记录，`history` 是成功基线，`versions` 是按摘要保存的回退文件，`frames` 是分帧缓存。
- 资产重建按脚本、选项、声明输入、Blender 版本和工具脚本计算摘要。一般模块用 `--input` 补充依赖。南阶自动跟踪构建模块、题字轮廓、素材清单和校验值。相同输入复用已生成的工程，并重新打开检查。不同路径下的重要版本可用相同的 `--slot` 名做对比。未受管的文件或有外部改动的文件默认保留，确需以生成结果替换时先用 `--replace` 建立回退副本。恢复时把对应摘要的工程复制为新文件再检查。
- 每个渲染规格有独立目录，缓存键包括工程内容、外部文件、渲染器构建、驱动或 CPU、机位、尺寸和采样。用 `verify` 替换同参数的 `render` 可核对帧。中断后重发原命令只补缺失和损坏帧。要局部重算，在原渲染命令后加 `--redo 2,4`，重算帧必须包含在原请求中。已替换的候选留在该轮记录下，手改工程和原始素材均不参与缓存清理。
- 默认一次只启动一个本工作流的 Blender 进程。外部软件占用会影响实际余量。资源不足时先缩小加载分区和每批帧数，或明确选择 `--device CPU`，不自动改变质量。长任务用 `plan` 取回计划码，只有用户明确确认同一任务范围后才传 `--approve`。原生 Blender 的直接操作不会经过命令行检查。

## 从源文件重建

```powershell
python assets/fetch.py
python studio.py build modules/entrance.py 'scenes/南阶重建.blend' --options 'shots/南阶.json'
python studio.py build modules/sample.py 'scenes/测试场副本.blend'
python -m unittest discover -s tests -v
python tests/acceptance.py
python tests/verify_release.py
```

本地已有完整素材库时可指定 `STUDIO_ASSETS` 指向包含两个植被工程及 textures 子目录的目录，再执行构建。独立的 [尺寸拟合脚本](sources/fit.py) 仅用于核对估算尺度，需要 NumPy，不参与一般渲染。

| 工作内容 | 保存位置 |
|---|---|
| 编辑工程、机位选项 | `scenes`、`shots/南阶.json` |
| 建筑、门厅与绿化 | `modules/portico` 中的 skin、stairs、lobby、plants、terrace |
| 几何复用、材质、摄影 | kit、material、cameras |
| 日照与雨后灯光、共享关键帧 | cameras.sky、rain.setup、rain.switch |
| 镜头调色和画幅 | optics、portfolio |
| 分区装配 | [集合链接器](modules/assemble.py) 和 [局部装配示例](shots/分区示例.json) |
| 性能监测、检查、历史、分帧 | `pipeline` 与 [预算配置](settings.json) |
| 声音 | 当前静帧没有音频。后续音轨独立存放于 `assets/audio`，由剪辑文件引用，换音轨不重算图像 |

用 `python studio.py build modules/assemble.py 'scenes/门厅检查.blend' --options 'shots/分区示例.json'` 可创建门厅分区检查副本。保留原场景，示例工程只用于局部建模检查，不负责匹配成片光照。

完整分区清单的 `load_zones` 设为 `"all"` 时加载全部，改成分区名称数组时只加载指定区与公共项。路径相对清单本身。示例只链接南阶的部分集合供独立检查，不会改变源模型。带模拟的场景须先验证缓存。对渲染器无法判定的缓存和外部目录，需要核对所用版本、覆盖帧范围及实际画面，再将其纳入正式任务。

