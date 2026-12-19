# A046 DiscreteWM 语音水印论文复现 · 最终候选

本组复现 AAAI 2025 [Speech Watermarking with Discrete Intermediate Representations](https://ojs.aaai.org/index.php/AAAI/article/view/34600)。统一前端保留课程上游 React/Vite 方法框架及其他方法。正式候选分支为 release/A046-final，B 工程基础 9721571d2da104d41d6aa8851eb5f0a8846c1e92；A 正式源码固定 3acd44666656dcbb31a2a67f042bea5dbe8c8d29。成员 A 实现/训练论文近似离散神经模型；成员 B 实现稳定 DCT-QIM、同步扩展、统一接口/网页及评估部署。Work 第七阶段独立正式评估见 [实验报告](docs/research/stage7/STAGE7_FORMAL_EVALUATION_REPORT.md) 和 [复现矩阵](docs/research/stage7/STAGE7_FINAL_REPRODUCTION_MATRIX.md)。

## 可运行内容

| 模式 | 状态 |
|---|---|
| DCT-QIM 稳定 CPU | 8/32 位嵌入及独立回读、真实质量与失真分析 |
| A Stage2 正式训练后的论文近似模型 | 24 kHz 单声道 PCM16、8/32 位固定/定位、严格校验与研究诊断；实际恢复率低，保留预测和 BER |
| B 同步恢复扩展 | 粗细/致密搜索，研究指标及真实失败 |
| B TinySpectralVQ 与 WavMark | 独立离线研究/公开对照 |
| 论文完整训练及效果 | 近似实现，仍有离散 token 保留与完整水印恢复限制；不声称达到论文结果 |

## 新克隆基础环境

Windows 推荐 Python 3.13、Node.js 22 LTS、FFmpeg、Git；Linux 基础服务已验证 Ubuntu22.04 Python3.10。使用独立环境，不修改系统 Python。

Windows PowerShell（仓库根目录）：

    python -m venv .venv
    .venv\Scripts\python.exe -m pip install -r algorithms/group_a046_discretewm/requirements.txt
    corepack pnpm@10.12.4 install --frozen-lockfile
    .\start_demo_local.bat

浏览器打开 http://127.0.0.1:5173/#/methods/group_a046_discretewm 。后端8000，前端5173。已有外部环境可设置 A046_PYTHON。运行 run_tests.bat 执行测试与构建。离线可使用已构建 dist 和本地 Python，命令见下。

Linux（仓库根目录）：

    python3 -m venv .venv
    .venv/bin/python -m pip install --only-binary=:all: -r algorithms/group_a046_discretewm/requirements.txt
    corepack pnpm@10.12.4 install --frozen-lockfile
    corepack pnpm@10.12.4 run test
    corepack pnpm@10.12.4 run build
    cd algorithms/group_a046_discretewm
    ../../.venv/bin/python -m deploy.stage4.serve --frontend ../../dist --host 127.0.0.1 --port 8000

生产静态包端口需与配置一致；使用 deploy.stage4.build_frontend --upstream <repo> --stage <new-dir> --endpoint http://127.0.0.1:18046/api/process 定制。服务器仅绑定 loopback，SSH 转发使用严格可信公钥；已有 ECS CPU 基线独立运行，神经服务使用单独环境与8001。具体部署见 [最终工程说明](docs/FINAL_REPRODUCTION.md)。

## A 正式权重（版本化，Git 外）

源代码固定 3acd44666656dcbb31a2a67f042bea5dbe8c8d29；交接包 A046_MemberA_Handoff_20261219，正式文件 checkpoints/libritts_60min_stage2/stage2.pt，6,562,133 字节，SHA256 df42f51be7ccbcb67aa6ea80b9ae86dae6d609f399e54bf34d9adee0649e6129，Stage2 step5000 manipulator_trained=true。版本化独立权重交付包和校验文件已准备，由成员 A 同意后以教师可访问的方式共享。待同意前存放于团队本地，勿提交权重/全量数据。旧 Stage1 仅诊断。

Linux CPU-only 环境使用官方 https://download.pytorch.org/whl/cpu 索引的 torch 2.11.0+cpu、PyYAML6.0.5。Windows 可复用验证过的独立 neural 环境，不必重复安装。设置 PYTHONPATH 指向仓库根及算法目录，DISCRETEWM_DEVICE=cpu（本地可选择 cuda）、TORCH_FORCE_WEIGHTS_ONLY_LOAD=1；A046_CHECKPOINT_PATH、A046_CHECKPOINT_SHA256、A046_MODEL_REVISION 用于 HTTP gate。研究诊断可输出失败 WAV、真实预测与 BER，严格入口拒绝未完整恢复的输出。详见 [最终可复现工程](docs/FINAL_REPRODUCTION.md)。

## 正式实验及数据

冻结 Work 报告、CSV、工作进程 JSONL、训练曲线、来源记录、图表和原始脚本在 docs/research/stage7，原文件 SHA256 记录保持不变。恢复音频使用已有 Stage4 清单和 restore_frozen_libritts.py（官方 OpenSLR）、prepare_libritts.py、prepare_official_libritts.py；完整数据和历史大 CSV 通过原归档另行提供，不在 Git。正式配对评估用 experiments.stage7_independent，独立子进程仅接收 WAV 路径、位宽/seed、位置模式和权重。见 docs/FINAL_REPRODUCTION.md 的复现命令。360 项冻结正式实验已完成，工程回归无需重跑。
