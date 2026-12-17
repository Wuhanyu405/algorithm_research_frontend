# A046 第三阶段交付状态

交付版本 `a046-stage3-v3.0.0`。输入冻结版为 `a046-stage2-v2.0.0`，原压缩包 SHA-256 为 `55b4645d428ca26d9434bb61b65e17f8069dd2f561edcfe577da086a4f656c7e`。第三阶段的 `watermark/baseline.py` 与 `watermark/api.py` 从冻结版保留，实验扩展另有模块。课程上游合同已从固定提交重新获取，并与实测快照逐字节核对。

| 范围 | 进度和证据 | 余项或适用边界 |
| --- | --- | --- |
| P0 论文核对 | [矩阵](PAPER_REPRODUCTION_MATRIX.md) 涵盖正文、消融、配置、数据、指标、失真与推理 | 原文的同规模真人/合成数据和学习型结果待组内落实 |
| P0 公共数据 | test-clean、test-other 各 100 段/10 位，训练子集 642 段/9 位。10/30/60 分钟清单和 [无交叉审计](data/stage3/audit.json) | 官方新增 WAV 由脚本恢复。仅保留样例及已有阶段二音频 |
| P0 论文协议 | 一秒正式运行 18,400 条，附录主失真与参数均实测。长语句额外条件另有配置 | 本组采样方法、滤波边界与模型差异已注明 |
| P0 容量和评价 | 随机载荷、固定模式、多个长度与步长、包与重复开销、BER、PESQ、RTF、误接收与说话人 bootstrap。[结果](docs/stage3/EXPERIMENT_RESULTS.md) | 标准基线 API 限 8/32 位。额外宽度通过独立实验模块运行 |
| P0 模型调度 | 同一 WAV/攻击/CSV 框架支持基线、扩展宽度、Lite、公开 WavMark | Lite 模型和权重未收到。实测缺失路径明确失败，保留 v1.1 |
| P1 20 dB 机理 | 统计各失败门控，完成不同重复数、投票规则、阈值的成对控制及独立对照 | 仅离线分析，继续保留原部署 CRC 和投票门限 |
| P1 WavMark | 官方 0.0.3、官方权重及 CPU 32 位固定窗口实测 180 条 | 对照仅 4 位说话人。较大计划因该环境 CPU 耗时改用四路匹配子集；高层检测未运行 |
| P1 关键模块 | STFT/iSTFT、128 中心码本、两种奇偶替换和上下文控制，260 条实际 WAV 记录，独立进程重读 | 这是非神经实验。没有训练 VQ-VAE 或 Token 预测器，成员 A 的网络目录未改动 |
| P1 系统和可视化 | Flask 与 React 合同保持，新增真实失真分析、三个试听下载产物和真实指标。浏览器上传/下载、并发、体积与异常测试通过 | 现场分析使用基线。Lite 可用性单独报告 |
| P1 部署 | CPU 依赖锁、Linux 启动、健康检查、Dockerfile、Nginx 示例和两客户端资源实测 | 当前执行环境无容器引擎。真实 DNS/TLS、安全组、公网实例及正式 PR 待授权和上机 |
| P2 帧偏移 | 20 段独立语音运行裁剪和补零时移，验证包周期效应 | 未增加盲同步搜索或发布增强版 |
| 回归 | 阶段一默认 0.28 的 246 条关键指标与第二阶段与原始记录一致，另有 Python、前端和 Chromium 日志 | 通过结果限于本报告记载的环境与数据 |

## 交付导航

- [第一阶段实验和产物](docs/experiments.md)
- [第二阶段稳定版说明](docs/A046_progress_stage2.md)
- [论文对齐矩阵](PAPER_REPRODUCTION_MATRIX.md)
- [实验指标和逐条结果](docs/stage3/EXPERIMENT_RESULTS.md)
- [成员 A 接入及数据恢复](docs/stage3/MEMBER_A_HANDOFF.md)
- [Linux 和华为云交接](docs/stage3/DEPLOYMENT.md)


Windows 本地第三阶段已整合，实际测试结果与可选依赖限制见 [Windows 验证](docs/WINDOWS_VALIDATION.md)。成员 B 分支为 `feature/baseline-system-B`，成员 A 分支为 `feature/discretewm-model-A`；本次不 push、不合并成员 A。
