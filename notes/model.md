# DiscreteWM Lite：成员 A 模型、训练与联调说明

> 对应论文：Speech Watermarking with Discrete Intermediate Representations（AAAI 2025，arXiv:2412.13917v1）。
>
> 当前状态：核心模块、两阶段训练脚本、统一推理 API 和工程烟雾验证已完成；**尚未在 LibriTTS 上完成正式训练，没有可宣称有效的正式权重或论文级指标**。

## 0. 课程选题背景与复现范围

### 0.1 选题信息

| 项目 | 内容 |
| --- | --- |
| 论文题目 | Speech Watermarking with Discrete Intermediate Representations |
| 发表 venue | Proceedings of the AAAI Conference on Artificial Intelligence（AAAI 2025） |
| 研究模态 | Audio／语音 |
| 任务类型 | 音频后置水印：在已有语音上嵌入水印，再从音频中独立提取 |
| 课程选题登记 | 难度 9，困难；资源项不计入四维难度总分 |
| 本次复现路径 | 原文音频信息隐藏任务，聚焦语音水印嵌入与提取；不要求 TFG 实验 |

选题原表没有提供可核验的 GPU 型号、最低显存和耗时数值，并标注登记时“未运行或训练”。**该表述只代表选题登记时点，不代表当前项目进度。** 当前已完成小规模 LibriTTS 子集上的真实训练与诊断实验，但仍没有有效正式权重。

### 0.2 研究背景

语音生成、语音转换和音频传播降低了内容复制与再分发的成本，也给版权保护、来源追踪和完整性验证带来挑战。后置水印不要求参与语音生成过程，而是在已有音频中嵌入一组可提取的比特信息。因此，系统需要同时考虑嵌入后的音质、提取正确率、对常见音频处理的鲁棒性，以及水印容量和定位方式。

传统方法通常直接在波形或频谱中嵌入信号。DiscreteWM 的核心思路是先把语音频谱映射为帧级离散 Token，再利用 Token ID 与二进制水印之间的模运算关系进行嵌入：bit 0 对应偶数 Token，bit 1 对应奇数 Token。Masked Decoder 将修改后的离散表示恢复为语音；Localizer 和 Restorer 分别负责定位重建帧和恢复 Token 奇偶性；Manipulator 则在满足奇偶性约束的候选 Token 中选择更合适的替换结果。

这一方法的研究价值在于，水印不再只是外加的简单信号，而是与语音的离散中间表示结合。其实现难点也不仅是“修改 Token ID”：替换后的 Token 必须能被 Decoder 转换为仍含目标信息的语音，Restorer 还必须从独立读取的音频中恢复这些信息。任何一个环节失效，最终 BER 都可能接近随机水平。

### 0.3 本次课程的实现边界

本次优先复现原文的音频信息隐藏主链路：输入合法语音和水印比特串，输出带水印 WAV；随后仅凭带水印 WAV、权重和公开参数提取水印，并计算 BER。暂不将 TFG 实验、AI 生成语音检测、Z-test 或论文全部攻击场景作为必做内容。

当前小规模实验使用 100 条训练音频和 12 条验证音频，没有独立 test 集。以下均为同一验证集、固定水印 `10110010`、seed 42、PCM16 写盘后重读的真实结果；SNR 为“平均值 / 最低值”，修改位保留率只统计嵌入时需要改变 Token 奇偶性的位。

| 实验 | 权重步数 | BER | 完整正确样本 | 修改位保留 | SNR（dB） |
| --- | ---: | ---: | ---: | ---: | ---: |
| 原始第一阶段 1000 步 | best 400 | 51.04%（47/96 正确） | 0/12 | 3/50 | 31.7216 / 26.8980 |
| 加入替换 Token 的 200 步对照 | 200 | 46.88%（51/96 正确） | 0/12 | 0/48 | 29.4580 / 25.0319 |
| 替换 Token + 可微 Token 回环 | best 100 | 50.00%（48/96 正确） | 0/12 | 0/48 | 28.3388 / 24.0758 |
| 替换 Token + 可微 Token 回环 | last 200 | 50.00%（48/96 正确） | 0/12 | 7/48 | 27.7772 / 23.7827 |
| 替换 Token + CVQ 动态码字更新 | 200 | 50.00%（48/96 正确） | 0/12 | 9/53 | 29.7562 / 25.3516 |

