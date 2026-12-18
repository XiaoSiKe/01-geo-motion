<h1 align="center">🌐 零一地理推理动态</h1>

<p align="center">从山脊、道路、建筑和光影中读出空间关系，用三维模型呈现地理逻辑推理。</p>

<p align="center"><a href="#地形建模">地形建模</a> · <a href="#安装">安装</a> · <a href="#直接调用">直接调用</a> · <a href="#运行示例">运行示例</a></p>

<p align="center"><img src="docs/contours.jpg" width="100%" alt="山脊线建模画面，等高线沿山体分层升起，坡度与斜距标在对应的地形位置。"></p>

> [!IMPORTANT]
> 用同一机位把模型投回原图，检查峰谷、道路和地标能否同时吻合。只有照片时可以演示空间关系，精确的高程与距离需要实测数据支持。

## 地形建模

从照片中的一个山口出发，沿视线展开高程三角网。镜头掠过山坡，等高线逐层升起，勾出山脊和谷底。拉升看清区域地貌，再俯冲回原来的视角，检查弯道与山峰的相对位置。

<p align="center">
  <img src="docs/mesh.jpg" width="49%" alt="沿山坡展开的高程三角网与金色视线">
  <img src="docs/relief.jpg" width="49%" alt="等高线贴回山体表面，显示坡度与高程">
</p>

<p align="center">高程三角网　·　坡度与遮挡　·　地形表面合成</p>

<p align="center"><img src="docs/regional.jpg" width="100%" alt="从局部山体拉升到区域地形，沿视线连接不同地点"></p>

<p align="center">《山脊线》建模画面 · 零一扬 · 高程数据 Copernicus GLO-30</p>

同样的方法可以用来回答其他地理问题。

| 想知道什么 | 在场景里怎样验证 |
| --- | --- |
| 从哪条街能看见塔顶？ | 从镜头向塔顶投射视线，找到第一处遮挡，再沿街移动机位。 |
| 拍摄者走过哪段山路？ | 沿道路依次预测山口、弯道和建筑出现的顺序，用岔路后的地标复核。 |
| 拍摄时太阳在哪一侧？ | 让平行光投向同一个受影面，比对影尖方向、长度与时间范围。 |
| 岸线为什么会移动？ | 把不同水位的岸线贴回坡面，固定观察角度，比较裸露滩面的宽度。 |

[Skill 入口](skills/01-geo-motion/SKILL.md) · [地形建模与俯冲](skills/01-geo-motion/references/terrain.md) · [场景与证据](skills/01-geo-motion/references/scenes.md) · [制作与核验](skills/01-geo-motion/references/production.md)

## 安装

在 macOS 或 Linux 上，把仓库克隆到准备长期保留的位置。以下命令为当前用户创建 Codex 技能入口。

```bash
git clone https://github.com/XiaoSiKe/01-geo-motion.git
cd 01-geo-motion
dest="${CODEX_HOME:-$HOME/.codex}/skills/01-geo-motion"
mkdir -p "$(dirname "$dest")"
if [ ! -e "$dest" ] && [ ! -L "$dest" ]; then
  ln -s "$PWD/skills/01-geo-motion" "$dest"
else
  echo "已有同名入口，保留原安装"
fi
```

也可以把 [skills/01-geo-motion](skills/01-geo-motion) 整个目录复制到兼容客户端的技能目录。在新会话中输入 `$01-geo-motion` 或「零一地理推理动态」。

## 直接调用

```text
用 $01-geo-motion，把这张山村照片和高程数据做成三维推理短片。
从山口展开地形，沿山脊拉升，再俯冲回原机位。
用山脊轮廓判断朝向，留出画面里的弯道和房屋做独立复核。
```

```text
用零一地理推理动态，重做这支片子里 12 到 26 秒的日影分析。
保留原音乐和其他镜头，让太阳沿轨迹移动，实时显示影尖偏差。
```

## 运行示例

在仓库根目录运行。合成山地示例和基础测试只需要 Python 3.9 或更新版本。

```bash
python3 skills/01-geo-motion/scripts/terrain.py ridge-demo --demo
python3 -m unittest discover -s tests -v
```

打开新生成的 `ridge-demo` 目录，即可取得带 UV 的地形网格、按高程分组的等高线、视点天际线和模型参数。可将两个 OBJ 文件导入支持线元素的三维工具，保持原点与缩放一致。

[地形工具](skills/01-geo-motion/scripts/terrain.py) 还支持 CSV、NumPy 数组和投影坐标为米的北向上 GeoTIFF。输入要求和依赖见[地形指南](skills/01-geo-motion/references/terrain.md)。[几何与节拍工具](skills/01-geo-motion/scripts/motion.py) 可计算相机投影、视线遮挡和音乐拍点所在帧。

示例使用合成山地。上方静帧来自独立制作的《山脊线》，完整画面还涉及相机标定、材质、运镜与渲染。

<sub>高程数据署名 · Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA. All rights reserved.</sub>
