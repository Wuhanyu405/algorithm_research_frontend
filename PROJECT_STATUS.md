# A046 第四阶段状态

2026 年 12 月 18 日，归档版本 `a046-stage4-v4.0.0`。阶段三冻结包 SHA-256 为 `a9f3a05b947e3458d0ed991edcff64126c4feef5c2c94ca26140ed756114aaa8`。第四阶段工程在独立副本开发，`watermark/baseline.py` 与 `watermark/api.py` 保留阶段三字节。

| 模块 | 状态 | 验收依据与边界 |
| --- | --- | --- |
| 数据精确恢复 | 已完成 | 正式 200 段、训练 642 段逐成员通过 WAV、PCM、采样规格和原始字节哈希。与原 dev-clean 共同审计 902 段，未发现说话人或内容重复。独立发布 10 分钟训练包和验证包。Windows 命令已提供，实际执行环境为 Linux |
| 学习型研究 | 已完成原理实验 | CPU 540 步、三阶段权重、432 次实际 PCM16 回读、120 次载波消融。固定种子干净 60/60，20 dB 下 55/60。盲位置准确率有限，关闭载波后 0/60 |
| 正式模型接入 | 接口就绪，正式模型待交接 | 成员 A 入口及配置已运行到缺权重退出。正式权重、实际模型结果及盲检测指标待补 |
| WavMark 匹配对照 | 已完成 | 12 位独立说话人，336 组配对。报告计划恢复率、条件恢复率及覆盖。公开低层接口的无水印存在性指标不可测 |
| 裁剪同步研究 | 已完成离线研究 | 主要独立受损试验由 20/280 提升至 241/280。随机裁剪补扫由 0/40 提升至 35/40，40 个无水印对照均未误接收。大规模误报率和在线部署仍待验证 |
| 部署 | Linux 本地实测完成 | CPU 干净环境、静态构建、Waitress、Nginx 本地 TLS、浏览器同源/跨域、限流与结果过期机制。公网 ECS、老师 HTTPS 页面、容器、系统级 systemd、Windows 和 ARM 未实测 |
| 复查及交付 | 源码、结果和增量归档 | 代码回归、双 ZIP 完整校验和逐条实验复核证据见 `docs/stage4/logs`。大规模官方 WAV 通过恢复脚本或独立语料包交付 |
| 报告 | 阶段素材已完成 | 论文模块、成功与失败案例、中文图表、统计 CSV 以及阶段边界清单。小组最终报告和成员 A 正式结果待补 |

入口 [STAGE4_README.md](STAGE4_README.md) · [RESUME_TASKS.md](RESUME_TASKS.md) · [REPORT_MATERIALS.md](docs/stage4/REPORT_MATERIALS.md)


## Windows Stage 3 integration history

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
