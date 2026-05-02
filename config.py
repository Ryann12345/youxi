# 游戏配置文件

# 屏幕设置
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 600
FPS = 60

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (220, 80, 80)
GREEN = (80, 180, 80)
BLUE = (80, 150, 220)
YELLOW = (255, 200, 50)
ORANGE = (255, 140, 0)
PURPLE = (160, 80, 200)
PINK = (255, 150, 180)
BROWN = (120, 70, 30)
GRAY = (140, 140, 140)
DARK_GRAY = (80, 80, 80)
LIGHT_GRAY = (200, 200, 200)
SKY_BLUE = (180, 220, 255)
GRASS_GREEN = (80, 160, 80)
DARK_GREEN = (60, 130, 60)
GOLD = (255, 215, 0)
DARK_ORANGE = (200, 100, 0)
LIGHT_BROWN = (180, 130, 90)

# 颜色渐变定义
GRADIENT_GREEN = [(60, 150, 60), (80, 180, 80), (100, 200, 100)]
GRADIENT_BLUE = [(60, 120, 180), (80, 150, 220), (100, 180, 255)]
GRADIENT_ORANGE = [(200, 100, 0), (255, 140, 0), (255, 180, 80)]
GRADIENT_RED = [(180, 60, 60), (220, 80, 80), (255, 120, 120)]
GRADIENT_PURPLE = [(120, 60, 160), (160, 80, 200), (200, 120, 240)]

# 物理参数
GRAVITY = 0.5
AIR_RESISTANCE = 0.99
BOUNCE_COEFFICIENT = 0.7
FRICTION = 0.95

# 弹弓设置
SLINGSHOT_X = 150
SLINGSHOT_Y = 450
SLINGSHOT_MAX_PULL = 180
SLINGSHOT_POWER = 0.28

# 球的设置
BALL_TYPES = {
    'normal': {
        'color': RED,
        'gradient': GRADIENT_RED,
        'radius': 15,
        'mass': 1,
        'bounce': 0.7,
        'name': '普通球',
        'description': '标准物理球，适合精确打击'
    },
    'explosive': {
        'color': ORANGE,
        'gradient': GRADIENT_ORANGE,
        'radius': 18,
        'mass': 1.5,
        'bounce': 0.6,
        'explosion_radius': 120,
        'explosion_force': 18,
        'name': '爆炸球',
        'description': '撞击后产生范围爆炸'
    },
    'split': {
        'color': PURPLE,
        'gradient': GRADIENT_PURPLE,
        'radius': 20,
        'mass': 1.2,
        'bounce': 0.65,
        'split_count': 6,
        'split_radius': 10,
        'name': '分裂球',
        'description': '撞击后分裂成多个小球'
    }
}

# 障碍物设置
OBSTACLE_TYPES = {
    'wood': {
        'color': BROWN,
        'light_color': LIGHT_BROWN,
        'health': 100,
        'mass': 1,
        'friction': 0.8,
        'bounce': 0.3,
        'points': 100,
        'name': '木箱'
    },
    'stone': {
        'color': GRAY,
        'light_color': LIGHT_GRAY,
        'health': 300,
        'mass': 3,
        'friction': 0.9,
        'bounce': 0.2,
        'points': 300,
        'name': '石块'
    },
    'monster': {
        'color': GREEN,
        'light_color': (120, 220, 120),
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
        'difficulty': '简单',
        'balls': [
            {'type': 'normal', 'count': 5}
        ],
        'obstacles': [
            {'type': 'wood', 'x': 700, 'y': 450, 'width': 80, 'height': 80},
            {'type': 'wood', 'x': 800, 'y': 450, 'width': 80, 'height': 80},
            {'type': 'monster', 'x': 750, 'y': 380, 'width': 60, 'height': 60}
        ],
        'star_thresholds': [500, 800, 1200]
    },
    {
        'name': '石块挑战',
        'difficulty': '普通',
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
        'difficulty': '困难',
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
        'difficulty': '地狱',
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
STATE_GAME_OVER = 'game_over'

# 字体设置
FONT_SIZE = {
    'title': 64,
    'subtitle': 48,
    'large': 36,
    'medium': 28,
    'small': 22,
    'tiny': 16
}