回环实验相对上一轮只新增 `token_cycle_weight=1.0` 和 `token_cycle_temperature=1.0`，其余训练设置不变。最佳与末次权重的全部带水印验证样本都提取为 `11111111`；训练中多次出现 perplexity=1.0，说明码本进一步塌缩。回环损失没有带来可用 BER，且平均 SNR 低于原始实验。

CVQ 实验在替换 Token 对照的基础上仅增加在线码字更新，回环损失保持关闭。第 200 步验证的码本使用率为 20.05%、perplexity 为 8.547，分别高于无 CVQ 对照的 5.60% 和 1.792，说明码本塌缩有所缓解；修改位保留也从 0/48 变为 9/53。但全部带水印样本仍提取为 `11111111`，BER 为 50.00%，没有完整正确样本，因此不能称为有效模型。CVQ 的结果支持继续排查 Restorer 常数输出和重建后 Token 保留问题，不支持宣称水印性能提升。

第二阶段继续暂停。不同实验的总损失组成不同，不能直接用总损失跨实验判断优劣。这些数值仅用于问题定位和对照实验，不能与论文正式结果比较，也不能宣称核心方法已经成功复现。

### 0.4 Restorer 常数输出诊断

只读诊断使用三个既有权重，在 100 条训练音频上以 eval 模式重放掩码和替换 Token 过程（mask ratio=0.3、manipulation probability=0.5、无攻击），没有更新任何参数。`target 1` 表示奇数 Token；固定验证仍使用 12 条音频和平衡水印 `10110010`。

| 权重 | 原始 Token 为 1 | 全帧目标为 1 | 掩码帧目标为 1 | 掩码帧预测为 1 | 掩码帧准确率 | 固定验证预测为 1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 原始 best 400 | 37.28% | 41.14% | 50.53% | 40.12% | 49.54% | 38.54% |
| 替换 Token 200 | 99.66% | 84.69% | 49.60% | 89.57% | 49.59% | 88.54% |
| CVQ 200 | 71.40% | 64.84% | 49.24% | 100.00% | 49.24% | 100.00% |

由此可见，整体 restoration accuracy 高并不代表水印恢复成功：模型可以依靠未掩码帧获得较高的全帧准确率，而掩码帧仍接近随机。CVQ 的掩码目标基本平衡，因此不能简单归因于掩码类别不平衡，也不宜直接对掩码损失使用 `pos_weight`。

CVQ 固定验证的 logit 最小值仍为 0.1058，所以全部输出 1 是阈值意义上的常数预测，不是网络代码强制输出。目标 0 和目标 1 的平均 logit 分别为 0.8876 和 0.7584，没有形成有效区分；输出层 bias 仅为 0.0768，也不能把问题单独归咎于 bias。

为验证上述判断，已把恢复损失拆成掩码帧与非掩码帧两项，并在独立的 50 步实验中设置 `masked_restoration_weight=3.0`。此时恢复损失为 25% 非掩码帧均值加 75% 掩码帧均值；除该权重外，与同步数 CVQ 对照配置一致。两组均使用 best 50 权重和相同的 12 条真实验证音频。

| 同步数 50 步实验 | 掩码帧准确率 | BER | 完整正确样本 | 带水印输出 | 修改位保留 | 重编码奇偶正确 | Restorer 与重编码一致 | SNR 平均 / 最低（dB） |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| CVQ 对照 | 52.7074% | 50.00%（48/96 正确） | 0/12 | 全部 `00000000` | 12/55（21.82%） | 43/96 | 73/96 | 28.5407 / 24.2356 |
| CVQ + 掩码恢复加权 3.0 | 50.1510% | 50.00%（48/96 正确） | 0/12 | 全部 `00000000` | 16/51（31.37%） | 47/96 | 61/96 | 28.5036 / 24.1907 |

