<h1 align="center">🌐 零一地理推理动态</h1>

<p align="center">把地理线索拍成连续的三维镜头，让观众看见每个候选为什么留下或出局。</p>

<p align="center"><a href="#安装">安装</a> · <a href="#直接调用">直接调用</a> · <a href="#镜头怎么走">镜头怎么走</a> · <a href="#运行示例">运行示例</a></p>

<p align="center"><img src="docs/sightlines.gif" width="768" alt="合成街区中，四个机位向塔顶投射视线。三条被建筑拦截，只有 C 能看见塔顶。"></p>

<p align="center">合成街区示例 · A、B、D 的视线止于建筑，C 能看到塔顶 T。</p>

> [!IMPORTANT]
> 这是给 Codex 等智能体使用的 Skill。它提供分镜方法、建模和核验步骤，以及可运行的几何示例。真实项目需要相应的数据与渲染环境。只有一张照片时，无法保证推断出唯一地点或准确时间。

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

**城市机位复原**

```text
用 $01-geo-motion 把这张街景和三处候选机位做成 35 秒视频。
镜头沿街推进，在楼体模型里检查塔顶是否可见。保留最后一张路口照片做独立复核。
```

**山地路线筛选**

```text
用零一地理推理动态，把这条轨迹和沿途照片做成短片。
从山口进入高程模型，沿两条岔路同时预测峰谷出现顺序，再回到原图核对。
如果两条路线都说得通，就把分歧留在画面里。
```

**只改已有视频的一段**

```text
用 $01-geo-motion 重做 12 到 26 秒的日影筛选。
保留音乐和其他镜头，让太阳绕过广场，候选时段随影尖偏差逐个退出。
到下一次重拍再揭晓时间范围。
```

## 镜头怎么走

| 线索 | 直接在场景里检验 |
| --- | --- |
| 街道与建筑 | 从照片里的塔尖出发，跟着视线找到第一处遮挡，再沿街移动机位。 |
| 山脊与路线 | 沿视线剖开地形，把预测轮廓叠回照片，用岔路之后的地标检验。 |
| 水位与天气 | 把候选水线铺到坡面上，沿同一方位升到观测层，比较不同时次的亮度。 |
| 日影与年代 | 用太阳方向驱动投影，用可核实的结构变化约束时间范围。 |

筛选由证据驱动。候选在原位退场，镜头跟随留下的线索推进。旁白、时长、画幅、配色、音乐与揭晓顺序由每个项目决定。

阅读 [Skill 入口](skills/01-geo-motion/SKILL.md)、[场景与证据](skills/01-geo-motion/references/scenes.md) 和 [制作与核验](skills/01-geo-motion/references/production.md)。

## 运行示例

从仓库根目录运行。拍点换算和几何计算只用 Python 3.9+ 标准库。

```bash
python3 skills/01-geo-motion/scripts/motion.py --fps 30 --bpm 120 --first 0.25 --beats 0 4 12 20
python3 -m unittest discover -s tests -v
```

使用实测重拍时，可将 `--bpm`、`--first` 和 `--beats` 换成 `--seconds 0.19 1.66 3.07`。帧号从 0 开始。

如需生成上方的动态示例，在隔离环境安装 Pillow。输出文件需使用新名称。

```bash
python3 -m venv .venv
.venv/bin/python -m pip install "Pillow>=10.1"
.venv/bin/python skills/01-geo-motion/scripts/preview.py city.gif
```

可在 [preview.py](skills/01-geo-motion/scripts/preview.py) 中调整机位、目标点和建筑包围盒。重新运行后，遮挡对象、相交距离和剩余数量会随几何关系改变。
