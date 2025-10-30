# DEVE_LOG

本项目为中国象棋 AI（Alpha-Beta++ + 学习排序/调参）的演示工程骨架与原型实现，包含：规则与搜索引擎、评估函数、轻量学习调参、UI 演示与实验脚本。本文档说明目录结构、各文件作用、当前实现、占位模块、运行方式、后续扩展与创新点。

## 1. 目录总览（demo/ChineseChessAI/）
- main.py：命令行入口，调用引擎进行一次决策并输出 UCCI 走子与性能统计
- run_ui.py：UI 入口（Tkinter），人机对弈演示
- run_experiments.py：小型消融实验脚本（对战+速度统计）
- README.md：项目说明（简版）
- requirements.txt：依赖清单（最小化，仅 numpy 与 pygame 占位）
- .gitignore：忽略配置
- config/
  - base_config.py：棋盘尺寸等基础常量
  - search_config.py：搜索参数与功能开关（MAX_DEPTH、USE_TT、USE_LMR、USE_KILLER_MOVES、USE_HISTORY 等）
  - learning_config.py：学习相关配置（预留）
  - ui_config.py：UI 配置（预留）
- src/
  - engine/
    - __init__.py：封装 ChessEngine（持有 Board 与 Searcher）
    - board.py：棋盘与规则（局面表示、合法走子生成、被将检测、Zobrist 哈希）
    - search/
      - search_strategy.py：策略工厂；Alpha-Beta 初始化时自动尝试加载调参权重
      - alpha_beta.py：Alpha-Beta++ 主体（迭代加深、TT、静态搜索、LMR/历史/杀手、排序）
      - mcts.py：MCTS 占位（预留扩展）
    - evaluation/
      - static_eval.py：基础子力评估（纯材料分）
      - stage_eval.py：分期评估（王安全/士象/兵结构/机动性/被蹩）
      - see.py：SEE（静态交换评估，含“炮一屏吃”），MVV-LVA 捕捉排序
    - utils/
      - transposition_table.py：置换表（深度优先替换、dict 简实现）
      - performance_counter.py：性能计数器（节点数、q_nodes、TT命中、剪枝、NPS、耗时）
  - learning/
    - tuner.py：轻量黑盒调参（ES 版 CMA 思路）；输出权重到 res/models/light_mlp/
    - data/ 与 model/：数据与模型占位（后续可扩展）
  - ui/
    - tk_gui.py：Tkinter 棋盘 UI（可视化人机对弈）
    - mychess_adapter.py：MyChess UI 适配器骨架（UCCI 协议对接）
  - common/
    - constants.py：颜色/棋子类型/材料分/UCCI 转换等常量与工具
- res/
  - images/：贴图占位
  - datasets/：数据占位
  - models/
    - light_mlp/
      - stage_eval_weights.json：调参产出的评估权重（若存在，搜索器会自动加载）
- output/
  - logs/、experiments/：运行日志与实验结果目录（占位）
- tests/
  - unit_tests/test_see.py：SEE 单元测试（炮隔子吃、亏损吃、等价交换）
- docs/
  - design_docs/structure_design.md：工程结构设计文档

## 2. 当前功能清单
- 规则与局面
  - 9x10 棋盘，UCCI 坐标（a0..i9），Zobrist 哈希；
  - 合法走子生成：车/马（马腿）/炮（隔子捕捉）/象（象眼/不过河）/士（宫内斜步）/兵（过河规则）/将（宫内一步、飞将对脸）；
  - 被将检测：含飞将、车炮直线威胁、马腿/象眼/兵方向。
- 搜索引擎（Alpha-Beta++）
  - 迭代加深、Transposition Table（EXACT/LOWER/UPPER）、静态搜索（只展开吃子，SEE<0 捕捉跳过）；
  - 走法排序：TT 首选 + 捕捉(MVV-LVA + SEE) + 杀手 + 历史；
  - LMR（晚期走法缩减）：非捕捉、非将军、较晚展开节点适用；
  - 性能统计：nodes、q_nodes、TT 命中/截断、beta 截断数、估算剪枝量、NPS、耗时；
  - 配置化开关：search_config.USE_LMR、USE_KILLER_MOVES、USE_HISTORY、MAX_DEPTH。
- 评估函数（StageEvaluator）
  - 分期评估：按非兵子力剩余比例估计开-残局，相位线性插值；
  - 王安全：士/象完整性加分；宫内将周围 8 格被攻惩罚（开局权重更大）；
  - 兵结构：过河兵数与兵前进程度（残局权重更大）；
  - 机动性：车/马/炮的伪合法步数加分；
  - 被蹩：马腿被占、象眼被占的惩罚（按腿/眼数累计）。
- 学习/调参
  - tuner.py：全权重向量黑盒调参（(1+λ)-ES），适应度=vs 纯子力引擎的小规模胜率；
  - 权重落盘：res/models/light_mlp/stage_eval_weights.json；search_strategy 自动加载。
- UI 与实验
  - Tkinter 棋盘：demo/ChineseChessAI/run_ui.py 可视化对弈；
  - MyChess 适配器：UCCI 协议骨架，便于后续与外部 UI 对接；
  - 实验脚本：run_experiments.py 跑 small 循环赛，输出胜/和/负、平均 NPS/TT 命中。