加权实验的固定验证 logit 范围为 -0.5002 至 -0.0744，目标 0 和目标 1 的平均 logit 分别为 -0.2245 和 -0.2380，仍未形成有效区分，只是常数预测从其他实验的全 1 变为全 0。修改位保留数量有所增加，但两组需要修改的目标位总数不同，且 BER、掩码帧准确率和 SNR 均未改善，因此**该诊断未通过，不扩展为 200 步**。完整记录见 `results/model/stage1_masked_restoration_diagnostic/` 和 `results/model/restorer_diagnostic/summary.json`。

## 1. 当前交付边界

| 分工项 | 当前产物 | 状态说明 |
| --- | --- | --- |
| A01 论文方法与附录 | 本文第 2、9 节 | 已核对方法、附录 A/B/D；作者 GitHub 未提供实现 |
| A02 STFT/iSTFT | `discretewm_lite/audio.py` | 24 kHz、FFT/window=400、hop=80；往返测试通过 |
| A03 VQ Encoder | `models/networks.py` | 1D 卷积残差编码器，不降采样 |
| A04 Codebook/VQ | `models/vq.py` | 128 码字、straight-through、可选 CVQ 在线低使用码字更新、使用率与 perplexity |
| A05 Masked Decoder | `models/networks.py` | Token 向量与被掩码频谱拼接，仅重建掩码帧 |
| A06 Localizer/Restorer | `models/networks.py` | 独立逐帧定位与奇偶恢复网络 |
| A07 Manipulator | `models/networks.py`、`selection.py` | 非自回归掩码 Token 预测；奇偶约束候选选择 |
| A08 第一阶段训练 | `train_stage1.py` | 重建、多分辨率 STFT、VQ/CVQ、定位、恢复、可选替换 Token、可微 Token 回环与掩码恢复加权损失及真实日志 |
| A09 第二阶段训练 | `train_stage2.py` | 冻结第一阶段，仅训练 Manipulator；当前因第一阶段验证未通过而暂停 |
| A10 推理接口 | `api.py`、`infer.py` | 冻结的 `embed`/`extract` 签名，可独立 import 和跨进程运行 |
| A11 模块验证 | `discretewm_lite/tests/`、`results/model/smoke/` | 当前 15 项自动测试及既有烟雾记录；不是正式性能 |
| A12 报告算法材料 | 本文 | 方法、复现差异、失败边界可整理进报告 |
| A13 PPT 理论与算法 | 待整理 | 等正式训练结果后制作，避免过早写入未验证指标 |

## 2. 为什么这样复现

### 2.1 核心不是直接修改 WAV 的某一位

论文先将语音频谱编码为离散 Token。嵌水印时，将选中帧的 Token ID 调整为与比特一致的奇偶性：bit 0 对应偶数 ID，bit 1 对应奇数 ID。解码器再把修改后的离散序列恢复为频谱，结合原始相位做 iSTFT。

这样做保留的是论文的“离散中间表示 + 模运算关系”核心，而不是把 B 的传统量化奇偶性基线改名成 DiscreteWM。

### 2.2 为什么需要 Masked Decoder

只替换某些帧的 Token，其他帧保留原始频谱。解码器同时看到 Token 向量和未掩码帧的上下文，学习目标是被掩码帧的原始频谱。这样可以减少整段重合成带来的额外失真。

### 2.3 为什么需要 Restorer

正式 `extract` 不能拿到嵌入时的 Token、真实位置或原始音频。Restorer 必须从重新读取的 WAV 所计算的频谱中预测 Token ID 奇偶性，这是水印能够独立提取的必要条件。

### 2.4 为什么 Manipulator 单独训练

第一阶段学习“如何重建并恢复奇偶性”；第二阶段冻结第一阶段，学习给定未掩码 Token 上下文时被掩码 Token 的分布。嵌入时只在符合目标奇偶性的候选 ID 中选择，避免任意替换造成明显音质下降。

第一阶段权重中的 Manipulator 尚未训练，因此推理采用对接协议允许的**最近同奇偶性码字**替代方法。第二阶段权重的 `manipulator_trained=true`，API 才启用 Manipulator。这个区别保存在权重元数据中，不会静默混用。

## 3. 张量与音频约定

