# des.md — 知识来源与引用说明（demo/ChineseChessAI）

本文件说明本项目中各模块的知识来源、参考资料与自研实现占比（估算），并给出明确的引用清单与合规声明。

概览
- 项目目标：在课程范围内实现一个中国象棋 AI，引擎以 Alpha-Beta++ 为核心，叠加中国象棋专属启发式与轻量学习调参；支持可视化 UI 与消融实验。
- 实施策略：充分参考经典搜索与 AlphaZero/MuZero 的思路，但核心代码（棋规、搜索、评估、调参、UI）均为本项目自研实现；开源仓库用于工程与流程启发，未直接拷贝核心代码。

一、论文来源（paper/）
- paper/Mastering the Game of Go without Human Knowledge.pdf（AlphaGo Zero, Nature 2017）
  - 启发：自我对弈、策略-价值评估、迭代式改进与模型管理的思想框架。
  - 实际使用：概念层参考；本项目未实现基于深度网络的 MCTS/SL/RL 训练流程。
- paper/Mastering Chess and Shogi by Self-Play with a General Reinforcement Learning Algorithm.pdf（AlphaZero, 2017）
  - 启发：统一管线（self/opt/eval）的工程分层与分布式训练理念。
  - 实际使用：工程结构与评测流程的概念参考（未复现实验）。
- paper/Mastering Atari, Go, Chess and Shogi by Planning with a Learned Model.pdf（MuZero, 2019/2020）
  - 启发：规划与学习结合的总体方向。
  - 实际使用：仅概念层参考；本项目未实现基于模型学习的规划（MuZero）。
- paper/2003.06212v1.pdf：同上（MuZero 版本存档）。

二、开源参考仓库（reference/）
- reference/ChineseChess-AlphaZero-distributed
- reference/Chess-Zero-nohistory
- reference/reversi-alpha-zero-master
- reference/MyChess-master

使用方式（均为概念/工程层参考）：
- 进程分工与管线：self/opt/eval 的组织方式与日志/模型管理思路（未直接复用其训练代码）。
- 实验与评测：对战评估、Elo/胜率的呈现方式。
- UI/规则参考：MyChess 仓库用于了解棋盘/走法与 UCCI 生态，但本项目棋规、走法生成、UI 代码为自研。

三、模块级来源与自研占比（估算）
- 引擎与搜索（alpha-beta 迭代加深/TT/静搜/LMR/历史/杀手）
  - 知识来源：经典棋类引擎公开资料与通行做法（含部分来自 AlphaZero 项目文档的工程启发）。
  - 自研实现：搜索框架与集成、剪枝判定、置换表、合法性自检、统计计数等全部由本项目编写。
  - 占比估算：知识参考 40%（算法思想），自研实现 60%。
- SEE + MVV-LVA 捕捉排序（含“炮隔子吃”）
  - 知识来源：棋类引擎通用 SEE/MVV-LVA 思想。
  - 自研实现：针对中国象棋的“炮一屏吃”“马腿/象眼/不过河”等规则重写攻击检测与交换序列，落地到静搜/排序。
  - 占比估算：参考 30%，自研 70%。
- 评估函数（StageEvaluator：王安全/士象/兵结构/机动性/被蹩 + 分期）
  - 知识来源：分期评估与“王安全/兵结构/机动性”作为通行特征的思想。
  - 自研实现：中国象棋语义的特征定义与计算（宫门环攻、过河兵、马腿/象眼、R/N/C 机动性计数）、权重体系与开残局混合。
  - 占比估算：参考 30%，自研 70%。
- 轻量学习调参（tuner.py，ES 版）
  - 知识来源：黑盒优化（CMA-ES/ES）的通用思想与自对弈胜率作为适应度的范式（AlphaZero 流程启发）。
  - 自研实现：参数向量化/对战评测/权重落盘/自动加载的整套管线与代码。
  - 占比估算：参考 30%，自研 70%。
- 棋规/合法走子（board.py）
  - 知识来源：象棋规则本身与 UCCI 生态。
  - 自研实现：局面编码、Zobrist、所有子力走子/判定与“飞将/河界/宫/炮屏/马腿/象眼”等细则。
  - 占比估算：参考 20%，自研 80%。
- UI（tk_gui.py + mychess_adapter.py）
  - 知识来源：通用棋盘 UI 思路、UCCI 协议。
  - 自研实现：Tk 可视化、适配器 API 签名与 UCCI 转换封装。
  - 占比估算：参考 10%，自研 90%。
- 自动加载权重/实验脚本
  - 知识来源：ChessZero 系项目对“最佳模型自动切换/对战评测”的工程习惯。
  - 自研实现：JSON 权重加载、实验脚本实现与统计输出。
  - 占比估算：参考 20%，自研 80%。

四、整体占比（粗估）
- 思想/算法/工程经验参考：约 35–45%（概念层，不含代码复用）。
- 本项目自研实现：约 55–65%（包括核心搜索/评估/调参/规则/UI/脚本的代码）。
- 代码复用情况：未直接拷贝所列参考仓库的核心实现代码；所有核心模块由本项目从零实现，部分接口/结构设计受参考项目启发。

五、与课程要求的契合
- 使用所学（搜索/MDP/RL/ML）：
  - 搜索：Alpha-Beta 剪枝 + LMR/历史/杀手/TT/静搜/SEE；
  - ML：用 ES 做权重黑盒调参；
  - 分析：配置化消融 + 性能计数（NPS/TT命中/剪枝）呈现复杂度改进。
- 外部资源使用声明：
  - 参考文献与仓库均已在上文列出；未直接复用其核心代码；
  - UI 采用标准库 Tkinter；
  - 若后续引入第三方库（如 cma）或外部棋谱数据，将在报告与代码中单独列出用途与许可。

六、创新点归纳
- 炮感知的 SEE 与捕捉排序融合：减少“亏损吃子”扩展噪声，提升静搜稳定性（中国象棋特有难点）。
- 中国象棋定制分期评估：王安全（宫门环攻/士象完整）、兵结构（过河/推进）、机动性/被蹩等特征组合，并可学习调参。
- 轻量学习自动调参：基于自对弈胜率的 ES 优化权重，替代手工调参；结合自动加载权重形成闭环。
- 配置化消融 + 性能计数：可一键对比 LMR/History/Killer/StageEval/StaticEval 等组合，量化速度与棋力的权衡。

七、引用清单（路径）
- 论文：
  - paper/Mastering the Game of Go without Human Knowledge.pdf
  - paper/Mastering Chess and Shogi by Self-Play with a General Reinforcement Learning Algorithm.pdf
  - paper/Mastering Atari, Go, Chess and Shogi by Planning with a Learned Model.pdf
  - paper/2003.06212v1.pdf
- 开源参考：
  - reference/ChineseChess-AlphaZero-distributed
  - reference/Chess-Zero-nohistory
  - reference/reversi-alpha-zero-master
  - reference/MyChess-master

如需更精细的占比（按文件行数/提交记录度量），我可以补充脚本统计“新增/修改行数”并结合模块映射给出量化表格，以便报告中展示。
