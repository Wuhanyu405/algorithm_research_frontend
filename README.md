# A046 组语音水印项目

## Windows 正式工程（第七阶段 7.0.0）

本组仓库：https://github.com/Wuhanyu405/algorithm_research_frontend

- 稳定分支：`main`
- 成员 A：`feature/discretewm-model-A`（本次未修改）
- 成员 B：`feature/baseline-system-B`

在仓库根目录双击 `start_demo_local.bat`，或从终端运行 `start_backend.bat`、`start_frontend.bat`，分别打开两个窗口；测试运行 `run_tests.bat`。后端 http://127.0.0.1:8000/healthz ，前端 http://127.0.0.1:5173 。PyCharm 打开本仓库目录，解释器选择仓库外的 `<项目虚拟环境>\Scripts\python.exe`。

脚本默认使用仓库相邻的 `A046_DiscreteWM.venv`；也可以设置 `A046_PYTHON` 指定解释器。前端使用 Node 22 LTS、pnpm 10.12.4 和原有 pnpm-lock.yaml；不生成 package-lock.json。首次安装基础 Python 依赖：`"<项目虚拟环境>\Scripts\python.exe" -m pip install -r algorithms/group_a046_discretewm/requirements.txt`。前端首次安装：`corepack pnpm@10.12.4 install --frozen-lockfile`。

原始数据仅保存在本地 data/（Git 忽略），公开仓库保留少量 public/samples 真人演示、来源许可及实验汇总。要重现实验数据，参见 prepare_libritts.py 和 prepare_official_libritts.py；文档中 data/ 和大型 CSV 的链接指向本地实验文件，未随 Git 提交。阶段包原样保存在仓库外 archives/ 和 staging-stage3/。

默认稳定演示采用成员 B 的 DCT-QIM 基线。原论文完整方法、研究用 VQ-STFT、公开 WavMark 对照、成员 A 的 DiscreteWM Lite 是不同实现；未提供成员 A 模块/权重时服务返回 503，禁止将基线结果冒充模型推理。第四阶段离线研究新增 DCT-QIM 粗细/致密同步搜索、TinySpectralVQ 原理模型和部署预检，网页默认使用稳定基线，并可选择有耗时报告的同步恢复研究模式。成员 A 已交付正式 Stage2 训练权重，独立本地神经环境可运行严格回读与研究诊断；实际恢复率取决于真实解码，Stage1 两步权重保留为历史工程证据。