- 波形：`[B, L]`，float32，范围为 `[-1, 1]`。
- 线性频谱幅度经过 `log1p`，模型内部形状为 `[B, T, F]`，其中 `F=201`。
- 相位形状为 `[B, F, T]`，iSTFT 时恢复原采样点数。
- Token：`[B, T]`，默认 ID 范围 `0..127`。
- 掩码：`[B, T]` 布尔值，`True` 表示需要重建的帧。
- 对外只接受 24 kHz、单声道、PCM16 WAV；输出保持采样率、声道和采样点数。

采用 log 幅度是为了减小不同频率能量尺度差异；这是本轻量实现的工程选择，不声称与作者未公开实现完全相同。

## 4. 环境与安装

以下命令都在 **Windows PowerShell** 中从**算法根目录**执行，也就是包含 `discretewm_lite/` 和 `configs/` 的仓库根目录。

```powershell
# 1. 确认不在 main 上开发。
git switch feature/discretewm-model-A

# 2. 创建环境。当前固定依赖已在 Windows / Python 3.13.9 上验证。
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. 安装 A 的独立依赖。当前清单固定为本次 CPU 验证版本。
python -m pip install -r requirements-model.txt

# 4. 检查接口是否能独立导入。
python -c "from discretewm_lite.api import embed, extract; print('API import OK')"
```

不要把 `.venv`、数据集或账号密钥提交到 Git。CPU 推理可显式设置：

```powershell
$env:DISCRETEWM_DEVICE = "cpu"
```

可选值为 `auto`、`cpu`、`cuda` 或具体 PyTorch 设备；默认 `auto`，代码没有写死 CUDA。

## 5. 数据准备：与 B 的交接点

A 不重复下载和划分数据。向 B 获取 `manifest.csv` 及其相对音频文件，格式如下：

```csv
path,speaker_id,split
train/example.wav,speaker_001,train
val/example.wav,speaker_002,val
test/example.wav,speaker_003,test
```

`path` 相对于 manifest 所在目录。优先按说话人划分，避免同一说话人同时出现在训练和测试中造成泄漏。数据本体不提交 GitHub。

修改 `configs/stage1.yaml` 与 `configs/stage2.yaml`：

```yaml
data:
  manifest: /实际路径/manifest.csv
  segment_seconds: 1.0
```

先用少量合法语音做过拟合测试，再扩大数据。原因：小数据过拟合能较快暴露维度、损失、权重保存和提取链路错误；它仍不等于泛化性能。

## 6. 第一阶段训练

```powershell
python -m discretewm_lite.train_stage1 --config configs/stage1.yaml
```

训练内容：

1. 从 WAV 计算 STFT 和 log 幅度。
2. VQ Encoder 产生连续向量，Codebook 选择最近码字。
3. 随机掩码 10%—50% 帧，Masked Decoder 重建这些帧。
4. iSTFT 得到重建 WAV，训练时可施加轻量增益或高斯噪声。
5. Localizer 学习哪些帧被重建；Restorer 学习这些帧的 Token 奇偶性。
6. 优化频谱重建、多分辨率 STFT、VQ、定位、恢复五类损失。

CVQ 默认关闭，原配置行为不变。实验配置通过 `cvq_enabled: true`、`cvq_decay: 0.99`、`cvq_anchor: closest` 和 `cvq_epsilon: 0.001` 启用在线更新：先累计各码字的平均使用率，再让低使用码字以更大权重靠近当前批次中最接近的 Encoder 特征。更新只发生在训练模式，不加入论文明确排除的 CVQ 对比损失；运行平均值不作为推理参数保存，因此旧权重仍可严格加载。可复现实验命令为：

```powershell
python -m discretewm_lite.train_stage1 `
  --config configs/stage1_cvq_experiment.yaml `
  --device cpu
```

`masked_restoration_weight` 默认为 0，严格保持原来的全帧 BCE。权重大于 0 时，恢复损失为 `(unmasked_loss + masked_weight * masked_loss) / (1 + masked_weight)`；例如 3.0 表示 25% 非掩码帧均值加 75% 掩码帧均值。训练日志分别记录 `unmasked_restoration_loss` 和 `masked_restoration_loss`。已完成的 50 步受控诊断可用以下命令复现，但该实验未改善 BER，不应作为正式训练配置：

