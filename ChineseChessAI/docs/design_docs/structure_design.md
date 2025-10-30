# 中国象棋AI项目规范化目录结构设计
## 一、核心设计原则
1. **模块化分层**：按“功能职责”拆分目录，避免代码混放，便于定位与Debug；  
2. **可扩展性**：预留“深度学习训练”“多智能体对战”等后续功能入口，支持策略切换；  
3. **工程规范**：区分“源码”“配置”“输出”“文档”，符合工业级项目结构，降低协作成本；  
4. **环境隔离**：通过目录划分“开发依赖”与“运行产物”，避免编译结果污染源码。


## 二、完整目录结构（带功能说明与文件示例）
```
ChineseChessAI/                  # 项目根目录
├─ .gitignore                    # Git忽略文件（如venv/、__pycache__/、*.log）
├─ README.md                     # 项目总说明（功能介绍、环境配置、启动命令）
├─ requirements.txt              # 依赖库清单（如torch==2.0.1、numpy==1.24.3、pygame==2.5.2）
├─ main.py                       # 项目入口（支持选择策略：经典搜索/混合策略/深度学习）
├─ config/                       # 配置文件目录（统一管理参数，便于修改）
│  ├─ base_config.py             # 基础配置（棋盘大小、棋子价值、搜索深度等固定参数）
│  ├─ search_config.py           # 搜索算法配置（α-β剪枝参数、TT表大小、静态搜索阈值）
│  ├─ learning_config.py         # 轻量学习配置（模型路径、训练轮次、batch_size等）
│  └─ ui_config.py               # UI配置（窗口大小、棋子贴图路径、字体样式）
├─ src/                          # 核心源码目录（所有自研代码，按功能拆分）
│  ├─ engine/                    # 引擎核心（搜索+评估，项目核心模块）
│  │  ├─ __init__.py             # 模块初始化（导出关键类/函数，如AlphaBetaEngine）
│  │  ├─ board.py                # 棋盘与局面管理（棋子表示、合法走子生成、局面哈希）
│  │  ├─ search/                 # 搜索算法模块（经典搜索+预留深度学习接口）
│  │  │  ├─ __init__.py
│  │  │  ├─ alpha_beta.py        # 经典搜索：α-β剪枝、PVS、迭代加深
│  │  │  ├─ mcts.py              # 预留：蒙特卡洛树搜索（后续可扩展）
│  │  │  └─ search_strategy.py    # 策略切换接口（统一搜索入口，支持选择算法）
│  │  ├─ evaluation/             # 评估函数模块（静态评估+轻量学习辅助）
│  │  │  ├─ __init__.py
│  │  │  ├─ static_eval.py       # 静态评估（子力价值、位置分、中国象棋专属特征）
│  │  │  ├─ stage_eval.py        # 分期评估（开局/中局/残局动态权重）
│  │  │  └─ see.py               # 静态交换评估（炮感知SEE、MVV-LVA捕捉排序）
│  │  └─ utils/                  # 引擎工具（置换表、性能统计等）
│  │     ├─ __init__.py
│  │     ├─ transposition_table.py# 置换表（TT表，支持Depth Preferred替换策略）
│  │     └─ performance_counter.py# 性能统计（NPS、剪枝率、TT命中率）
│  ├─ learning/                  # 轻量学习模块（支持训练+推理，预留模型切换）
│  │  ├─ __init__.py
│  │  ├─ data/                   # 数据处理（棋谱加载、自对弈数据生成）
│  │  │  ├─ __init__.py
│  │  │  ├─ data_loader.py       # 数据加载（读取人类棋谱/自对弈数据，生成训练样本）
│  │  │  └─ self_play.py         # 自对弈数据生成（调用引擎生成高质量对局）
│  │  ├─ model/                  # 模型定义（轻量模型+预留深度学习模型接口）
│  │  │  ├─ __init__.py
│  │  │  ├─ light_mlp.py         # 轻量模型：2层MLP（走法排序/评估权重调参）
│  │  │  └─ deep_model.py        # 预留：深度学习模型（如残差网络，后续可扩展）
│  │  ├─ trainer.py              # 模型训练（支持监督学习/TD学习，生成训练权重）
│  │  └─ inferencer.py           # 模型推理（加载预训练权重，辅助搜索/评估）
│  ├─ ui/                        # UI模块（复用MyChess UI基础，适配自研引擎）
│  │  ├─ __init__.py
│  │  ├─ window.py               # 窗口管理（初始化窗口、事件监听）
│  │  ├─ board_render.py         # 棋盘渲染（绘制棋盘、棋子、走法提示）
│  │  └─ interaction.py          # 交互逻辑（鼠标点击走子、AI思考动画）
│  └─ common/                    # 通用工具模块（跨模块复用功能）
│     ├─ __init__.py
│     ├─ constants.py            # 全局常量（棋子类型、走法方向、局面状态定义）
│     ├─ logger.py               # 日志工具（记录Debug信息、实验结果）
│     └─ utils.py                # 通用工具函数（如坐标转换、配置读取）
├─ res/                          # 资源目录（非代码资源，如贴图、棋谱、预训练模型）
│  ├─ images/                    # 图像资源（棋子贴图、棋盘背景）
│  │  ├─ red/                    # 红方棋子贴图（车、马、炮等）
│  │  └─ black/                  # 黑方棋子贴图
│  ├─ datasets/                  # 数据集（人类棋谱、自对弈数据）
│  │  ├─ human_games/            # 人类大师棋谱（如KGS中国象棋数据集，用于训练）
│  │  └─ self_play_games/        # 自对弈生成的数据（按日期划分，如20241030/）
│  └─ models/                    # 预训练模型权重（按模型类型划分，支持加载切换）
│     ├─ light_mlp/              # 轻量MLP模型（如move_ordering_model.pth）
│     └─ deep_model/             # 预留：深度学习模型权重（后续扩展）
├─ output/                       # 输出目录（编译产物、实验结果、日志，自动生成）
│  ├─ logs/                      # 日志文件（按日期命名，记录训练/对战日志）
│  │  └─ 20241030_training.log   # 示例：训练日志（含损失、准确率等）
│  ├─ experiments/               # 实验结果（对比实验数据、性能统计图表）
│  │  ├─ alpha_beta_vs_learning/ # 示例：经典搜索vs混合策略的胜率对比
│  │  └─ performance_stats/      # 性能统计（NPS、剪枝率折线图）
│  └─ build/                     # 编译产物（若用C++扩展，存放.so/.pyd文件；Python项目可忽略）
├─ tests/                        # 测试目录（单元测试+集成测试，保障代码正确性）
│  ├─ unit_tests/                # 单元测试（测试单个模块/函数）
│  │  ├─ test_board.py           # 测试局面生成、合法走子
│  │  ├─ test_alpha_beta.py      # 测试α-β剪枝、剪枝率计算
│  │  └─ test_see.py             # 测试炮感知SEE的交换准确性
│  └─ integration_tests/         # 集成测试（测试模块协同，如引擎+UI对接）
│     ├─ test_engine_ui.py       # 测试引擎与UI的交互（走子同步、思考动画）
│     └─ test_strategy_switch.py # 测试策略切换（α-β/混合策略切换是否正常）
└─ docs/                         # 文档目录（便于后续维护、Debug、协作）
   ├─ design_docs/               # 设计文档（模块设计、接口说明）
   │  ├─ engine_design.md        # 引擎设计文档（搜索流程、评估函数逻辑）
   │  └─ learning_design.md      # 学习模块设计文档（数据流程、模型结构）
   ├─ api_docs/                  # 接口文档（关键函数/类的参数、返回值说明）
   │  ├─ search_api.md           # 搜索接口说明（如alpha_beta函数参数）
   │  └─ model_api.md            # 模型接口说明（如inferencer.predict参数）
   └─ debug_guide.md            # Debug指南（常见问题定位方法，如剪枝率异常排查）
```


