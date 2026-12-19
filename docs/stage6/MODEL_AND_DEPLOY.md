# A046 第六阶段模型与发布说明

默认 DCT-QIM 保持独立 CPU 环境。Stage1 两步工程权重为真实 A 模型的初步联调权重。它可以产生 PCM16 WAV 与预测位串，可能无法恢复水印；不具备正式训练效果。正式评估需匹配独立 SHA256、源代码 revision、格式版本 1、Stage2、正训练步数及 `manipulator_trained=true`。保留 Work 评估的 fixed/localized、真实失败统计与匹配分组，`--checkpoint-role smoke` 与 `formal` 结果不得合并。

## 真实模型（独立神经环境）

取得并核验 A 源码和权重，设置 `PYTHONPATH` 为 A 源码根目录及 B 算法目录。`DISCRETEWM_DEVICE=cpu` 或 `cuda`；`TORCH_FORCE_WEIGHTS_ONLY_LOAD=1`。用同一解释器在 B 算法目录执行：

```text
python -m deploy.stage4.probe_model --wav <24k_mono_pcm16.wav> --checkpoint <weight.pt> --sha256 <verified_hash> --reviewed-source --checkpoint-role smoke --width 8 --position-mode fixed --out <result.json> --wav-out <marked.wav>
```

正式权重使用 `--checkpoint-role formal`；评估命令还须加 `--checkpoint-sha256` 和 `--model-revision`。任何 mismatch 返回真实预测，probe 返回退出码 2。根据 `configs/stage5_matched.json` 与 `configs/stage5_timing.json` 运行正式评估，保留真实失败。不要将权重、完整语料或结果 WAV 上传 Git。

HTTP 默认基线，无模型配置时拒绝 A 请求。工程联调模式单独配置服务端 `A046_SMOKE_CHECKPOINT_PATH` 与 `A046_SMOKE_CHECKPOINT_SHA256`，运行神经解释器；网页选「成员 A Stage1 工程联调」，使用最长 8 秒的 24 kHz 单声道 PCM16 WAV。报告包含 checkpoint_role=smoke、实际位串、BER 和真实文件，即使不完整恢复也保留。正式模式需单独设置 `A046_CHECKPOINT_PATH`、`A046_CHECKPOINT_SHA256`、`A046_MODEL_REVISION`，仍遵守严格 WAV 回读校验。不得把 Stage1 路径用于正式模式。

## Windows 与 Linux 发布

Windows 本地使用 `start_demo_local.bat`，已有环境不用重复安装。Ubuntu 22.04 用 `deploy/stage5/install_ecs.sh`、独立 Python venv、非 root a046 用户、systemd，服务仅绑定 127.0.0.1:8000；同源静态构建的 API endpoint 为 `http://127.0.0.1:18046/api/process`。发布前 `.gitattributes` 强制所有 .sh 使用 LF，必须检查归档中真实字节、SHA256、Bash 语法。Ubuntu Python 3.10 基础 wheel 采用 `--only-binary=:all:`。SSH 仅在可信 ED25519 主机指纹验证后使用 `scripts/start_cloud_demo.ps1` / `scripts/start_ssh_tunnel.ps1`。禁止公网 Web 监听。应用 WAV 上传限额 5 MiB，服务允许很小的传输超额以返回 HTTP 413 JSON，极端超限仍可能提前被网络层拒绝。