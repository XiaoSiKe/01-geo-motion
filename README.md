<h1 align="center">🌐 零一地理推理动态</h1>

<p align="center">从山脊、道路、建筑和光影中读出空间关系，用三维镜头呈现地理逻辑推理。</p>

<p align="center"><a href="#风的坐标">风的坐标</a>　·　<a href="#山脊线">山脊线</a>　·　<a href="#安装">安装</a>　·　<a href="#直接调用">直接调用</a></p>

<p align="center"><img src="docs/globe.jpg" width="100%" alt="《风的坐标》中的三维地球，金色点位标出风机分布，沿海岸缩小搜索范围。"></p>

## 风的坐标

只看远处的风机，十条视线交在海里。用浮桥和桥墩校正机位后，再让太阳沿轨迹移动，看四道斜影何时与照片吻合。

<p align="center">
  <img src="docs/bay.jpg" width="49%" alt="海湾三维模型中，十台风机的视线汇到海上的初始机位。">
  <img src="docs/sunpath.jpg" width="49%" alt="全年太阳轨迹围绕弯桥展开，四道桥墩斜影随光照方向变化。">
</p>

<p align="center"><sub>沿风机视线反推机位　·　用桥墩上的斜影推算拍摄时段</sub></p>

## 山脊线

从照片里的山口展开高程三角网。镜头沿山坡拉升，等高线逐层浮起，再俯冲回原机位，核对峰谷和弯道的位置。

<p align="center">
  <img src="docs/mesh.jpg" width="49%" alt="《山脊线》中的高程三角网，坡面上标出距离、坡度和视线。">
  <img src="docs/contours.jpg" width="49%" alt="等高线从山体分层升起，标出山脊走向与地形高差。">
</p>

<p align="center"><sub>构建高程三角网　·　分层提取等高线</sub></p>

> [!IMPORTANT]
> 单张照片可以展示空间关系。要量出高度、距离或拍摄时段，还需相应的高程、尺度或光照数据。复原镜头时，把模型投回原图，用未参与拟合的地标核验。

## 安装

将 [01-geo-motion](skills/01-geo-motion) 整个目录放入客户端的技能目录。打开新会话，输入 `$01-geo-motion` 或「零一地理推理动态」。

<details>
<summary>在 macOS 或 Linux 上安装到 Codex</summary>

在准备长期保留仓库的位置运行。以下命令会保留已有的同名入口。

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

</details>

## 直接调用

```text
用 $01-geo-motion 把这张山村照片和高程数据做成三维推理短片。
从山口展开地形，沿山脊拉升，再俯冲回原机位。
用峰谷判断朝向，留出弯道和房屋做独立复核。
```

```text
用零一地理推理动态重做第 12 到 26 秒的日影分析。
保留原音乐和其他镜头，让太阳沿轨迹移动，实时显示影尖偏差。
```

<details>
<summary>运行地形示例与测试</summary>

在仓库根目录运行。合成山地示例和基础测试需要 Python 3.9 或更新版本。

```bash
python3 skills/01-geo-motion/scripts/terrain.py ridge-demo --demo
python3 -m unittest discover -s tests -v
```

新建的 `ridge-demo` 目录包含带 UV 的三角网、分层等高线、视点天际线和模型参数。示例使用合成地形，作品中的贴图、相机标定和运镜需结合实际素材制作。

[地形工具](skills/01-geo-motion/scripts/terrain.py) 支持 CSV、NumPy 数组和北向上、以米为投影单位的 GeoTIFF。[几何与节拍工具](skills/01-geo-motion/scripts/motion.py) 用于相机投影、遮挡检验和拍点换帧。

</details>

[Skill 入口](skills/01-geo-motion/SKILL.md)　·　[地形建模与俯冲](skills/01-geo-motion/references/terrain.md)　·　[场景与证据](skills/01-geo-motion/references/scenes.md)　·　[制作与核验](skills/01-geo-motion/references/production.md)

---

<sub>画面摘自零一扬《风的坐标》《山脊线》。地球与风机数据来自 NASA Blue Marble、Natural Earth 和 Global Renewables Watch。高程数据来自 Copernicus GLO-30。</sub>

<sub>Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA. All rights reserved.</sub>