## 三、关键接口设计（支持策略切换与功能扩展）
### 1. 搜索策略切换接口（`src/engine/search/search_strategy.py`）
- **核心作用**：统一搜索入口，支持“经典搜索（α-β）”“混合策略（α-β+轻量学习）”“后续扩展MCTS/深度学习”，无需修改其他模块代码。  
- **示例代码框架**：
  ```python
  from src.config import search_config
  from .alpha_beta import AlphaBetaSearch
  from .mcts import MCTSSearch  # 预留接口

  class SearchStrategy:
      @staticmethod
      def get_searcher(strategy_type: str = None):
          """
          获取搜索器实例，支持策略切换
          :param strategy_type: 策略类型（'alpha_beta'/'hybrid'/'mcts'，默认读配置）
          :return: 搜索器实例（统一实现search()方法）
          """
          strategy = strategy_type or search_config.DEFAULT_STRATEGY
          if strategy == 'alpha_beta':
              return AlphaBetaSearch(
                  depth=search_config.MAX_DEPTH,
                  use_tt=search_config.USE_TT
              )
          elif strategy == 'hybrid':
              # 混合策略：α-β + 轻量学习排序
              from src.learning.inferencer import MoveOrderInferencer
              return AlphaBetaSearch(
                  depth=search_config.MAX_DEPTH,
                  use_tt=search_config.USE_TT,
                  move_orderer=MoveOrderInferencer(
                      model_path=search_config.LEARNING_MODEL_PATH
                  )
              )
          elif strategy == 'mcts':
              # 预留：后续扩展MCTS
              return MCTSSearch(
                  sim_count=search_config.MCTS_SIM_COUNT
              )
          else:
              raise ValueError(f"不支持的搜索策略：{strategy}")
  ```
