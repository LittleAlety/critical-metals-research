# 下一次继续执行

本批完整结论见CHEMICAL_IDENTITY_RECOVERY_REPORT.md。不要重复提交pilot 5407878/5407879。先通过hpc doctor，再查询队列、sacct、输出；不得取消uer_v1_2的其他作业。

工作目录：~/project/ct_sccs_v1_1/pilot_La 与 pilot_Lu；文件名La_LI_ML3_outer_v0和Lu_LI_ML3_outer_v0。取回.out、.timing.txt和Slurm日志，记录SCF迭代/峰值内存/墙时/CPUTime；按原始输入SHA核对身份。它们没有优化也没有频率，不可宣称稳定几何。

依次复算：audit_recovery.py、reconcile_numerics.py；运行pytest tests/ct_sccs_v1_1 tests/ct_sccs。历史文件保持不动。G19/G20/G22/G24仍关，禁止放大生产。尚未执行WP不得关闭。

现有独立来源仅提供计算模板和Eu/TODGA配位证据，不能据此声称La/Lu LI/LII独立基准通过。数学界限的遗漏配分比上界尚未独立获得，不得认证预测方向。
