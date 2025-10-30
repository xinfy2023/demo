# ChineseChessAI (Demo Skeleton)

模块化中国象棋AI工程骨架：支持经典搜索（α-β++）与“轻量学习排序”，并预留MCTS/深度学习扩展接口。此仓库当前为演示结构与占位代码，便于后续实现与协作。

- 入口：`main.py`
- 配置：`config/`
- 引擎核心：`src/engine/`
- 学习模块：`src/learning/`
- UI适配：`src/ui/`（计划复用参考项目 MyChess 的UI/规则逻辑作为外壳）

## 快速开始（占位）
```bash
python main.py --strategy alpha_beta
```