本组研究 DiscreteWM，即 Ji 等人发表于 AAAI 2025 的 [Speech Watermarking with Discrete Intermediate Representations](https://ojs.aaai.org/index.php/AAAI/article/view/34600)。论文把语音映射为量化 Token 后编码水印。成员 B 的阶段交付采用 DCT 频带能量比的量化索引调制（QIM），提供独立可运行的 CPU 基线、实验和课程前端接入。成员 A 负责轻量神经网络模型与训练。第二阶段增加了统一文件接口、落盘校验、真人语料批量实验、质量指标和独立绘图。

| 项目 | 当前内容 |
| --- | --- |
| 组号 | A046 |
| 方法 ID | `group_a046_discretewm` |
| 成员 A | DiscreteWM 轻量网络、训练与模型推理 |
| 成员 B | CPU 基线、实验、统一前端、仓库整合与云部署 |
| 运行环境 | Windows Python 3.13.9、Node.js 22.24.0 LTS；具体依赖见 requirements-windows-lock.txt |
| 课程上游 | [统一前端](https://github.com/lym-lab/algorithm_research_frontend) |
| 当前仓库状态 | 第七阶段 7.0.0，成员 B 分支 |

## 第七阶段入口

- A 论文近似复现模型采用固定源码提交 3acd44666656dcbb31a2a67f042bea5dbe8c8d29 与独立交接 Stage2 checkpoint（5000步，SHA256 df42f51be7ccbcb67aa6ea80b9ae86dae6d609f399e54bf34d9adee0649e6129）。权重由成员 A 交付，放在 Git 外；正式恢复率以实际报告为准。默认 CPU 基线、B 同步研究、Stage2 严格回读与研究诊断彼此明确标注。参见 [Stage7 模型及云端说明](docs/stage7/DEPLOY.md)。

## 第六阶段入口

- [模型联调及 Linux 发布](docs/stage6/MODEL_AND_DEPLOY.md)。默认稳定基线，A 的 Stage1 仅用于工程联调；正式评估检查 Stage2 和已训练操纵器。
- Work 第五阶段评估配置位于 algorithms/group_a046_discretewm/configs，保留不匹配的真实失败、独立组别与校验机制。

## 第四阶段入口

- [第四阶段说明](STAGE4_README.md)、[同步及学习研究结果](docs/stage4/REPORT_MATERIALS.md)、[成员 A 接入](docs/stage4/MEMBER_A_HANDOFF.md)、[Linux 部署](docs/stage4/DEPLOYMENT.md)、[Windows 独立实测](docs/stage4/WINDOWS_VALIDATION.md)。
- 新克隆 Windows 环境：`python -m venv .venv`，`.venv\Scripts\python.exe -m pip install -r algorithms/group_a046_discretewm/requirements.txt`，`corepack pnpm@10.12.4 install --frozen-lockfile`。运行两个 bat 或 `run_tests.bat`。也支持设置 `A046_PYTHON` 为外部独立解释器绝对路径。FFmpeg、Node 22 LTS、Git 应可从 PATH 调用。
- 语料使用 [Stage 3 数据来源/清单](docs/stage3/data-provenance/README.md)。对照研究需要 OpenSLR LibriTTS 和可选官方 WavMark 权重，组内 ZIP 和研究权重另行交接。将训练/验证 ZIP 分别解压至工作目录，按其 manifest.csv 的相对路径使用。完整训练数据、研究权重、构建归档与逐条大 CSV 不进入公开提交。公开统计来自 Work 阶段四交付，独立 Windows 复测见下文。
- `stage4.sync_qim` 的 `fixed/search/select/dense_fallback` 为研究入口，8/32 位且输入 24 kHz 单声道。致密扫描仍需独立误报校准。`research.learned_discrete` 的模型固定 8 位、0.64 秒，属于 B 的原理实验；成员 A 接口仍为 `discretewm_lite.api`，源码可独立预检，等待正式权重验收。

## 第三阶段快速入口

- [项目状态](PROJECT_STATUS.md) · [论文对齐矩阵](PAPER_REPRODUCTION_MATRIX.md)
- [成员 A 语料和实验入口](docs/stage3/MEMBER_A_HANDOFF.md) · [第三阶段实测](docs/stage3/EXPERIMENT_RESULTS.md)
- [Linux 与华为云部署说明](docs/stage3/DEPLOYMENT.md) · [一秒容量图](docs/stage3/figures/capacity_overview.png)

本包保留课程 Fork 的目录结构。成员 B 的 Python 工程、资料清单、实际输出和阶段历史随包交付。React 页面使用已核对的课程上游，不需要等待本组 Fork 才能运行本地 Flask。测试基于上游固定提交 bc0f3995608f42b1b225e087f8062287e32376b7。网页「嵌入并测试失真」可试听输入、含水印与失真后的三个 WAV，报告包含实际候选、未知位和包校验结果。

新增官方录音本体由下载脚本获取，阶段二的 60 段和第三阶段对照示例 WAV 随包保留。在 `algorithms/group_a046_discretewm` 下运行。

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m experiments.run --config configs/paper_protocol.json --out paper_protocol.csv
python -m experiments.summarize --out summary paper_protocol.csv
```

如需实测 PESQ 与绘图，另装 `requirements-pesq.txt` 与 `requirements-plot.txt`。未准备官方测试语料时，先按成员 A 文档生成数据，再执行正式配置。

## 第二阶段交接

- [阶段进度与实际结果](docs/A046_progress_stage2.md)
- [Python 接口与成员 A 联调表](docs/stage2/interface.md)
- [LibriTTS 语料清单与校验值](docs/stage3/data-provenance/README.md) · [来源及许可](docs/libritts-attribution.md)
- [真人语料逐条实验](docs/stage2/libritts_metrics.csv) · [失败明细](docs/stage2/libritts_failures.csv) · [第一阶段回归](docs/stage2/regression_stage1_028.csv)
- [波形、频谱与比特图](docs/stage2/comparison.png) · [比特对照 CSV](docs/stage2/comparison.bits.csv)

## 使用方法

Windows 用户先读 [零基础运行说明](docs/WINDOWS_QUICKSTART.md)。在仓库根目录分别运行 `start_backend.bat` 和 `start_frontend.bat`，保持这两个终端打开。已有后台服务时直接访问网页，无需重复启动。

打开 http://127.0.0.1:5173/#/methods/group_a046_discretewm ，点「用样例试一试」→「开始处理」。默认水印 `10100101`；32 位示例 `00000000101001011111000011000011`。含水印 WAV 下载后，切换「提取已有水印」、重新选择下载的文件、匹配水印长度和步长后运行。支持 24 kHz、单声道、PCM16 WAV，最多 90 秒与 5 MiB；建议使用至少 3 秒清晰真人语音。过短或安静音频可能没有足够载体。

结果中的 `valid` 和 `verified_watermark` 表示载荷校验状态；未知位用 `?`。噪声、MP3 和裁剪实验可能失败，页面和 JSON 会如实说明，详见 [Windows 实测](docs/WINDOWS_VALIDATION.md)。

已有音频可用 FFmpeg 转换：

```bash
ffmpeg -i my_audio.m4a -ac 1 -ar 24000 -c:a pcm_s16le input.wav
```

Linux 环境启动与可选容器配置见 [部署说明](docs/stage3/DEPLOYMENT.md)；本次未执行云部署。

| 参数 | 用途 |
| --- | --- |
| `operation` | 嵌入并校验、提取已有水印或嵌入并测试失真。 |
| `watermark` / `bit_length` | 嵌入时输入 8 或 32 位二进制串。提取时选择相同长度。 |
| `strength` | 量化步长 0.20–0.85，默认 0.28。提取时应与嵌入一致。 |
| `attack` | 失真分析使用的条件，例如白噪声、64 kbps MP3 或裁剪。 |

嵌入生成含水印 WAV 和 JSON。提取只生成 JSON。失真分析另有原始、失真后 WAV 和恢复指标。

## 离线命令与 Python 接口

以下命令在 `algorithms/group_a046_discretewm` 下执行。Windows 或未激活虚拟环境时，用已安装依赖的 Python 路径替换 `python`。

```bash
python -m watermark embed ../../public/samples/group_a046_discretewm/input.wav marked.wav 10100101
python -m watermark extract marked.wav --bit-length 8
python -m unittest discover -s tests -v
```

Python 项目从 `watermark` 导入 `embed(input_path, output_path, watermark, *, seed=42, position_mode="fixed", checkpoint_path=None)` 和 `extract(input_path, bit_length, *, seed=42, position_mode="fixed", checkpoint_path=None)`。基线支持 8、32 位载荷，用原有的确定性重复位置，报告用 `seed_applied=false` 表明种子对基线无影响。独立存在性检测字段为 `null`。需要在 Python 配置量化步长时使用 `WatermarkPipeline(strength=0.28)`，直接调用 `watermark.baseline` 也保留第一阶段的 `strength` 入口。CLI 和 Flask 的 `strength` 参数沿用原方式。选择 `WatermarkPipeline("discretewm_lite")` 需要成员 A 的模块及权重。具体字段、异常和联调状态见接口文档。

## 第二阶段复现

以下命令在 `algorithms/group_a046_discretewm` 下执行，Windows PowerShell 和 Linux 均可逐行运行。安装基础依赖即可使用 CLI、Flask 和批处理。MP3 条件和非标准 WAV 转换需要 PATH 中的 FFmpeg，MP3 需要支持 libmp3lame。

```bash
python -m pip install -r requirements.txt
python evaluate.py --manifest ../../data/libritts/manifest.csv --csv my_metrics.csv
python evaluate.py --manifest ../../data/libritts/manifest.csv --split test --conditions clean unmarked_control --csv my_test_metrics.csv
python prepare_libritts.py --output my_libritts
```

包内带有本轮使用的录音与清单，可离线复现实验。按组内交接约定，合并 Fork 时请将语料 WAV 保留在本地。重新获取时，脚本从 OpenSLR 的 `dev-clean` 归档读取达到配额所需的前缀。可用 `--archive path/to/dev-clean.tar.gz` 处理已下载的归档。按说话人分组作 train、val、test 划分，清单保存相对路径、说话人、划分、归档成员及 SHA-256。本阶段没有训练，`--split test` 可单独复跑保留集。CSV 中每条计划试验均有记录，运行异常保留失败阶段及错误信息，能解码但未恢复有效载荷的样本保留候选位与校验诊断。

```bash
python -m pip install -r requirements-plot.txt
python -m pip install -r requirements-pesq.txt
python evaluate.py --manifest ../../data/libritts/manifest.csv --pesq --csv my_metrics_pesq.csv
python plot_comparison.py ../../docs/stage2/comparison_original.wav ../../docs/stage2/comparison_watermarked.wav 00000000101001011111000011000011 --output my_comparison.png
```

PESQ 单独安装。Linux 编译源包时可用 `CC=gcc python -m pip install -r requirements-pesq.txt`，Windows 无可用 wheel 时需要与 Python 匹配的 C/C++ 构建工具。安装失败仍可运行基础实验，显式请求 PESQ 时 CSV 会记录 `unavailable` 与错误原因。测量对原始与落盘后的含水印波形统一重采样到 16 kHz，使用宽带模式。绘图脚本会自行提取比特，并同时输出图和逐位对照 CSV。

## 本地演示与第一阶段记录

- [网页方法配置](public/methods/group_a046_discretewm.json)
- [原始样例 WAV](public/samples/group_a046_discretewm/input.wav)
- [实际水印 WAV](public/samples/group_a046_discretewm/watermarked.wav)
- [算法原理、实验与限制](docs/experiments.md)
- [实验 CSV](docs/metrics.csv)
- [实验对比图](docs/robustness.png)
- [联调和部署记录](docs/integration.md)
- [录音来源及许可](docs/audio-sources.md)

质量和鲁棒性说明见实验记录。固定位置默认解码可能受起点裁剪影响；可使用同步恢复研究模式，搜索最多 8 秒音频。当前水印以短标记和校验码判断有效性，适合课程实验演示。结果文件保留最多 20 分钟，超过结果缓存上限时会提前淘汰。取消前端等待时，服务端可能完成已开始的 CPU 运算。

第五阶段支持仅本地监听的 SSH 隧道演示。安装和运行说明见 [第五阶段演示指南](docs/stage5/DEMO.md)。
