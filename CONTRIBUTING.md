# 多人制作

在 Issues 留言认领一项，注明区域和文件。公开阶段可 Fork 后在自己的仓库建分支，受邀成员可在主仓库建分支。分支命名如 area/teaching-east。基于最新 main 提 PR，合并由总装负责人完成。准备转私有前请先提交改动并告知负责人 GitHub 用户名。

## 并行边界

- 主创负责图书馆、全局灯光、总装、viewer、共享材质与发布。校园环境入口是 modules/campus/horizon.py，统一由主创接线。
- 每个任务独占 contributions/区域英文名/。提交独立 Python 模块或单体 blend、参考来源、坐标说明和小样。不要覆盖 scenes、preview 或其他人的资产。共享接口变更单独提案。
- 以 modules/campus/model.py 和 assets/校园远景.json 为准，米制、Z 向上。附建筑轮廓 ID、锚点 XYZ、旋转和地面高程。核对两个相邻地标，列明集成时要替换的旧体块。实测与估计分开标明。
- 先完成一个有辨识度的样板。对照实景检查比例、窗洞、檐口、基座、门厅与材质。植被避免整排复制，观察树影和背光透叶。提供自然日光和夕照效果，人物暂隐藏。模型应能从背面和近处查看。
- 只提交有权分享的素材，附来源和许可。大文件用 Git LFS。PR 附同机位改前改后、近景、绕看结果、三角面数、纹理大小和加载开销。检查穿插、地面悬浮、缺贴图与光影。禁止提交缓存、密钥和本机配置。

## 检查

按 AGENTS.md 先跑 python studio.py env。基础依赖见 requirements.txt。全馆脚本还使用 numpy、shapely 2、opencv-python，网页打包使用 viewer 下的 three、esbuild，浏览器测试使用 Playwright。重建原料用 python library.py assets --fetch 按清单获取。原始下载缓存不随库分发。

运行 python -B -m unittest discover -s tests -p test_library.py。初始快照已知两项失败，玻璃实际 8 片而测试预期 6 片，光照缓存 1920/120 与目标 2112/128 不一致。缺少植物源时另有一项跳过。请记录新增失败，勿降低断言。总装前还需复查完整工作流。