- 单测
  - SEE 三组关键案例都通过。

## 3. 占位/待完善模块
- src/engine/search/mcts.py：MCTS 占位；
- src/learning/model/light_mlp.py 与 deep_model.py：学习模型占位（走法排序或价值网络后续可扩展）；
- src/learning/trainer.py、data_loader.py、self_play.py：训练与数据模块占位（现用黑盒调参代替）；
- src/ui/mychess_adapter.py：已给 API 骨架，待对接真实 MyChess UI 事件；
- utils/transposition_table.py：dict 版 TT，后续可换定长哈希桶与替换策略；
- evaluation：尚未包含“纵线/河界控制”“炮架”等高阶棋感（下节列入扩展计划）。

## 4. 运行方式（Windows 示例）
- 人机对弈（UI）
  ```bash
  python demo/ChineseChessAI/run_ui.py
  ```
- 命令行单步决策
  ```bash
  python demo/ChineseChessAI/main.py --strategy alpha_beta
  ```
- 调参（建议长跑版；首次可先 fast）
  ```powershell
  $env:PYTHONPATH="demo/ChineseChessAI;demo/ChineseChessAI/src"
  python demo/ChineseChessAI/src/learning/tuner.py --iterations 10 --lambda_ 6 --games 8 --depth 2
  ```
  输出：demo/ChineseChessAI/res/models/light_mlp/stage_eval_weights.json（引擎将自动加载）。
- 消融实验（示例）
  ```bash
  python demo/ChineseChessAI/run_experiments.py --games 6 --depth 3
  ```
- 修改搜索深度与功能开关
  - 文件：demo/ChineseChessAI/config/search_config.py
  - 例如：MAX_DEPTH=3（开发默认），或禁用 USE_LMR/USE_KILLER_MOVES/USE_HISTORY 做消融。

## 5. 基线与观测（样例）
- D3（分期评估启用、机动性/被蹩特征）
  - 约 ~0.8–1.6 s/步（机器差异）；NPS 数千级；
- D4（分期评估启用）
  - 约 ~2.5–3.0 s/步；
- 注：评估更复杂→NPS 下降属预期；棋感（稳定性与选择质量）增强。可通过 run_experiments.py 与自对弈胜率进行对比展示。

## 6. 后续扩展计划
- 评估函数（棋感优先）
  - 纵线/河界控制：关键线掌控、将帅正线压力；
  - 炮架识别：炮+垫子形成的威胁结构奖励（含对宫门/将线的压制）；
  - 机动性细化：R/N/C 区分权重，加入“受控格数”而非仅可走步数；
  - 王安全细化：面将潜在风险、车炮对宫门压力、空间/遮挡特征；
- 学习模块
  - 正式化 CMA-ES 或网格/贝叶斯优化调参；
  - 引入轻量学习排序（policy 先验）混合排序；
  - 自对弈对局采样与赛程管理，形成“权重→对弈→评估→更新”的自动循环；
- UI 与生态
  - 与 MyChess 真 UI 对接（mychess_adapter.py 已提供 API）；
  - 增加走子高亮、提示、悔棋、导出棋谱（UCCI 序列）；
- 性能微调（锦上添花）
  - TT 桶化与替换策略（Depth Preferred + 时间戳）；
  - LMR/排序参数调参；
  - 捕捉/静搜生成优化、历史启发归一化。

## 7. 创新点（课程相关性）
- 炮感知 SEE + 捕捉排序：针对中国象棋“炮隔子吃”的特殊性改造 SEE，配合 MVV-LVA，显著降低亏损捕捉扩展噪声，提升静搜与主搜索效率；
- 中国象棋专属分期评估：王安全（宫门/士象/环攻）、兵结构（过河与推进）、马腿/象眼被蹩、机动性（R/N/C）等多特征的阶段性线性混合；
- 轻量学习自动调参：将多达十余个评估权重视为黑盒向量，采用 ES（可切换 CMA-ES）做自对弈胜率驱动的自动化调参，替代纯手工调权；
- 可配置消融与性能计数：USE_LMR/USE_KILLER/USE_HISTORY 等开关与节点/NPS/TT 命中等统计，直观展示复杂度与效率改进；
- 模块化工程与 UCCI 协议解耦：引擎（src/engine/）与 UI（src/ui/）通过 UCCI 串联，便于替换 UI/策略/评估/学习模块，满足“核心算法需自研”的要求。

## 8. 已知限制与注意事项
- 调参器运行依赖较多对局与时间，建议先用 --fast 生成权重，再做长跑；
- tuner.py 运行需确保 Python 可找到 config 包：推荐命令前设置
  ```powershell
  $env:PYTHONPATH="demo/ChineseChessAI;demo/ChineseChessAI/src"
  ```
- 当前评估权重为初始/快速调参结果，正式报告建议使用更大样本/更长迭代得到的权重并记录对弈胜率与统计。

---
如需我将“纵线/河界控制 + 炮架”快速补到评估函数，并跑一版新的调参与消融，请告诉我；我会在不破坏现有接口的前提下增量提交，并提供图表建议与实验配置模板。
