# 第A046组：Speech Watermarking with Discrete Intermediate Representations

## 1. 小组与项目

| 信息 | 本组填写 |
| --- | --- |
| 组号 | 第 A046 组 |
| 选题名称 | Speech Watermarking with Discrete Intermediate Representations（语音离散表示水印） |
| 成员 A | 唐丹霖（[DAN-RAY0605](https://github.com/DAN-RAY0605)）：论文近似神经模型结构、训练、诊断与推理 |
| 成员 B | 吴涵语（[Wuhanyu405](https://github.com/Wuhanyu405)）：DCT-QIM 基线、同步扩展、独立评估、统一接口、前端、工程集成与云部署 |
| 方法 ID | group_a046_discretewm |
| 仓库 | [A046 Fork](https://github.com/Wuhanyu405/algorithm_research_frontend) |
| 成果分支 | [release/A046-final](https://github.com/Wuhanyu405/algorithm_research_frontend/tree/release/A046-final) |

本组研究如何在真实语音中嵌入二进制水印并在落盘 WAV 中重新提取。以可稳定演示的非学习型基线、论文近似训练模型、同步恢复扩展及透明的正式评估交付可复现工程。平台适配保留课程原始 React/Vite 页面和其他方法。

## 2. 论文与代码来源

- 论文：Shengpeng Ji, Ziyue Jiang, Jialong Zuo, Minghui Fang, Yifu Chen, Tao Jin, Zhou Zhao. *Speech Watermarking with Discrete Intermediate Representations*, AAAI 2025。[论文](https://arxiv.org/abs/2412.13917) · [AAAI 正式论文 PDF](https://ojs.aaai.org/index.php/AAAI/article/download/34600/36755)。
- [课程统一前端](https://github.com/lym-lab/algorithm_research_frontend/tree/bc0f3995608f42b1b225e087f8062287e32376b7)：上游原始组件与两个基础示例保留。
- 成员 B [DCT-QIM 基线与工程源码](algorithms/group_a046_discretewm/) 为本组独立实现，阶段 7 稳定来源 [9721571](https://github.com/Wuhanyu405/algorithm_research_frontend/commit/9721571d2da104d41d6aa8851eb5f0a8846c1e92)。[成员 A 模型源码](discretewm_lite/) 固定 [3acd446](https://github.com/Wuhanyu405/algorithm_research_frontend/commit/3acd44666656dcbb31a2a67f042bea5dbe8c8d29)。成员 A 已确认交接 Stage2 5000 步权重为当前最优正式版本。
- [WavMark v0.0.3](https://github.com/wavmark/wavmark)（公开对照，MIT [许可](https://github.com/wavmark/wavmark/blob/main/LICENSE)）；对照使用低层已知1秒窗口32位接口，[历史试验及权重校验](docs/stage3/EXPERIMENT_RESULTS.md)。WavMark 权重与依赖代码均不随提交分发。
- 真人样例来自 [LibriSpeech SLR12](https://www.openslr.org/12/)，通过 librosa 示例取得，CC BY 4.0；[完整样例署名及修改说明](docs/audio-sources.md)、[LibriTTS 数据许可与署名](docs/libritts-attribution.md)。

## 3. 本组实现内容

| 功能 | 状态 | 实现与验证 |
| --- | --- | --- |
| 8/32位 DCT-QIM 语音嵌入、独立提取 | 已完成 | [基线](algorithms/group_a046_discretewm/watermark/baseline.py)，真实PCM16 WAV回读及包校验 |
| 失真、质量和性能分析 | 已完成（PESQ 部分环境不可用） | [实验逻辑](algorithms/group_a046_discretewm/experiments/)，噪声、压缩、裁剪等实际报告 |
| 同步恢复扩展 | 已完成研究入口 | [粗细/致密](algorithms/group_a046_discretewm/stage4/sync_qim.py)，代表性裁剪实测；部分语音仍失败 |
| 论文近似 Stage2 训练网络 | 部分完成 | [A 模型](discretewm_lite/)，真实权重及CPU/GPU接入；高BER，正式评估完整恢复0/360 |
| 正式模型独立评估 | 已完成 | [冻结评估报告](docs/research/stage7/STAGE7_FORMAL_EVALUATION_REPORT.md)、[独立子进程](algorithms/group_a046_discretewm/experiments/stage7_independent.py) |
| B 的 TinySpectralVQ、WavMark | 离线研究/历史公开对照 | [扩展与对照](docs/stage4/REPORT_MATERIALS.md) |
| 前端及华为云部署 | 已完成 | 统一表单、真实音频和JSON下载；基线和正式神经CPU各为独立服务 |

论文完整效果、鲁棒性和独立水印存在性判定仍有明显限制，研究诊断展示实际运行及真实恢复状态。

## 4. 输入、输出与参数

| 输入字段 | 素材类型与格式 | 必填 | 限制与说明 |
| --- | --- | --- | --- |
| input_file | WAV，24 kHz、单声道、PCM16 | 是 | 1个文件，≤5 MiB；基线最长90秒，嵌入受有效载体容量限制。同步与本地模型≤8秒，云端模型≤4秒 |

| 参数字段 | 类型 | 默认值与范围 | 作用 |
| --- | --- | --- | --- |
| backend | select | baseline；另有 discretewm_lite、discretewm_lite_diagnostic、discretewm_lite_smoke | 稳定基线、正式严格回读、真实研究诊断、历史Stage1联调 |
| position_mode | select | fixed / localized | 固定位置/定位模式，基线仅支持fixed |
| operation | select | embed_extract / extract / robustness / sync_extract | 嵌入并校验、独立提取、失真分析、同步提取；后两项仅基线 |
| sync_mode | select | coarse / dense | 粗细搜索/致密回退，仅同步提取使用 |
| watermark | text | 10100101；仅8或32位0/1 | 嵌入载荷；纯提取忽略 |
| bit_length | select | "8" / "32" | 提取位宽，与嵌入长度一致 |
| strength | number | 0.28；0.20–0.85、步长0.01 | 量化步长，基线提取须一致；神经模型忽略 |
| attack | select | gaussian20；gaussian、scale90、resample_half、resample_double、mp3_64、median3、lowpass5k、echo、crop100ms、clean | 仅鲁棒性模式，分别为20dB白噪、20–40dB白噪、0.9增益、降/升采样再恢复、MP3 64kbps、中值、低通、回声、裁剪、无失真 |

HTTP 调用 POST /api/process，multipart/form-data 包含 input_file、method_id（group_a046_discretewm）、parameters（JSON对象字符串）。服务再次检验参数、实际WAV及容量；可选API级整数seed默认42，鲁棒性attack_seed默认46。服务端权重配置不接受请求路径。接口规范与实现见 [算法接入规范](docs/算法接入规范.md)、[service.py](algorithms/group_a046_discretewm/service.py)、[统一接口](docs/stage2/interface.md)。

| 输出 | 类型 | 含义 |
| --- | --- | --- |
| watermarked.wav | WAV | 真实嵌入后的PCM16音频；严格路径不匹配时拒绝输出 |
| original.wav / distorted.wav | WAV | 鲁棒性模式的原音及攻击后音频 |
| report.json | JSON | 实际位串、校验状态、未知位、BER/质量指标（按可用性）、处理报告 |

成功HTTP200返回message和1–4个artifacts（kind、label、filename、url），结果 URL 基于服务地址解析，支持预览和下载。缺文件、格式错误、参数非法或容量不足返回400，超限413，模型或服务暂不可用503。诊断HTTP200可能包含真实未完整恢复状态。

## 5. 环境与安装

已验证环境：Windows Python3.13.9、Node22.24.0 LTS、pnpm10.12.4、FFmpeg9.1；CPU环境NumPy2.5.5、SciPy1.18.1、Flask3.1.3、Waitress3.0.2。神经环境NumPy2.3.5、SciPy1.17.0、Torch2.11.0+cu126（RTX4060 Laptop GPU 8GB）、CUDA运行时12.6，无需系统CUDA Toolkit。本地也验证CPU模型。华为云Ubuntu22.04.5 x86_64、Python3.10.12、2vCPU/4GiB、NumPy2.2.6、SciPy1.15.3、Flask3.1.3、Waitress3.0.2、FFmpeg4.4.2、Torch2.11.0+cpu（无CUDA）；模型服务实际峰值RSS约410MiB。

克隆本组成果分支（安装Python、Node22 LTS、Git、FFmpeg并添加到PATH后）：

    git clone --branch release/A046-final https://github.com/Wuhanyu405/algorithm_research_frontend.git
    cd algorithm_research_frontend
    python -m venv .venv

Windows PowerShell：

    .venv\Scripts\python.exe -m pip install -r algorithms/group_a046_discretewm/requirements.txt
    corepack pnpm@10.12.4 install --frozen-lockfile

Linux：

    .venv/bin/python -m pip install --only-binary=:all: -r algorithms/group_a046_discretewm/requirements.txt
    corepack pnpm@10.12.4 install --frozen-lockfile

[基础依赖](algorithms/group_a046_discretewm/requirements.txt) · [Windows固定依赖](algorithms/group_a046_discretewm/requirements-windows-lock.txt) · [A训练依赖](requirements-model.txt) · [ECS神经CPU依赖](algorithms/group_a046_discretewm/requirements-cloud-neural.txt)。

正式权重（团队单独交付，不纳入PR）：A046_MemberA_Stage2_3acd446_20261219.zip，文件 checkpoints/libritts_60min_stage2/stage2.pt，6,562,133 字节，SHA256 df42f51be7ccbcb67aa6ea80b9ae86dae6d609f399e54bf34d9adee0649e6129。版本化归档及校验文件已准备，教师访问渠道由成员A确认授权后单独提供。放在Git外并用Get-FileHash或sha256sum校验。Stage2 step5000、format_version1、manipulator_trained=true；此前两步权重只作历史工程证据。独立神经环境安装及安全加载见 [最终可复现说明](docs/FINAL_REPRODUCTION.md)。Linux CPU PyTorch 官方索引 https://download.pytorch.org/whl/cpu 。

## 6. 启动与运行

Windows 双击 start_demo_local.bat，或分开运行 start_backend.bat、start_frontend.bat；前端 http://127.0.0.1:5173 ，后端 http://127.0.0.1:8000/healthz 。如使用既有外部解释器可设置 A046_PYTHON。Linux 从根目录启动后端：

    cd algorithms/group_a046_discretewm
    export A046_ALLOWED_ORIGINS=http://127.0.0.1:5173,http://localhost:5173
    ../../.venv/bin/python -m deploy.stage4.serve --host 127.0.0.1 --port 8000

另开终端在根目录运行：

    npm run dev -- --port 5173 --strictPort

打开 [本组方法](http://127.0.0.1:5173/#/methods/group_a046_discretewm)，选DCT-QIM、点击“用样例试一试”，运行模式为嵌入并校验、8位10100101、strength0.28。点击开始处理；预览输出WAV、下载结果和JSON，再上传刚下载的WAV，选择提取已有水印、8位、相同步长，实际回读。配置：[方法JSON](public/methods/group_a046_discretewm.json) · [索引](public/methods/index.json)。

生产/离线静态构建 npm run build，后端用 --frontend ../../dist；接口地址通过JSON或build_frontend的--endpoint配置，需与浏览器地址一致。校内复核可使用小组电脑的已验证私有SSH隧道：基线 http://127.0.0.1:18046 ，模型 http://127.0.0.1:18048 。云端不开放公网Web，需已授权SSH；本机离线演示无需云服务。云端神经服务和Windows模型服务均使用独立神经环境、受控权重。切换正式研究诊断并上传下表2秒短样例，取得实际失败WAV与BER；严格模式仅当成功恢复时发布。

CLI（算法目录、已激活基础环境）：

    python -m watermark embed ../../public/samples/group_a046_discretewm/input.wav marked.wav 10100101
    python -m watermark extract marked.wav --bit-length 8
    python -m unittest discover -s tests -v

结果经HTTP存于内存缓存，返回可下载URL，TTL20分钟/48MiB上限，访问或写入时淘汰；请求的临时WAV在处理结束后通过临时目录回收。取消前端等待会中断浏览器请求，服务器可能完成已开始计算；清空前端仅删除浏览器引用，服务重启清空缓存。可停用服务或等待过期清理；本地CLI输出需用户自行管理。

## 7. 样例与实际结果

| 样例 | 输入 | 实际输出 | 复现参数 | 观察重点 |
| --- | --- | --- | --- | --- |
| DCT-QIM真人语音 | [input.wav](public/samples/group_a046_discretewm/input.wav) | [watermarked.wav](public/samples/group_a046_discretewm/watermarked.wav) | baseline / fixed /10100101 / strength0.28 | 真实对应朗读，成功回读 |
| 正式A Stage2诊断 | [短语音原音](public/samples/group_a046_discretewm/stage2-demo-input.wav) | [真实诊断输出](public/samples/group_a046_discretewm/stage2-demo-output.wav) | diagnostic / fixed /10100101 / seed42 | 实际提取11110101，BER25%，未完整恢复 |

两组音频为公开许可朗读及实际水印修改版，来源署名见 [音频来源](docs/audio-sources.md)。更多指标详见[正式评估报告](docs/research/stage7/STAGE7_FORMAL_EVALUATION_REPORT.md)、[结果CSV](docs/research/stage7/STAGE7_FINAL_RESULTS.csv)、[360项明细](docs/research/stage7/STAGE7_INDEPENDENT_TRIALS.csv)、[比较图](docs/research/stage7/STAGE7_MATCHED_COMPARISON.png)。

## 8. 验证与已知限制

- 最终8.0.1候选本地48项Python测试47通过、1项PESQ缺依赖跳过，0失败；成员 A 模型20项测试先前通过，npm test 6/6、npm run build成功。最终提交前增量验证见 [接入自查结果](docs/FINAL_SUBMISSION_CHECKLIST.md)。
- Windows离线与真实华为云CPU基线8/32位嵌入、下载及独立回读均通过。代表性裁剪致密同步恢复10100101（搜索约755ms），其他输入无恢复保证。
- 云端正式Stage2实际8/32位小样本BER25%/43.75%，落盘和独立CLI提取执行成功，完整恢复均失败；冻结360项实验完整恢复0/360，32位fixed/localized四条件BER49.33%/49.39%。正式模型没有独立存在性检测判决；单样本/历史对照与总体性能有区别。
- 服务器分别运行CPU基线和独立CPU神经模型，使用非root systemd服务；神经服务最长4秒、计算并发1、CPU线程1、内存上限1600MiB；本地并发最多2。云端神经HTTP样例8/32位约1292/267ms（首请求含加载），连接或机器变化影响耗时；无公开网页入口。接口仅在本地启动服务或已授权SSH隧道时可用。资源/取消/文件清理见第6节。
- 未复现论文完整模型及性能；TinySpectralVQ、WavMark处于离线研究；PESQ可选，未成功安装环境不提供该数值。正式模型权重另行交付，不含在PR；可直接运行默认基线。

## 9. 附加文档

### 最终与提交规范

- [最终复现及部署指南](docs/FINAL_REPRODUCTION.md) · [最终论文复现矩阵](docs/research/stage7/STAGE7_FINAL_REPRODUCTION_MATRIX.md) · [正式评估报告](docs/research/stage7/STAGE7_FORMAL_EVALUATION_REPORT.md) · [Work增量来源](docs/research/stage7/README_STAGE7_DELTA.md) · [本组最终接入自查](docs/FINAL_SUBMISSION_CHECKLIST.md)
- [老师算法提交指南](docs/算法提交指南.md) · [小组README模板](docs/小组README模板.md) · [接入规范](docs/算法接入规范.md) · [自查清单](docs/接入自查清单.md) · [使用说明](docs/使用说明.md) · [PR模板](.github/pull_request_template.md) · [贡献说明](CONTRIBUTING.md)
- [项目历史状态](PROJECT_STATUS.md) · [历史复现矩阵](PAPER_REPRODUCTION_MATRIX.md) · [版本](VERSION.md) · [Stage4整合记录](MERGE_STAGE4.md) · [Stage4工程说明](STAGE4_README.md)
- [A模型说明](model.md) · [A训练与诊断笔记](notes/model.md) · [训练配置](configs/) · [A源代码](discretewm_lite/) · [B算法代码](algorithms/group_a046_discretewm/) · [方法样例目录](public/samples/group_a046_discretewm/)

### 运行、实验与历史阶段

- [Windows快速入门](docs/WINDOWS_QUICKSTART.md) · [Windows实测](docs/WINDOWS_VALIDATION.md) · [音频署名](docs/audio-sources.md) · [LibriTTS署名](docs/libritts-attribution.md) · [历史实验](docs/experiments.md) · [集成记录](docs/integration.md)
- [第二阶段进度](docs/A046_progress_stage2.md) · [统一接口协议](docs/stage2/interface.md)
- [第三阶段部署](docs/stage3/DEPLOYMENT.md) · [第三阶段实验](docs/stage3/EXPERIMENT_RESULTS.md) · [第三阶段A交接](docs/stage3/MEMBER_A_HANDOFF.md) · [第三阶段数据来源](docs/stage3/data-provenance/README.md)
- [第四阶段部署](docs/stage4/DEPLOYMENT.md) · [第四阶段A交接](docs/stage4/MEMBER_A_HANDOFF.md) · [论文模块](docs/stage4/PAPER_MODULES.md) · [第四阶段报告](docs/stage4/REPORT_MATERIALS.md) · [第四阶段Windows实测](docs/stage4/WINDOWS_VALIDATION.md) · [第四阶段数据来源](docs/stage4/data-provenance/README.md)
- [第五阶段演示](docs/stage5/DEMO.md) · [第六阶段模型与部署](docs/stage6/MODEL_AND_DEPLOY.md) · [第七阶段部署](docs/stage7/DEPLOY.md)

### 冻结证据与可复现脚本

- [冻结最终汇总CSV](docs/research/stage7/STAGE7_FINAL_RESULTS.csv) · [360项独立试验CSV](docs/research/stage7/STAGE7_INDEPENDENT_TRIALS.csv) · [比较图](docs/research/stage7/STAGE7_MATCHED_COMPARISON.png) · [正式运行日志](docs/research/stage7/STAGE7_RUN.log) · [文件哈希清单](docs/research/stage7/STAGE7_DELTA_FILES.csv)
- [独立子进程工作日志与审计](docs/research/stage7/evidence/) · [原始绘图和评估脚本](docs/research/stage7/scripts/) · [供方训练曲线](docs/research/stage7/supplier_curves/) · [数据恢复脚本](algorithms/group_a046_discretewm/restore_frozen_libritts.py)。
- 历史文档中指向完整本地语料、未随Git提交的大型CSV和权重的路径需按数据恢复/团队归档说明还原。上述根README链接均为本次提交分支的代码、真实小样例或已提交文档入口。
