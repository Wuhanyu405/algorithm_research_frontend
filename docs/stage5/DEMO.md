# Stage 5 演示与发布

Windows 本地默认运行 `start_demo_local.bat`，等待两个终端均启动后访问 http://127.0.0.1:5173 。分别在两个终端按 Ctrl+C 正常退出。首次安装依赖参见仓库 README。后端只监听本地 8000。

A046 提供默认 DCT-QIM 基线、可选的 8/32 位裁剪同步恢复研究入口及成员 A 模型选择。同步搜索最多 8 秒，报告保留候选、校验及搜索耗时；低置信度或校验未通过时结果不能视为恢复成功。成员 A 正式权重须独立验收，未配置时返回明确错误；TinySpectralVQ 属于 B 的离线研究。

Linux 私有发布：在 Windows 构建生产静态目录，使用 `deploy.stage4.build_frontend` 的 `--endpoint http://127.0.0.1:18046/api/process`，将经过审查的 Git 源码和 `dist` 打包传至目标机。核验可信主机指纹并配置 SSH 公钥认证后，在已授权 Ubuntu 目标机用 `sudo sh algorithms/group_a046_discretewm/deploy/stage5/install_ecs.sh RELEASE_TAR SHA256 RELEASE_ID` 初始化独立环境及非 root systemd 服务。该脚本只使用免费基础软件并监听 127.0.0.1:8000。查看 `systemctl status a046-watermark` 和 `journalctl -u a046-watermark`。旧版发布目录保留备查。

本机 PowerShell 运行 `scripts/start_cloud_demo.ps1 -Server <EIP> -User <SSH_USER> -KeyFile <PATH>`；仅转发本机 18046，自动检查云端就绪并打开浏览器。Enter 关闭该隧道。也可直接运行 `scripts/start_ssh_tunnel.ps1`（同参数），手动打开 http://127.0.0.1:18046 ，Ctrl+C 退出。必须先从可信渠道核验并保存该服务器主机公钥；脚本严格校验，不自动接受未知密钥。

目标机的基础检查和 HTTP 验证见 `deploy.stage4.preflight`、`deploy.stage4.verify_http`。实际部署状态、测试与指标以实测交付报告为准。