- **使用方式**：在引擎初始化时调用`SearchStrategy.get_searcher()`，后续搜索逻辑无需关注具体策略，如：
  ```python
  # 在src/engine/__init__.py中
  from .search.search_strategy import SearchStrategy
  from .board import Board

  class ChessEngine:
      def __init__(self, strategy_type=None):
          self.board = Board()
          self.searcher = SearchStrategy.get_searcher(strategy_type)  # 统一入口
      
      def get_best_move(self):
          # 调用搜索器，无需关注具体策略
          return self.searcher.search(self.board)
  ```

### 2. 轻量学习训练/推理接口（`src/learning/trainer.py`与`inferencer.py`）
- **训练入口**：支持生成自对弈数据、训练模型、保存权重，后续可扩展深度学习训练逻辑。  
  示例：`trainer.py`的`train()`函数，读取`learning_config.py`的参数，支持选择“走法排序模型”或“评估权重调参模型”。  
- **推理入口**：`inferencer.py`的`predict()`函数，加载预训练权重，输出“走法概率”或“评估修正值”，无缝对接搜索/评估模块（如混合策略中的走法排序）。  
- **预留扩展**：`src/learning/model/deep_model.py`预留残差网络接口，后续若需升级深度学习模型，仅需实现该类并修改配置文件中的`MODEL_TYPE`，无需改动引擎核心逻辑。


## 四、目录使用规范（保障协作与维护）
1. **源码管理**：  
   - 所有自研代码必须放在`src/`下，按模块划分，禁止跨模块乱引（如`ui/`不直接引用`engine/search/`的内部函数，需通过`ChessEngine`接口调用）；  
   - 新增功能时，优先在对应模块下新建文件（如新增“多智能体对战”，在`src/engine/`下新建`multi_agent.py`）。

2. **配置管理**：  
   - 所有可调整参数（如搜索深度、模型路径）必须放在`config/`下，禁止在代码中写死（如`max_depth = search_config.MAX_DEPTH`）；  
   - 修改策略（如切换“经典搜索”到“混合策略”），仅需修改`search_config.py`的`DEFAULT_STRATEGY = 'hybrid'`，无需改代码。

3. **输出管理**：  
   - 训练生成的模型权重自动保存到`res/models/`，按模型类型+日期命名（如`light_mlp_20241030.pth`）；  
   - 实验日志、性能统计结果自动保存到`output/`，便于后续分析（如对比不同策略的NPS差异）。

4. **测试与Debug**：  
   - 新增功能后，需在`tests/`下补充对应测试用例（如修改`see.py`后，运行`test_see.py`验证准确性）；  
   - Debug时，通过`src/common/logger.py`记录关键信息（如搜索深度、TT命中率），日志文件保存到`output/logs/`，避免print泛滥。


## 五、后续扩展路径（基于当前结构）
1. **添加MCTS搜索**：  
   - 在`src/engine/search/mcts.py`中实现MCTS核心逻辑，在`search_strategy.py`中添加`'mcts'`策略分支，修改`search_config.py`的`DEFAULT_STRATEGY`即可切换，无需改动其他模块。

2. **升级深度学习模型**：  
   - 在`src/learning/model/deep_model.py`中实现残差网络，修改`learning_config.py`的`MODEL_TYPE = 'deep'`和`MODEL_PATH`，`inferencer.py`自动加载新模型，引擎通过“混合策略”接口无缝使用。

3. **新增多智能体对战**：  
   - 在`src/engine/`下新建`multi_agent.py`，调用`ChessEngine`实例化多个AI玩家，通过`board.py`管理多局对战，结果输出到`output/experiments/multi_agent/`，结构清晰且不影响现有功能。
