# 游戏配置文件

# 屏幕设置
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 600
FPS = 60

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 50, 50)
GREEN = (50, 205, 50)
BLUE = (50, 150, 255)
YELLOW = (255, 215, 0)
ORANGE = (255, 140, 0)
PURPLE = (148, 0, 211)
PINK = (255, 105, 180)
BROWN = (139, 69, 19)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)
SKY_BLUE = (135, 206, 235)
GRASS_GREEN = (124, 252, 0)

# 物理参数
GRAVITY = 0.5
AIR_RESISTANCE = 0.99
BOUNCE_COEFFICIENT = 0.7
FRICTION = 0.95

# 弹弓设置
SLINGSHOT_X = 150
SLINGSHOT_Y = 450
SLINGSHOT_MAX_PULL = 150
SLINGSHOT_POWER = 0.3

# 球的设置
BALL_TYPES = {
    'normal': {
        'color': RED,
        'radius': 15,
        'mass': 1,
        'bounce': 0.7,
        'name': '普通球'
    },
    'explosive': {
        'color': ORANGE,
        'radius': 18,
        'mass': 1.5,
        'bounce': 0.6,
        'explosion_radius': 100,
        'explosion_force': 15,
        'name': '爆炸球'
    },
    'split': {
        'color': PURPLE,
        'radius': 20,
        'mass': 1.2,
        'bounce': 0.65,
        'split_count': 5,
        'split_radius': 8,
        'name': '分裂球'
    }
}

# 障碍物设置
OBSTACLE_TYPES = {
    'wood': {
        'color': BROWN,
        'health': 100,
        'mass': 1,
        'friction': 0.8,
        'bounce': 0.3,
        'points': 100,
        'name': '木箱'
    },
    'stone': {
        'color': GRAY,
        'health': 300,
        'mass': 3,
        'friction': 0.9,
        'bounce': 0.2,
        'points': 300,
        'name': '石块'
    },
    'monster': {
        'color': GREEN,
        'health': 50,
        'mass': 0.8,
        'friction': 0.7,
        'bounce': 0.5,
        'points': 500,
        'name': '怪物'
    }
}

# 关卡设置
LEVELS = [
    {
        'name': '新手教程',
        'balls': [
            {'type': 'normal', 'count': 5}
        ],
        'obstacles': [
            {'type': 'wood', 'x': 700, 'y': 450, 'width': 80, 'height': 80},
            {'type': 'wood', 'x': 800, 'y': 450, 'width': 80, 'height': 80},
            {'type': 'monster', 'x': 750, 'y': 380, 'width': 60, 'height': 60}
        ],
        'star_thresholds': [500, 800, 1200]  # 1星, 2星, 3星
    },
    {
        'name': '石块挑战',
        'balls': [
            {'type': 'normal', 'count': 4},
            {'type': 'explosive', 'count': 1}
        ],
        'obstacles': [
            {'type': 'stone', 'x': 650, 'y': 450, 'width': 100, 'height': 100},
            {'type': 'wood', 'x': 800, 'y': 450, 'width': 80, 'height': 80},
            {'type': 'wood', 'x': 725, 'y': 370, 'width': 100, 'height': 50},
            {'type': 'monster', 'x': 725, 'y': 300, 'width': 60, 'height': 60}
        ],
        'star_thresholds': [800, 1500, 2500]
    },
    {
        'name': '分裂狂潮',
        'balls': [
            {'type': 'normal', 'count': 3},
            {'type': 'split', 'count': 2}
        ],
        'obstacles': [
            {'type': 'wood', 'x': 600, 'y': 450, 'width': 60, 'height': 60},
            {'type': 'wood', 'x': 700, 'y': 450, 'width': 60, 'height': 60},
            {'type': 'wood', 'x': 800, 'y': 450, 'width': 60, 'height': 60},
            {'type': 'wood', 'x': 650, 'y': 380, 'width': 60, 'height': 60},
            {'type': 'wood', 'x': 750, 'y': 380, 'width': 60, 'height': 60},
            {'type': 'monster', 'x': 700, 'y': 310, 'width': 60, 'height': 60}
        ],
        'star_thresholds': [1000, 2000, 3500]
    },
    {
        'name': '终极挑战',
        'balls': [
            {'type': 'normal', 'count': 3},
            {'type': 'explosive', 'count': 2},
            {'type': 'split', 'count': 2}
        ],
        'obstacles': [
            {'type': 'stone', 'x': 550, 'y': 450, 'width': 100, 'height': 100},
            {'type': 'stone', 'x': 750, 'y': 450, 'width': 100, 'height': 100},
            {'type': 'wood', 'x': 650, 'y': 450, 'width': 80, 'height': 80},
            {'type': 'wood', 'x': 590, 'y': 370, 'width': 80, 'height': 60},
            {'type': 'wood', 'x': 730, 'y': 370, 'width': 80, 'height': 60},
            {'type': 'monster', 'x': 500, 'y': 350, 'width': 50, 'height': 50},
            {'type': 'monster', 'x': 850, 'y': 350, 'width': 50, 'height': 50},
            {'type': 'monster', 'x': 670, 'y': 280, 'width': 60, 'height': 60}
        ],
        'star_thresholds': [1500, 3000, 5000]
    }
]

# 游戏状态
STATE_MENU = 'menu'
STATE_PLAYING = 'playing'
STATE_PAUSED = 'paused'
STATE_LEVEL_COMPLETE = 'level_complete'
STATE_LEVEL_SELECT = 'level_select'

# 字体设置
FONT_SIZE = {
    'title': 64,
    'subtitle': 48,
    'large': 36,
    'medium': 28,
    'small': 20,
    'tiny': 16
}
