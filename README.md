# 伽尔撒 · 众城之君主

**《莫莱希尔传说》皇都三维游览  ·  V13**　｜　Python · OpenGL · GLSL　｜　3840 × 1920 · 30 fps · 03:00

![伽尔撒全景，圣赐之庭、城门和山上的尼安特宫](人设图/新版油画_第一轮/Garthra-v13-全景-候选.jpg)

> “伽尔撒，它是众城之君主，是遍被恩典之所，众选民渴望之都……”
>
> ——《风暴骑士物语》

从云间长城出发，沿高架水渠飞过圣赐之庭的牧场，穿过画满圣像的城墙。沿开满鲜花的街道一路上山，越过皇帝胜利竞技场，抵达尼安特宫。最后，镜头绕过蓝金穹顶，合唱唱出《Amen》的尾声。

| 下城街市 · 01:10 | 尼安特宫 · 02:29 |
| --- | --- |
| ![下城街市](人设图/新版油画_第一轮/Garthra-v13-街市-候选.jpg) | ![尼安特宫](人设图/新版油画_第一轮/Garthra-v13-皇宫-候选.jpg) |

三张剧照均取自 V13 正片。本仓库提供程序化建模、原始模型与材质、运镜与着色器、配乐工程、字幕和视频合成程序。下载整个仓库即可从原始素材生成影片。大型中间文件和 MP4 由本机生成。

## 从零开始

在 Windows 64 位上安装 Python 3.10、FFmpeg 和显卡驱动。渲染需要 OpenGL 4.5 和支持 H.264 NVENC 的 NVIDIA 显卡。请使用带 `h264_nvenc` 的 FFmpeg，并将其加入 PATH。原版使用 Python 3.10.7、FFmpeg 5.1.2 和 RTX 4090。建议预留至少 10 GB 可用空间。

可以用 GitHub 的 **Code → Download ZIP** 下载并解压，或通过 Git 克隆。保留中文目录和文件名，在 `garthra.py` 所在的目录打开 PowerShell。以下命令使用虚拟环境，无需激活。

### 1　安装依赖，生成城市与《晓光颂》

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ffmpeg -hide_banner -encoders | Select-String h264_nvenc
.\.venv\Scripts\python.exe garthra.py scene
.\.venv\Scripts\python.exe garthra.py music
```

V13 沿用 V12 的场景几何与配乐，最终的光影、相机与材质调整在 [V13 渲染器](src/render.py) 里实现。因此生成文件保留了 v12 文件名。八段唱词提示沿用 V10。

### 2　先看三秒钟的皇宫

```powershell
.\.venv\Scripts\python.exe garthra.py preview --start 148 --seconds 3 --scene build/scene/Garthra-v12-projection.npz --audio build/music/Garthra-v12-noon.wav --out build/palace-test.mp4
```

打开 `build/palace-test.mp4`。起点和长度均以秒为单位。试试从第 18 秒俯瞰河谷，或从第 70 秒穿过市集。截取镜头时，时域抗锯齿会重新积累历史帧，开头可能与连续渲染略有差别。

### 3　渲染完整的 5,400 帧，合成音乐与可选字幕

```powershell
.\.venv\Scripts\python.exe garthra.py render --scene build/scene/Garthra-v12-projection.npz --out build/picture.mp4
.\.venv\Scripts\python.exe garthra.py mux --video build/picture.mp4 --audio build/music/Garthra-v12-noon.wav --out build/Garthra-V13.mp4
```

成片保存在 **`build/Garthra-V13.mp4`**。在播放器中开启字幕，可以看到拉丁文和中文唱词。只需更换配乐时，重复最后一条命令并换一个输出文件名即可。

**请保留命令里的 `--scene` 和 `--video` 参数。** 入口默认查找原制作目录下的预生成快照和无声影片，源码版从 `build` 读取本次生成的文件。FFmpeg 遇到已有输出会停止，请改用新的 `--out` 文件名。再次执行 `scene` 或 `music` 会重建相应的中间文件。只想看画面时可跳过 `music`，去掉预览和合成命令的 `--audio` 参数即可使用随附的 FLAC。

## 工程导览

| 要调整的内容 | 入口 |
| --- | --- |
| 建筑、地形、城墙、水桥、竞技场、瀑布和宫阶 | [src/scene](src/scene) 中的 01 至 08，各阶段按序生成 |
| 飞鸟、穹顶、雕像、树木和饰件 | [部件生成程序](src/scene) 中的 00 系列与 [GLB 模型](scene/components) |
| 城市材质、壁画与帝国纹章 | [纹理和参考图](人设图/新版油画_第一轮) · [纹章](人设图/纹章设计) |
| 镜头、阳光、玻璃倒影和后期 | [src/render.py](src/render.py) 中的 `route(t)`、`render(t)` 和 GLSL 着色器 |
| 合唱剪辑、混响与交响编配 | [src/music](src/music) · [合唱录音](audio/choir) · [器乐采样](audio/samples) |
| 配乐、唱词、音画合成 | [release](release) · [src/mux.py](src/mux.py) |

## 重建校验

在原制作环境从本仓库的输入重建后，以下两个文件与 V13 使用的原文件逐字节一致。可用 PowerShell 的 `Get-FileHash` 对照 SHA-256。

| 文件 | SHA-256 |
| --- | --- |
| `build/scene/Garthra-v12-projection.npz` | `E75F776078E823C42BF64E80EB81793F3465F741BCFF5E89DC9402B767DC7A0D` |
| `build/music/Garthra-v12-noon.wav` | `76A01A5AE31506C79EF12746FCC650D6C190552A2918F3926A55DD74025D4ACB` |

本次试渲染覆盖 02:28 至 02:31，共 90 帧，另测了音轨与字幕封装。不同平台、驱动与编码器版本可能产生不同的输出。

## 素材与署名

《晓光颂》（Aurora）使用 The Tudor Consort 演唱的三段录音，按 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) 授权。录音经节选、局部降噪、调音调速、混响处理，与本片的管弦乐编配及画面同步。曲名、原始录音链接、编配说明及可复制的署名见[录音与署名](release/伽尔撒-晓光颂-v12-录音与署名候选.txt)。转发或改编请保留相应署名。

- 器乐采样来自 [VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE)，Versilian Studios / Sam Gossner、Ivy Audio / Simon Dalzell，CC0。
- 雕像马匹来自 Mint 的 [Arabian Horse](https://mint.gg/free-3d-models/arabian-horse) 与 [Friesian Horse](https://mint.gg/free-3d-models/friesian-horse)。另附 Innerscene Corp 的马匹模型，授权声明内嵌于 GLB。
- 岩壁与石材来自 Poly Haven 的 [Rock Face 03](https://polyhaven.com/a/rock_face_03) 与 [Marble 01](https://polyhaven.com/a/marble_01)。

第三方素材按各自许可使用。上述许可仅适用于相应的第三方素材。
