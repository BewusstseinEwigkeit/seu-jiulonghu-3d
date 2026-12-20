# 照片、尺寸与取舍

实拍用来辨认形体、材质、设备和朝向。此目录只收录独立生成的几何、脚本、说明和本次 Blender 渲染。未分发实拍、论文、设计图、校徽或活动横幅，也没有把实拍作为立面、背景或室内贴图。

## 体育馆

| 依据 | 对照内容 | 落实方式与限度 |
| --- | --- | --- |
| 东南大学基建处 [建设回顾](https://jbjsc.seu.edu.cn/2014/0530/c7408a68705/page.psp)、[竣工概况](https://jbjsc.seu.edu.cn/2017/0406/c18724a202518/page.htm) | 东门内一主四副。主馆设 2,996 个固定席位和 1,480 个活动席位。施工图集中可见异形柱、马道、两侧入口、2 号馆端墙、活动看台及副馆内景 | 做出 4,476 张独立排椅，共用同一份网格。沿长边用橙色椅拼出 SEU，端台设黑场计分屏。分区、列数、通道宽度和配色排法按照片推定，未取得座号图 |
| 东南大学体育系 [体育馆正面](https://tyx.seu.edu.cn/2018/1225/c22928a255999/page.htm)、基建处建设回顾中的西广场及东广场 | 曲面折瓣、竖缝、玻璃间隙、入口挑檐、三组门、分段大阶、两条花池、红色庭灯、东广场旗座 | 各方向共享同一套实体。入口按每侧 2 × 17 级建模。檐口、灯柱、侧梯、花池宽度、两侧对称性及铺装分格由照片估计 |
| 潘杰、罗斌、郭正兴，[《东南大学九龙湖体育馆轮辐式张弦梁结构施工技术研究》](https://www.51wendang.com/doc/47fb6bebf14a99ff4d241800)，《施工技术》2012 年第 20 期，另参见[钢屋盖拉索施工方案摘要](https://ziliao.co188.com/p62885292.html) | 24 榀，投影跨度 88.0 × 76.8 m，矢高 3 m、垂度 5 m、上弦 4 道环向支撑 | 以椭圆近似四段圆弧，用分段弦杆、索、撑杆、内环和吊杆表达结构。受力体系和外包金属壳分别建模。杆件截面、节点、风口、采光顶与壳线为视觉复原，未经结构计算 |
| 土木在线 [设计方案预览](https://ziliao.co188.com/d56562217.html) | 东西与南北立面、层高关系、训练场地排布 | 只作比例参考。采用地面以上约 5.44 m 的主入口平台、约 12.53 m 的副馆女儿墙，最高中心帽约 29.24 m。落地外观优先对照竣工和后期照片 |
| 周琦工作室项目介绍中的[校园场地鸟瞰](https://lingganlb.com/index/index/detail.html?code=A7877664678073835627) | 主馆和四片翼楼相对尺寸、三片太阳能阵列、东面广场和环岛。照片中相邻的红色拱顶是游泳馆，未纳入资产 | 按可见方式在东北、西北、西南屋面布置阵列。组件数、倾角及屋面附件估算。相机 `航拍对照` 截取原视角中体育馆所在的画幅 |

### 航拍视角如何核对

[registration.py](registration.py) 列出原图（1700 × 1133 px）上的 22 个手取对应点及局部米制坐标。点位包括中心环、大阶四角、副馆屋角和环岛中心。设方形像素、主点在图心、无畸变，用针孔投影联合拟合焦距和相机位姿，采用 soft L1 损失，尺度 3 px。焦距估计约 1054.19 px。相机位于体育馆局部坐标 `(323.39, -11.07, 144.73)` m，出图时移动画幅取景，保留透视关系。

用 Blender 相机回投到原图坐标，22 点平面距离均方根为 **9.12 px**，最大 **21.30 px**，位于东南翼屋角。点位受树木遮挡、人工选点、原图透视和几何简化影响。这是同一组拟合点上的残差，无法换算成现场尺寸误差。运行 `python -B contributions/sports/registration.py` 可核算已存的拟合结果，构建预览时另行用 Blender 投影检查。

## 副馆

方位依据[带编号的体育馆地图及预约指南](https://www.sohu.com/a/660131222_121124733)，并用[招聘会入场说明](https://www.sohu.com/a/764298180_121124318)交叉核对东北侧 1 号馆。早期用途与数量取自校方 [2015 年副馆试运行通知](https://zwc.seu.edu.cn/2015/0517/c12638a124214/pagem.htm)。后期参考 2023 年预约指南、材料学院 [在 2 号馆举行的羽毛球比赛实拍](https://smse.seu.edu.cn/2023/1103/c2570a471143/page.htm)。楼层与材料还参考基建处上文的健美操馆、乒乓球馆、1 号及 2 号馆内景。

| 方位 | 有资料支持的用途 | 建模选择 |
| --- | --- | --- |
| 东北 1 号 | 木地板，篮、排球各一场 | 沿长轴前后布置，含篮架、排球网和标线 |
| 西北 2 号 | 2015 年有两块篮球全场。2023 年有入口侧篮球、里侧羽毛球的记录 | 默认展示后期配置。里侧按剩余净宽试排 4 块活动场垫，数量待现场确认。另存 2015 年两场配置，两个集合互斥显示 |
| 西南 3 号 | 9 块羽毛球场 | 复用 9 组带双打、单打线和网柱的场地 |
| 东南 4 号 | 一层 4 间训练室，二层 32 张乒乓球台 | 根据健美操室照片试配木色面层、镜墙和把杆，二层采用红色运动面层。2015 年通知将 4 号馆概括为硅 PU，照片不能确定每间房的现有饰面。房间分隔、球台排法和设备均为估计 |

这是一份跨年份参考的可编辑复原。更衣、办公、机电管线、消防疏散设计及随活动更换的器材没有按竣工图复原。座椅和篮架为静态安装状态。

## 梅园田径场

- [体育系资料第 6 页](https://tyx.seu.edu.cn/_upload/article/files/5c/f7/8b57f7df410284e694f0d47ef27a/037fa2c9-5e75-4ba3-be28-b0b72189888d.pdf#page=6)、[交通学院运动会记录](https://tc.seu.edu.cn/2019/1210/c944a299207/page.htm)、[能源与环境学院梅园军训照片](https://power.seu.edu.cn/2023/0905/c9536a463612/page.htm)和[法学院活动记录](https://law.seu.edu.cn/2024/0906/c9270a502272/page.htm)用于核对位置、红色跑道、绿色场边、围网及边场设施。遮雨棚数量、大小、轴线及出入口按场地与道路推定。
- 按 [World Athletics 400 m 标准场标线图](https://worldathletics.org/download/download?filename=596848ce-6afe-4f00-8eb0-62a019ee215e.pdf&urlslug=Track+and+Field+Facilities+Manual+2019+Edition++-+Marquage+Plan+400m+Standard+Track#page=1) 建立 36.50 m 内沿半径、84.39 m 直道和 8 × 1.22 m 分道，第一道距突沿 0.30 m，其余道距分道线外缘 0.20 m。用表列前伸数布置 200、400 m 起点，补 100、110 m 直道起点、4 × 100 m 交接区与 400 m 栏位。并未复原所有田赛或径赛项目。
- 按 [IFAB 场地规则](https://theifab.com/laws/2025-26/the-field-of-play/) 在允许范围选用 105 × 68 m 的场地，球门净空 7.32 × 2.44 m。室内器材和划线还参考 [FIBA](https://assets.fiba.basketball/image/upload/documents-corporate-fiba-official-rules-2024-v10a.pdf#page=6)、[FIVB](https://www.fivb.com/wp-content/uploads/2025/01/FIVB-Volleyball_Rules2025_2028-EN-v05.pdf#page=14)、[Badminton England](https://www.badmintonengland.co.uk/wp-content/uploads/2020/PDFs/return-to-play/club-guidance-support/be_outdoor_badminton_guide_v2.pdf#page=2)、[ITTF](https://db.ittf.com/sites/default/files/public/2026-02/2026_Statutes_v1_consolidated_clean.pdf#page=39)。以上为建模选用的标准尺寸，校内场地未实测，不能据此判定比赛认证。

## 素材和授权

- 坐标与周边道路、楼群依据仓库 [校园远景](../../assets/校园远景.json) 和 [九龙湖场地](../../assets/九龙湖场地.json)，© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL 1.0。预览内远山、树种、植栽密度、地面和天气仅供光影检查。
- [仓库 CC0 清单](../../assets/CC0.json)和[作者索引](../../assets/README.md)给出来源及校验值。石材与混凝土取自 Charlotte Baglioni、Rob Tuytel、Dario Barresi 的作品。预览另用 Alexander Scholten 的 Derelict Airfield 01、Greg Zaal 的 Kloppenheim 06 与 Rico Cilliers 的 Tree Small 02，按 [Poly Haven CC0](https://polyhaven.com/license) 使用。其他表面由程序和节点生成。
- 外部照片、地图示意和设计资料的权利由原权利人保留。此处仅给链接与依据。程序不抓取这些资料，离线打开成品无须连接资料网站。
