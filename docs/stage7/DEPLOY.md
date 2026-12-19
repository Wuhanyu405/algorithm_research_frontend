# 第七阶段运行说明

CPU 基线仍使用原 Python 环境、start_demo_local.bat、pnpm 锁。B 的同步恢复为研究模式。云端使用 release 包与 deploy/stage5/install_ecs.sh，Ubuntu 独立 CPU venv、非 root a046、systemd、127.0.0.1:8000；SSH 公钥严格核验后使用 scripts/start_cloud_demo.ps1，18046 本地端口转发。

A Stage2 权重由成员 A 交接包取得，源代码固定 3acd44666656dcbb31a2a67f042bea5dbe8c8d29，stage2.pt SHA256 df42f51be7ccbcb67aa6ea80b9ae86dae6d609f399e54bf34d9adee0649e6129。先校验交接清单、权重和源码，使用独立神经解释器，PYTHONPATH 指向固定 A 源码和 B 算法目录，TORCH_FORCE_WEIGHTS_ONLY_LOAD=1。正式服务设置 A046_CHECKPOINT_PATH、A046_CHECKPOINT_SHA256、A046_MODEL_REVISION；Stage1 另设 A046_SMOKE_CHECKPOINT_PATH/SHA256，可不配置。严格回读保持原验收条件；研究诊断允许输出真实失败 WAV 与 BER，且通过正式 checkpoint gate。正式模型有真实训练记录，但独立测试仍有恢复失败。

Work Stage6 正式评估使用 configs/stage6_formal_minimal.json，匹配分析可用 --verify-formal-receipts、--reference-sha256 校验双模式相同来源和冻结 reference CSV；stage1 工程配置单独使用 smoke。不要合并阶段结果或发布完整权重/语料。
