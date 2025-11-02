DEFAULT_STRATEGY = 'alpha_beta'
MAX_DEPTH = 3
USE_TT = True
LEARNING_MODEL_PATH = 'res/models/light_mlp/move_ordering_model.pth'
MCTS_SIM_COUNT = 200

USE_LMR = True
USE_KILLER_MOVES = True
USE_HISTORY = True

USE_POLICY_NET_ORDERING = False
POLICY_NET_DEVICE = 'cpu'
POLICY_NET_ARCH = 'resnet'
POLICY_NET_PATH = 'res/models/policy/policy_net_resnet_v3.pth'