```powershell
python -m discretewm_lite.train_stage1 `
  --config configs/stage1_masked_restoration_diagnostic.yaml `
  --device cpu
```

输出：

- `results/model/stage1/train.jsonl`：逐步真实训练和验证记录。
- `checkpoints/stage1.pt`：验证总损失最优权重。
- `checkpoints/stage1_last.pt`：最近一次验证权重。

先做工程检查：

```powershell
python -m discretewm_lite.train_stage1 `
  --config configs/stage1.yaml `
  --device cpu `
  --max-steps 2
```

`--max-steps 2` 只检查链路。正式训练时去掉该参数，并根据 GPU/CPU 资源调整 batch、steps 和输出路径。

重点观察：验证损失、码本使用率、masked restoration accuracy。若恢复准确率长期接近随机水平，应先排查数据、码本和训练配置，不得伪造 BER。

## 7. 第二阶段训练

第一阶段权重存在且验证链路正常后运行：

```powershell
python -m discretewm_lite.train_stage2 --config configs/stage2.yaml
```

默认读取 `checkpoints/stage1.pt`，冻结其他模块，仅优化 Manipulator 的掩码 Token 交叉熵。

输出：

- `results/model/stage2/train.jsonl`
- `checkpoints/stage2.pt`
- `checkpoints/stage2_last.pt`

第二阶段尚未训练成功时，可交付第一阶段权重，但必须在报告中写明使用了最近同奇偶性码字替代，不得宣称已复现 Manipulator 的音质收益。

## 8. B 可直接使用的 Python 接口

```python
from discretewm_lite.api import embed, extract

ckpt = "checkpoints/stage2.pt"  # 或第一阶段 checkpoints/stage1.pt
wm = "10110010"

result = embed(
    "samples/input.wav",
    "outputs/wm.wav",
    wm,
    seed=42,
    position_mode="fixed",
    checkpoint_path=ckpt,
)
print(result)

# 正式验收请另开 Python 进程执行，证明无内存缓存依赖。
r = extract(
    "outputs/wm.wav",
    len(wm),
    seed=42,
    position_mode="fixed",
    checkpoint_path=ckpt,
)
print(r)
ber = sum(a != b for a, b in zip(wm, r["watermark"])) / len(wm)
print("BER:", ber)
```

命令行等价形式：

```powershell
python -m discretewm_lite.infer embed `
  samples/input.wav outputs/wm.wav 10110010 `
  --checkpoint checkpoints/stage2.pt --seed 42 --position-mode fixed

python -m discretewm_lite.infer extract `
  outputs/wm.wav 8 `
  --checkpoint checkpoints/stage2.pt --seed 42 --position-mode fixed
