# 九龙湖体育馆与梅园田径场

[任务 #3](https://github.com/BewusstseinEwigkeit/seu-jiulonghu-3d/issues/3) · [照片与尺寸依据](REFERENCES.md) · [验收和开销](CHECKS.md) · [装配清单](assembly.json)

![夕照下的西广场、金属折瓣与入口](sunset.webp)

所有预览均为 Blender 三维场景直出。相邻楼群沿用校园远景体块，便于核对尺度。只将 `asset.blend` 中的分区接入总场景。预览用的环境、补光、摄影机和邻楼都留在独立场景里。

## 同机位对照

以下三组使用同一套相机、日光、种植点、道路和邻楼。原版取自当前仓库的 [horizon.py](../../modules/campus/horizon.py)。全部图片可点击放大。

| 局部预览 · 原体块 | 局部预览 · 本次重建 |
| --- | --- |
| ![东阶原体块](before.webp) | ![东阶日光](after.webp) |
| ![体育馆原鸟瞰](aerial-before.webp) | ![主馆与四个训练馆](aerial.webp) |
| ![旧场地线](field-before.webp) | ![八道、草坪、围网及直道延长段](field.webp) |

| 东阶 · 同机位夕照 | 锁边、折返与采光缝 | 三组门与入口挑檐 |
| --- | --- | --- |
| ![傍晚](dusk.webp) | ![板缝](seams.webp) | ![入口](entry.webp) |
| 北面 | 南面 | 西面 |
| ![北](north.webp) | ![南](south.webp) | ![西](west.webp) |
| 主馆看台 | 屋盖下弦及马道 | 场地视线 |
| ![固定与活动座椅](stands.webp) | ![轮辐式张弦梁](roof.webp) | ![中圈看向场边](court.webp) |
| 起终点 | 球门与球网 | 遮雨棚和座席 |
| ![跑道地面](line.webp) | ![球门](goal.webp) | ![替补席](bench.webp) |

| 东北 1 号 | 西北 2 号 | 西南 3 号 | 东南 4 号 |
| --- | --- | --- | --- |
| ![篮排场](h1.webp) | ![后期羽球里场](h2.webp) | ![九片羽球场](h3.webp) | ![上层乒乓球馆](h4.webp) |

[副馆斜墙与深窗近看](wing.webp) ｜ 2 号馆里场存在不同年份的使用记录。默认采用 2023 年资料，保留 2015 年篮球方案。里场活动垫数量、门厅细部、机电、部分屋面附件和铺装均有推定。详见[取舍记录](REFERENCES.md)。

## 接入校园

采用 [model.py](../../modules/campus/model.py) 的米制坐标，Z 向上，地面 `G = -5.56`。表中角度是绕 +Z 的右手旋转。集合已定位，链接后保持单位变换。

| 清单分区 | 对应轮廓 | 锚点 XYZ（m） | 旋转（rad） |
| --- | --- | --- | ---: |
| 体育馆 · 03A | `630686644` | (700.20125, −86.60000, −5.56) | −0.00200983065 |
| 梅园田径场 · 03B | `630436323`、`817128624` | (941.87238, −450.14379, −5.56) | −0.0453325482 |
| 广场 · 03C | 随主馆，可独立省略 | 同 03A | 同 03A |

- **体育馆**。用四个翼楼角点和四个大阶底角求平移与转角，八点平面均方根差约 1.37 m。原轮廓距游泳馆 `851764288` 38.409 m，距焦廷标馆 `300020024` 64.738 m。两者均未替换。模型入口平台高出地面 5.435 m，中心帽高出地面 29.24 m。
- **梅园**。按仓库环线拟合直段及半圆，拟合半径约 42.054 m、半直段长约 42.049 m，径向均方根差约 0.676 m。该线穿过跑道区域。以拟合中心建立标准尺寸的八道与内场，草坪不再沿用偏约 3.41 m 的原足球场质心。坐标小数位便于重建，以上均无现场测量。
- **旧体块**。由总装负责人在 `horizon.py` 中跳过上述一个 `building` 和两个 `sports` 调用，保留占地遮罩，避免重叠立面、双重标线和树木穿场。田径场局部围界为 `x = ±50.70`、`y = ±89.70`。接入广场时一并避让 [grounds.plaza](grounds.py) 的铺装与灯列，东、西端局部 x 分别到 132.65、−146.17 m。
- **道路接缝**。将西侧步道 `300020028`、`300020044` 裁至围界，西门中心为局部 (−50.70, −56.29)、(−50.70, 55.01)。原轴线距直道铺面最近 1.419、1.827 m，均小于 3.97 m 道宽的一半，裁后均约 4.03 m。门柱净余 0.368、0.424 m。北侧 `300020039` 轴线距铺面 4.097 m。复核逻辑见 [survey](project.py)。

## 重建与看图

在仓库根目录执行。验收使用 Windows、主机 Python 3.12 和 Blender 5.3.0。可用 `BLENDER_BIN` 指定 Blender。主机的 Shapely 需要支持仓库 `model.paving` 调用的约束三角剖分。已装好依赖时跳过第一行。第一次恢复 CC0 输入需要联网。

```powershell
python -m pip install -r requirements.txt "shapely>=2.1,<3"
python studio.py env
python assets/fetch.py
python -B -m unittest discover -s contributions/sports -p test_sports.py -v
python -B contributions/sports/project.py asset
python -B contributions/sports/project.py link
python -B contributions/sports/project.py before
python -B contributions/sports/project.py after
python studio.py check .runtime/sports/asset.blend --kind asset
python studio.py check .runtime/sports/link.blend --kind asset
python studio.py check .runtime/sports/before.blend
python studio.py check .runtime/sports/after.blend
```

[project.py](project.py) 准备输入并调用 `studio.py build`。生成的工程位于 `.runtime/sports/`，不随 Git 分发。

| 工程 | 打开方式 |
| --- | --- |
| `asset.blend` | 已打包的独立模型。三组根集合，无相机、灯光对象或邻区布景。 |
| `link.blend` | 用仓库 [assemble.py](../../modules/assemble.py) 链接三组集合。移动时与 `asset.blend` 保持同目录。`load_zones` 可填写分区名称列表。 |
| `before.blend`、`after.blend` | 已打包的局部比对场景。打开默认为实体视图。第 1 帧日光，第 2 帧夕照。用小键盘 0 进出相机。场景属性中可切换 47 个机位。 |

2 号馆若要查看早期方案，可在 `asset` 或 `after` 构建命令末尾加 `--hall2 2015`。变更独立模型后重新执行 `link`。也可在大纲视图同步切换 `馆 14A`、`馆 14B` 的视口禁用与渲染禁用，始终只显示一组。

单帧示例使用 OptiX 渲染和 OptiX 降噪。先看环境和资源计划，设备不支持时按仓库说明改用 CPU。将 `after` 换为 `before` 可比较同一构图，换机位时保持其余参数一致。

```powershell
$shot = @(".runtime/sports/after.blend", "--camera", "中轴", "--frames", "1", "--width", "1920", "--height", "1080", "--samples", "64", "--device", "OPTIX", "--denoiser", "OPTIX")
python studio.py plan @shot
python studio.py render @shot
python studio.py verify @shot
```

总装前请在完整校园环境中复看光照、主馆两侧广场和田径场西门。此目录不改公共环境、全馆漫游或共享工程。