```

错误约定：

- 非空 0/1 水印、正整数 bit_length、容量和路径冲突问题：`ValueError`。
- WAV 或权重缺失：`FileNotFoundError`。
- 未支持的位置模式：`NotImplementedError`。
- 权重缺失时不会回退到 B 的基线；误码本身不会抛异常。

`confidence` 是选中帧 Restorer 平均二分类置信度，不表示“整段音频存在水印”的概率，也不是 AI 语音鉴伪分数。

## 9. fixed 与 localized 的真实性边界

### fixed（当前必做）

嵌入和提取只根据帧数、bit_length、seed 独立计算相同的有序帧索引。索引通过 SHA-256 优先级选择，避免依赖进程状态、文件名或 NumPy 随机器版本。它不读取 sidecar，也不接收原始 Token。

该方法要求音频长度和时间对齐保持不变；裁剪、时移可能失败，不能宣称具备盲定位能力。

### localized（可选实现）

嵌入时选择帧并重建；提取时只根据 Localizer 的 top-k 输出选帧，再由 Restorer 恢复奇偶性。top-k 会强制选出 k 帧，因此不能作为水印存在性检测器。正式报告需单独给出定位准确率和恢复误差。

`detect` 和 Z-test 尚未对外启用，因为还需要独立无水印验证集估计误报率和校准阈值。

## 10. 验证命令与当前真实结果

```powershell
$env:DISCRETEWM_DEVICE = "cpu"
python -m unittest discover -s discretewm_lite/tests -v
```

当前 15 项测试覆盖：STFT 往返、模型前向与反向、VQ straight-through 重建梯度、未掩码帧保留、Manipulator 形状与奇偶约束、训练时仅替换掩码帧 Token 奇偶性、可微 Token 回环梯度、掩码恢复加权公式及默认兼容性和梯度、CVQ 更新公式、CVQ 训练/推理开关、CVQ 梯度与旧权重兼容性、固定选帧一致性、API 跨进程提取、异常处理。

`results/model/smoke/` 保存了 CPU 上两条合成正弦训练样本、一条验证样本，两阶段各 2 步的真实 JSONL 日志。摘要为：

- 15 项自动测试通过。
- 两阶段训练、验证、权重保存和独立嵌入/提取均跑通。
- 输入水印 `10110010`，未充分训练模型输出 `11111111`，BER=0.5。
- 该结果仅说明工程链路可运行，**不是有效模型结果，更不能与论文表格比较**。
- 临时烟雾权重不提交 Git，仓库当前没有正式权重。

## 11. 与原论文的差异和未完成项

1. 默认缩减为 hidden=64、codebook_dim=32、3 个卷积残差块、2 层 Transformer；论文主要结构为 hidden=128、4 层 Transformer。
2. 采用 Table 4/对接文档约定的 128 码字，轻量码向量维度 32；论文附录文字存在维度表述差异，需在报告中说明。
3. 已实现可选的 CVQ 在线低使用码字更新，当前支持确定性的 closest 特征锚点；原配置仍默认使用标准 VQ，且按 DiscreteWM 论文要求不加入 CVQ 对比损失。
4. 当前未实现多周期/多尺度判别器和对抗损失。
5. 多分辨率 STFT 已加入；完整失真集合与批量失真评测由 B 的公共实验模块负责，A 的训练侧仅提供轻量增益/高斯噪声。
6. 当前没有复现 8×A100、20 万/10 万步训练，也不承诺论文的 PESQ、SNR、BER、RTF 或 150 BPS 指标。
7. 未启用未校准的 `detect`；localized top-k 不等于水印检测。
8. 作者公开仓库当前只有标题，未提供作者源码和权重，因此本实现是独立复现。

## 12. 下一步最短路径

1. 继续暂停第二阶段训练。CVQ 已缓解码本塌缩，但 Restorer 常数输出和最终 BER 仍未通过，第一阶段尚未达到可用水平。
2. 掩码/非掩码恢复损失拆分与加权已完成受控验证：同步数 50 步下 BER 均为 50.00%，加权组掩码准确率反而下降，且全部输出 `00000000`；该实验未通过，已停止，不扩展为 200 步。详见第 0.4 节和 `results/model/restorer_diagnostic/summary.json`。
3. 后续模型方向优先定位 Decoder 重建及 PCM16 重编码后的 Token 保留问题，继续单独跟踪“修改 Token → 解码 → PCM16 → 重编码”链路；不再盲目调整 Restorer 权重，也不能仅靠提高训练步数解决。
4. 第一阶段达到可用水平后再训练 Manipulator，对比“最近同奇偶性”与 Manipulator 的音质和 BER。
5. 保留全部真实失败日志。原始 1000 步权重与结果已备份；实验权重不能替换为正式交付权重，也不能宣称论文级性能。

## 13. Git 操作：不改 main

```powershell
# 查看当前分支，应为 feature/discretewm-model-A
git branch --show-current

# 只添加 A 的范围，避免把 B 的前端或共享文件带入提交
git add discretewm_lite configs requirements-model.txt notes/model.md results/model checkpoints/.gitkeep

git commit -m "feat: implement lightweight DiscreteWM model pipeline"

# 第一次推送自己的分支；不会推送 main
git push -u origin feature/discretewm-model-A
```

共享 README、前端配置和 HTTP 服务由 B 合并。接口如需变更，先通知 B；不要直接在 `main` 上修复或提交。
