import pygame
import math
import random
import sys
from config import *

class GameAssets:
    _instance = None
    _fonts = {}
    _initialized = False
    
    @classmethod
    def init(cls):
        if cls._initialized:
            return
        pygame.font.init()
        cls._initialized = True
        
    @classmethod
    def get_font(cls, size, bold=False):
        cls.init()
        key = (size, bold)
        if key not in cls._fonts:
            font_names = ['microsoftyahei', 'simhei', 'simkai', 'simsun', 'pingfang', 'stkaiti']
            font = None
            
            for name in font_names:
                try:
                    font = pygame.font.SysFont(name, size, bold=bold)
                    test = font.render("测试", True, BLACK)
                    if test.get_width() > 0:
                        break
                except:
                    continue
                    
            if font is None:
                font = pygame.font.Font(None, size)
                
            cls._fonts[key] = font
        return cls._fonts[key]
    
    @classmethod
    def draw_text(cls, screen, text, x, y, size, color=BLACK, center=False, bold=False):
        font = cls.get_font(size, bold)
        text_surface = font.render(text, True, color)
        if center:
            rect = text_surface.get_rect(center=(x, y))
            screen.blit(text_surface, rect)
        else:
            screen.blit(text_surface, (x, y))
        return text_surface.get_rect()

def draw_rounded_rect(screen, color, rect, border_radius=0, border_width=0, border_color=None):
    x, y, w, h = rect
    if border_radius > 0:
        surface = pygame.Surface((w, h), pygame.SRCALPHA)
        
        r = min(border_radius, w // 2, h // 2)
        pygame.draw.rect(surface, color, (r, 0, w - 2 * r, h))
        pygame.draw.rect(surface, color, (0, r, w, h - 2 * r))
        
        pygame.draw.circle(surface, color, (r, r), r)
        pygame.draw.circle(surface, color, (w - r, r), r)
        pygame.draw.circle(surface, color, (r, h - r), r)
        pygame.draw.circle(surface, color, (w - r, h - r), r)
        
        if border_width > 0 and border_color:
            border_surface = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.rect(border_surface, border_color, (r, 0, w - 2 * r, border_width))
            pygame.draw.rect(border_surface, border_color, (r, h - border_width, w - 2 * r, border_width))
            pygame.draw.rect(border_surface, border_color, (0, r, border_width, h - 2 * r))
            pygame.draw.rect(border_surface, border_color, (w - border_width, r, border_width, h - 2 * r))
            pygame.draw.circle(border_surface, border_color, (r, r), r, border_width)
            pygame.draw.circle(border_surface, border_color, (w - r, r), r, border_width)
            pygame.draw.circle(border_surface, border_color, (r, h - r), r, border_width)
            pygame.draw.circle(border_surface, border_color, (w - r, h - r), r, border_width)
            surface.blit(border_surface, (0, 0))
            
        screen.blit(surface, (x, y))
    else:
        pygame.draw.rect(screen, color, rect)
        if border_width > 0 and border_color:
            pygame.draw.rect(screen, border_color, rect, border_width)

def draw_gradient_rect(screen, colors, rect, vertical=True):
    x, y, w, h = rect
    if vertical:
        for i in range(h):
            ratio = i / h
            color_idx = min(int(ratio * (len(colors) - 1)), len(colors) - 2)
            color_ratio = (ratio * (len(colors) - 1)) - color_idx
            c1 = colors[color_idx]
            c2 = colors[color_idx + 1]
            r = int(c1[0] + (c2[0] - c1[0]) * color_ratio)
            g = int(c1[1] + (c2[1] - c1[1]) * color_ratio)
            b = int(c1[2] + (c2[2] - c1[2]) * color_ratio)
            pygame.draw.line(screen, (r, g, b), (x, y + i), (x + w, y + i))
    else:
        for i in range(w):
            ratio = i / w
            color_idx = min(int(ratio * (len(colors) - 1)), len(colors) - 2)
            color_ratio = (ratio * (len(colors) - 1)) - color_idx
            c1 = colors[color_idx]
            c2 = colors[color_idx + 1]
            r = int(c1[0] + (c2[0] - c1[0]) * color_ratio)
            g = int(c1[1] + (c2[1] - c1[1]) * color_ratio)
            b = int(c1[2] + (c2[2] - c1[2]) * color_ratio)
            pygame.draw.line(screen, (r, g, b), (x + i, y), (x + i, y + h))

def draw_gradient_circle(screen, colors, center, radius):
    x, y = center
    for r in range(radius, 0, -1):
        ratio = r / radius
        color_idx = min(int((1 - ratio) * (len(colors) - 1)), len(colors) - 1)
        color = colors[color_idx]
        pygame.draw.circle(screen, color, (int(x), int(y)), r)

class PhysicsObject:
    def __init__(self, x, y, width, height, mass=1, color=WHITE):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.mass = mass
        self.color = color
        self.vx = 0
        self.vy = 0
        self.ax = 0
        self.ay = 0
        self.is_static = False
        self.rotation = 0
        self.angular_velocity = 0
        
    def update(self, dt=1):
        if self.is_static:
            return
            
        self.ay += GRAVITY
        self.vx += self.ax * dt
        self.vy += self.ay * dt
        self.vx *= AIR_RESISTANCE
        self.vy *= AIR_RESISTANCE
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.ax = 0
        self.ay = 0
        
        if self.y + self.height >= SCREEN_HEIGHT - 50:
            self.y = SCREEN_HEIGHT - 50 - self.height
            self.vy = -self.vy * BOUNCE_COEFFICIENT
            self.vx *= FRICTION
            if abs(self.vy) < 0.5:
                self.vy = 0
                
        if self.x <= 0:
            self.x = 0
            self.vx = -self.vx * BOUNCE_COEFFICIENT
            
        if self.x + self.width >= SCREEN_WIDTH:
            self.x = SCREEN_WIDTH - self.width
            self.vx = -self.vx * BOUNCE_COEFFICIENT
            
    def apply_force(self, fx, fy):
        self.ax += fx / self.mass
        self.ay += fy / self.mass
        
    def get_center(self):
        return (self.x + self.width / 2, self.y + self.height / 2)
        
    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Ball(PhysicsObject):
    def __init__(self, x, y, ball_type='normal'):
        ball_config = BALL_TYPES[ball_type]
        self.ball_type = ball_type
        self.radius = ball_config['radius']
        self.gradient = ball_config['gradient']
        super().__init__(x - self.radius, y - self.radius, self.radius * 2, self.radius * 2, ball_config['mass'], ball_config['color'])
        self.bounce = ball_config['bounce']
        self.is_launched = False
        self.is_active = True
        self.has_split = False
        self.has_exploded = False
        self.trail = []
        self.max_trail_length = 20
        
    def update(self, dt=1):
        if not self.is_launched:
            return
            
        if self.is_active and (abs(self.vx) > 1 or abs(self.vy) > 1):
            self.trail.append(self.get_center())
            if len(self.trail) > self.max_trail_length:
                self.trail.pop(0)
                
        super().update(dt)
        
    def draw(self, screen):
        if not self.is_active:
            return
            
        center = self.get_center()
        
        if self.is_launched and len(self.trail) > 1:
            for i, point in enumerate(self.trail[:-1]):
                alpha = int(255 * (i / len(self.trail)) * 0.5)
                size = int(self.radius * (i / len(self.trail)) * 0.5)
                if size > 1:
                    surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                    color = (*self.color, alpha)
                    pygame.draw.circle(surface, color, (size, size), size)
                    screen.blit(surface, (int(point[0] - size), int(point[1] - size)))
                    
        draw_gradient_circle(screen, self.gradient, center, self.radius)
        
        highlight_pos = (int(center[0] - self.radius * 0.3), int(center[1] - self.radius * 0.3))
        highlight_surface = pygame.Surface((self.radius, self.radius), pygame.SRCALPHA)
        pygame.draw.circle(highlight_surface, (255, 255, 255, 100), (self.radius // 2, self.radius // 2), self.radius // 3)
        screen.blit(highlight_surface, highlight_pos)
        
        if self.ball_type == 'explosive':
            pygame.draw.circle(screen, YELLOW, (int(center[0]), int(center[1])), self.radius + 4, 3)
            for i in range(4):
                angle = (2 * math.pi * i) / 4 + pygame.time.get_ticks() * 0.005
                outer_r = self.radius + 8
                inner_r = self.radius + 2
                outer_x = center[0] + math.cos(angle) * outer_r
                outer_y = center[1] + math.sin(angle) * outer_r
                inner_x = center[0] + math.cos(angle) * inner_r
                inner_y = center[1] + math.sin(angle) * inner_r
                pygame.draw.line(screen, YELLOW, (int(inner_x), int(inner_y)), (int(outer_x), int(outer_y)), 3)
                
        elif self.ball_type == 'split':
            pygame.draw.circle(screen, PINK, (int(center[0]), int(center[1])), self.radius + 4, 3)
            for i in range(6):
                angle = (2 * math.pi * i) / 6
                dot_r = self.radius * 0.5
                dot_x = center[0] + math.cos(angle) * dot_r
                dot_y = center[1] + math.sin(angle) * dot_r
                pygame.draw.circle(screen, PINK, (int(dot_x), int(dot_y)), 3)

class Obstacle(PhysicsObject):
    def __init__(self, x, y, width, height, obstacle_type='wood'):
        obstacle_config = OBSTACLE_TYPES[obstacle_type]
        super().__init__(x, y, width, height, obstacle_config['mass'], obstacle_config['color'])
        self.obstacle_type = obstacle_type
        self.health = obstacle_config['health']
        self.max_health = obstacle_config['health']
        self.points = obstacle_config['points']
        self.friction = obstacle_config['friction']
        self.bounce = obstacle_config['bounce']
        self.light_color = obstacle_config['light_color']
        self.is_destroyed = False
        self.damage_threshold = 20
        self.damage_animation = 0
        self.shake_offset = (0, 0)
        
    def take_damage(self, damage):
        self.health -= damage
        self.damage_animation = 20
        self.shake_offset = (random.randint(-5, 5), random.randint(-5, 5))
        
        if self.health <= 0:
            self.is_destroyed = True
            return self.points
        return 0
        
    def update(self, dt=1):
        super().update(dt)
        
        if self.damage_animation > 0:
            self.damage_animation -= 1
            if self.damage_animation <= 0:
                self.shake_offset = (0, 0)
                
        if abs(self.vx) < 0.1 and abs(self.vy) < 0.1:
            self.vx = 0
            self.vy = 0
            
    def draw(self, screen):
        if self.is_destroyed:
            return
            
        draw_x = self.x + self.shake_offset[0]
        draw_y = self.y + self.shake_offset[1]
        
        if self.obstacle_type == 'wood':
            pygame.draw.rect(screen, self.light_color, (draw_x + 2, draw_y + 2, self.width - 4, self.height // 2))
            pygame.draw.rect(screen, self.color, (draw_x, draw_y, self.width, self.height))
            
            for i in range(3):
                line_x = draw_x + 15 + i * (self.width // 4)
                pygame.draw.line(screen, (80, 50, 20), (line_x, draw_y + 5), (line_x, draw_y + self.height - 5), 2)
                
            pygame.draw.rect(screen, (80, 50, 20), (draw_x, draw_y, self.width, self.height), 3)
            
        elif self.obstacle_type == 'stone':
            pygame.draw.rect(screen, self.light_color, (draw_x + 3, draw_y + 3, self.width - 6, self.height // 3))
            pygame.draw.rect(screen, self.color, (draw_x, draw_y, self.width, self.height))
            
            for i in range(3):
                for j in range(2):
                    dot_x = draw_x + 15 + i * (self.width // 4)
                    dot_y = draw_y + 20 + j * (self.height // 3)
                    pygame.draw.circle(screen, DARK_GRAY, (dot_x, dot_y), 4)
                    
            pygame.draw.rect(screen, DARK_GRAY, (draw_x, draw_y, self.width, self.height), 3)
            
        elif self.obstacle_type == 'monster':
            center_x = draw_x + self.width // 2
            center_y = draw_y + self.height // 2
            
            body_gradient = [self.light_color, self.color, (40, 100, 40)]
            draw_gradient_circle(screen, body_gradient, (center_x, center_y), self.width // 2)
            
            eye_offset = self.width // 5
            eye_y = center_y - self.height // 6
            
            pygame.draw.circle(screen, WHITE, (center_x - eye_offset, eye_y), self.width // 6)
            pygame.draw.circle(screen, WHITE, (center_x + eye_offset, eye_y), self.width // 6)
            pygame.draw.circle(screen, BLACK, (center_x - eye_offset + 2, eye_y), self.width // 12)
            pygame.draw.circle(screen, BLACK, (center_x + eye_offset + 2, eye_y), self.width // 12)
            
            mouth_y = center_y + self.height // 5
            pygame.draw.arc(screen, BLACK, (center_x - self.width // 4, mouth_y, self.width // 2, self.height // 4), 0, math.pi, 3)
            
            antenna_height = self.height // 4
            pygame.draw.line(screen, self.color, (center_x - self.width // 4, draw_y), (center_x - self.width // 4, draw_y - antenna_height), 4)
            pygame.draw.line(screen, self.color, (center_x + self.width // 4, draw_y), (center_x + self.width // 4, draw_y - antenna_height), 4)
            pygame.draw.circle(screen, (150, 255, 150), (center_x - self.width // 4, draw_y - antenna_height), 5)
            pygame.draw.circle(screen, (150, 255, 150), (center_x + self.width // 4, draw_y - antenna_height), 5)
            
        if self.damage_animation > 0:
            flash_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            alpha = int(150 * (self.damage_animation / 20))
            pygame.draw.rect(flash_surface, (255, 255, 255, alpha), (0, 0, self.width, self.height))
            screen.blit(flash_surface, (draw_x, draw_y))
            
        health_percent = self.health / self.max_health
        if health_percent < 1:
            bar_width = self.width
            bar_height = 6
            bar_x = draw_x
            bar_y = draw_y - 12
            
            pygame.draw.rect(screen, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height))
            if health_percent > 0.5:
                health_color = GREEN
            elif health_percent > 0.25:
                health_color = YELLOW
            else:
                health_color = RED
            pygame.draw.rect(screen, health_color, (bar_x, bar_y, bar_width * health_percent, bar_height))

class Slingshot:
    def __init__(self):
        self.x = SLINGSHOT_X
        self.y = SLINGSHOT_Y
        self.is_dragging = False
        self.drag_start = (self.x, self.y)
        self.drag_end = (self.x, self.y)
        
    def draw(self, screen):
        fork_width = 25
        fork_height = 80
        base_width = 60
        base_height = 20
        
        draw_rounded_rect(screen, (70, 40, 20), (self.x - base_width // 2, self.y + 40, base_width, base_height), 5)
        
        left_fork_rect = pygame.Rect(self.x - fork_width - 8, self.y - 40, 16, fork_height)
        right_fork_rect = pygame.Rect(self.x + fork_width - 8, self.y - 40, 16, fork_height)
        
        draw_gradient_rect(screen, [(70, 40, 20), (120, 70, 30), (150, 100, 60)], left_fork_rect, vertical=False)
        draw_gradient_rect(screen, [(70, 40, 20), (120, 70, 30), (150, 100, 60)], right_fork_rect, vertical=False)
        
        pygame.draw.rect(screen, (50, 30, 10), left_fork_rect, 2)
        pygame.draw.rect(screen, (50, 30, 10), right_fork_rect, 2)
        
        band_color = (210, 180, 140)
        band_thickness = 8
        
        if self.is_dragging:
            pygame.draw.line(screen, (180, 150, 110), (self.x - fork_width, self.y - 30), self.drag_end, band_thickness)
            pygame.draw.line(screen, (180, 150, 110), (self.x + fork_width, self.y - 30), self.drag_end, band_thickness)
        else:
            pygame.draw.line(screen, (180, 150, 110), (self.x - fork_width, self.y - 30), (self.x + fork_width, self.y - 30), band_thickness)

class Particle:
    def __init__(self, x, y, color, size_range=(2, 6), speed_range=(-8, 8), life_range=(20, 40)):
        self.x = x
        self.y = y
        self.vx = random.uniform(*speed_range)
        self.vy = random.uniform(*speed_range)
        self.color = color
        self.size = random.randint(*size_range)
        self.life = random.randint(*life_range)
        self.max_life = self.life
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.3
        self.life -= 1
        
    def draw(self, screen):
        alpha = int(255 * (self.life / self.max_life))
        surface = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(surface, (*self.color, alpha), (self.size, self.size), self.size)
        screen.blit(surface, (int(self.x - self.size), int(self.y - self.size)))
        
    def is_dead(self):
        return self.life <= 0

class Explosion:
    def __init__(self, x, y, max_radius=100):
        self.x = x
        self.y = y
        self.radius = 5
        self.max_radius = max_radius
        self.growing = True
        self.alpha = 255
        
    def update(self):
        if self.growing:
            self.radius += 15
            if self.radius >= self.max_radius:
                self.growing = False
        else:
            self.alpha -= 15
            
    def draw(self, screen):
        if self.alpha > 0:
            surface = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
            if self.growing:
                color_alpha = int(200 * (1 - self.radius / self.max_radius))
                pygame.draw.circle(surface, (*YELLOW, color_alpha), (self.radius, self.radius), self.radius)
                pygame.draw.circle(surface, (*ORANGE, color_alpha + 50), (self.radius, self.radius), self.radius * 0.7)
                pygame.draw.circle(surface, (255, 255, 200, 255), (self.radius, self.radius), self.radius * 0.3)
            else:
                pygame.draw.circle(surface, (*ORANGE, self.alpha), (self.radius, self.radius), self.radius)
            screen.blit(surface, (int(self.x - self.radius), int(self.y - self.radius)))
            
    def is_dead(self):
        return self.alpha <= 0

class FloatingText:
    def __init__(self, x, y, text, color=YELLOW, size=24):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.size = size
        self.life = 60
        self.vy = -2
        
    def update(self):
        self.y += self.vy
        self.vy *= 0.95
        self.life -= 1
        
    def draw(self, screen):
        alpha = int(255 * (self.life / 60))
        font = GameAssets.get_font(self.size)
        text_surface = font.render(self.text, True, self.color)
        
        alpha_surface = pygame.Surface(text_surface.get_size(), pygame.SRCALPHA)
        alpha_surface.fill((255, 255, 255, alpha))
        text_surface.blit(alpha_surface, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        
        screen.blit(text_surface, (self.x - text_surface.get_width() // 2, int(self.y)))
        
    def is_dead(self):
        return self.life <= 0

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("魔法弹弓大冒险")
        self.clock = pygame.time.Clock()
        
        self.state = STATE_MENU
        self.current_level = 0
        self.score = 0
        self.balls_used = 0
        self.balls_available = []
        self.current_ball_index = 0
        self.selected_ball_display = 0
        
        self.slingshot = Slingshot()
        self.balls = []
        self.obstacles = []
        self.particles = []
        self.explosions = []
        self.floating_texts = []
        
        self.selected_ball_type = 'normal'
        
        self.levels_unlocked = [1]
        self.level_stars = {}
        
        self.button_hover = None
        self.mouse_pos = (0, 0)
        
        self.running = True
        
        self.cloud_offsets = [0, 100, 200]
        
    def load_level(self, level_index):
        if level_index >= len(LEVELS):
            return
            
        self.current_level = level_index
        level = LEVELS[level_index]
        
        self.score = 0
        self.balls_used = 0
        self.balls = []
        self.obstacles = []
        self.particles = []
        self.explosions = []
        self.floating_texts = []
        self.current_ball_index = 0
        self.selected_ball_display = 0
        
        self.balls_available = []
        for ball_data in level['balls']:
            for _ in range(ball_data['count']):
                self.balls_available.append(ball_data['type'])
                
        self.selected_ball_type = self.balls_available[0] if self.balls_available else 'normal'
        
        for obstacle_data in level['obstacles']:
            obstacle = Obstacle(
                obstacle_data['x'], 
                obstacle_data['y'], 
                obstacle_data['width'], 
                obstacle_data['height'],
                obstacle_data['type']
            )
            self.obstacles.append(obstacle)
            
        self.spawn_new_ball()
        self.state = STATE_PLAYING
        
    def spawn_new_ball(self):
        if self.current_ball_index < len(self.balls_available):
            ball_type = self.balls_available[self.current_ball_index]
            self.current_ball = Ball(self.slingshot.x, self.slingshot.y - 40, ball_type)
            self.balls.append(self.current_ball)
            self.selected_ball_type = ball_type
            
    def calculate_trajectory(self, start_x, start_y, vx, vy, steps=60):
        points = []
        x, y = start_x, start_y
        temp_vx, temp_vy = vx, vy
        
        for _ in range(steps):
            points.append((int(x), int(y)))
            temp_vy += GRAVITY
            temp_vx *= AIR_RESISTANCE
            temp_vy *= AIR_RESISTANCE
            x += temp_vx
            y += temp_vy
            
            if y + 20 >= SCREEN_HEIGHT - 50 or x < 0 or x > SCREEN_WIDTH:
                break
                
        return points
        
    def check_collisions(self):
        for ball in self.balls:
            if not ball.is_launched or not ball.is_active:
                continue
                
            ball_center = ball.get_center()
            ball_rect = ball.get_rect()
            
            for obstacle in self.obstacles:
                if obstacle.is_destroyed:
                    continue
                    
                obs_rect = obstacle.get_rect()
                if ball_rect.colliderect(obs_rect):
                    dx = ball_center[0] - (obstacle.x + obstacle.width / 2)
                    dy = ball_center[1] - (obstacle.y + obstacle.height / 2)
                    
                    speed = math.sqrt(ball.vx ** 2 + ball.vy ** 2)
                    damage = int(speed * 10 * ball.mass)
                    
                    if damage > 0:
                        points = obstacle.take_damage(damage)
                        if points > 0:
                            self.score += points
                            self.add_score_particles(obstacle.get_center()[0], obstacle.get_center()[1], points)
                            
                        overlap_x = min(ball_rect.right - obs_rect.left, obs_rect.right - ball_rect.left)
                        overlap_y = min(ball_rect.bottom - obs_rect.top, obs_rect.bottom - ball_rect.top)
                        
                        if overlap_x < overlap_y:
                            ball.vx = -ball.vx * ball.bounce
                        else:
                            ball.vy = -ball.vy * ball.bounce
                            
                        if ball.ball_type == 'explosive' and not ball.has_exploded:
                            self.create_explosion(ball_center[0], ball_center[1])
                            ball.has_exploded = True
                            ball.is_active = False
                            
                        elif ball.ball_type == 'split' and not ball.has_split:
                            self.create_split_balls(ball_center[0], ball_center[1])
                            ball.has_split = True
                            ball.is_active = False
                            
    def add_score_particles(self, x, y, points):
        for _ in range(20):
            self.particles.append(Particle(x, y, YELLOW))
            self.particles.append(Particle(x, y, GOLD))
            
        self.floating_texts.append(FloatingText(x, y, f"+{points}", GOLD, 32))
        
    def create_particles(self, x, y, color):
        for _ in range(15):
            self.particles.append(Particle(x, y, color))
            
    def create_explosion(self, x, y):
        explosion_config = BALL_TYPES['explosive']
        explosion_radius = explosion_config['explosion_radius']
        explosion_force = explosion_config['explosion_force']
        
        self.explosions.append(Explosion(x, y, explosion_radius))
        
        for _ in range(30):
            self.particles.append(Particle(x, y, ORANGE, speed_range=(-15, 15)))
            self.particles.append(Particle(x, y, YELLOW, speed_range=(-12, 12)))
            
        for obstacle in self.obstacles:
            if obstacle.is_destroyed:
                continue
                
            obs_center = obstacle.get_center()
            dx = obs_center[0] - x
            dy = obs_center[1] - y
            distance = math.sqrt(dx * dx + dy * dy)
            
            if distance < explosion_radius:
                force = explosion_force * (1 - distance / explosion_radius)
                angle = math.atan2(dy, dx)
                
                obstacle.apply_force(math.cos(angle) * force * 10, math.sin(angle) * force * 10)
                
                damage = int(force * 20)
                points = obstacle.take_damage(damage)
                if points > 0:
                    self.score += points
                    self.add_score_particles(obs_center[0], obs_center[1], points)
                    
    def create_split_balls(self, x, y):
        split_config = BALL_TYPES['split']
        split_count = split_config['split_count']
        split_radius = split_config['split_radius']
        
        for i in range(split_count):
            angle = (2 * math.pi * i) / split_count + random.uniform(-0.2, 0.2)
            speed = random.uniform(6, 12)
            
            split_ball = Ball(x, y, 'normal')
            split_ball.radius = split_radius
            split_ball.width = split_radius * 2
            split_ball.height = split_radius * 2
            split_ball.is_launched = True
            split_ball.vx = math.cos(angle) * speed
            split_ball.vy = math.sin(angle) * speed - 6
            split_ball.color = PURPLE
            split_ball.gradient = GRADIENT_PURPLE
            split_ball.ball_type = 'normal'
            
            self.balls.append(split_ball)
            
    def check_win_condition(self):
        all_monsters_destroyed = all(
            obstacle.is_destroyed for obstacle in self.obstacles 
            if obstacle.obstacle_type == 'monster'
        )
        
        balls_stopped = all(
            not ball.is_launched or 
            (abs(ball.vx) < 0.5 and abs(ball.vy) < 0.5) or 
            not ball.is_active 
            for ball in self.balls
        )
        
        no_more_balls = self.current_ball_index >= len(self.balls_available) - 1 and balls_stopped
        
        if all_monsters_destroyed and balls_stopped:
            self.state = STATE_LEVEL_COMPLETE
            self.calculate_stars()
            
        elif no_more_balls and not all_monsters_destroyed:
            remaining_monsters = [o for o in self.obstacles if o.obstacle_type == 'monster' and not o.is_destroyed]
            if not remaining_monsters:
                self.state = STATE_LEVEL_COMPLETE
                self.calculate_stars()
            else:
                if balls_stopped:
                    self.state = STATE_GAME_OVER
                    
    def calculate_stars(self):
        level = LEVELS[self.current_level]
        thresholds = level['star_thresholds']
        stars = 0
        
        if self.score >= thresholds[0]:
            stars = 1
        if self.score >= thresholds[1]:
            stars = 2
        if self.score >= thresholds[2]:
            stars = 3
            
        if self.current_level not in self.level_stars or stars > self.level_stars[self.current_level]:
            self.level_stars[self.current_level] = stars
            
        if self.current_level + 2 not in self.levels_unlocked and self.current_level + 1 < len(LEVELS):
            self.levels_unlocked.append(self.current_level + 2)
            
    def draw_background(self):
        sky_gradient = [SKY_BLUE, (200, 230, 255), (230, 245, 255)]
        draw_gradient_rect(self.screen, sky_gradient, (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT), vertical=True)
        
        pygame.draw.rect(self.screen, DARK_GREEN, (0, SCREEN_HEIGHT - 50, SCREEN_WIDTH, 50))
        pygame.draw.rect(self.screen, GRASS_GREEN, (0, SCREEN_HEIGHT - 50, SCREEN_WIDTH, 10))
        
        for i in range(SCREEN_WIDTH // 30):
            grass_x = i * 30 + random.randint(-5, 5)
            grass_height = random.randint(10, 20)
            pygame.draw.line(self.screen, DARK_GREEN, (grass_x, SCREEN_HEIGHT - 50), (grass_x, SCREEN_HEIGHT - 50 - grass_height), 2)
            
        sun_x, sun_y = 880, 70
        sun_surface = pygame.Surface((120, 120), pygame.SRCALPHA)
        for r in range(60, 0, -1):
            alpha = int(100 * (1 - r / 60))
            pygame.draw.circle(sun_surface, (255, 255, 200, alpha), (60, 60), r)
        pygame.draw.circle(sun_surface, (*YELLOW, 255), (60, 60), 35)
        pygame.draw.circle(sun_surface, (255, 255, 150, 255), (55, 55), 15)
        self.screen.blit(sun_surface, (sun_x - 60, sun_y - 60))
        
        time = pygame.time.get_ticks() * 0.02
        for i, offset in enumerate(self.cloud_offsets):
            cloud_x = ((offset + time + i * 150) % (SCREEN_WIDTH + 200)) - 100
            cloud_y = 60 + i * 30
            
            cloud_surface = pygame.Surface((120, 60), pygame.SRCALPHA)
            pygame.draw.circle(cloud_surface, (255, 255, 255, 200), (40, 30), 25)
            pygame.draw.circle(cloud_surface, (255, 255, 255, 220), (70, 35), 20)
            pygame.draw.circle(cloud_surface, (255, 255, 255, 180), (20, 35), 18)
            pygame.draw.circle(cloud_surface, (255, 255, 255, 200), (55, 25), 22)
            self.screen.blit(cloud_surface, (cloud_x, cloud_y))
            
    def draw_button(self, rect, text, base_color, hover_color=None, text_color=WHITE, border_radius=15, center_text=True):
        is_hover = rect.collidepoint(self.mouse_pos)
        
        if is_hover and hover_color:
            draw_gradient_rect(self.screen, hover_color, rect, vertical=True)
        else:
            draw_gradient_rect(self.screen, base_color, rect, vertical=True)
            
        border_color = (200, 200, 200) if not is_hover else WHITE
        draw_rounded_rect(self.screen, border_color, rect, border_radius, border_width=2)
        
        if center_text:
            GameAssets.draw_text(self.screen, text, rect.centerx, rect.centery, FONT_SIZE['medium'], text_color, center=True, bold=True)
        else:
            GameAssets.draw_text(self.screen, text, rect.x + 20, rect.y + rect.height // 2 - 14, FONT_SIZE['medium'], text_color, bold=True)
            
        return is_hover
        
    def draw_menu(self):
        self.draw_background()
        
        GameAssets.draw_text(self.screen, "魔法弹弓大冒险", SCREEN_WIDTH // 2, 120, FONT_SIZE['title'], (120, 60, 160), center=True, bold=True)
        GameAssets.draw_text(self.screen, "用智慧和技巧消灭所有怪物！", SCREEN_WIDTH // 2, 180, FONT_SIZE['medium'], (80, 80, 80), center=True)
        
        start_button = pygame.Rect(SCREEN_WIDTH // 2 - 120, 280, 240, 70)
        start_colors = [(40, 120, 40), (60, 150, 60), (80, 180, 80)]
        start_hover = [(50, 140, 50), (70, 170, 70), (90, 200, 90)]
        is_start_hover = self.draw_button(start_button, "开始游戏", start_colors, start_hover)
        self.button_hover = 'start' if is_start_hover else None
        
        level_button = pygame.Rect(SCREEN_WIDTH // 2 - 120, 380, 240, 70)
        level_colors = [(40, 80, 140), (60, 110, 170), (80, 140, 200)]
        level_hover = [(50, 100, 160), (70, 130, 190), (90, 160, 220)]
        is_level_hover = self.draw_button(level_button, "关卡选择", level_colors, level_hover)
        if is_level_hover:
            self.button_hover = 'level'
            
        return start_button, level_button
        
    def draw_level_select(self):
        self.draw_background()
        
        GameAssets.draw_text(self.screen, "选择关卡", SCREEN_WIDTH // 2, 70, FONT_SIZE['subtitle'], (120, 60, 160), center=True, bold=True)
        
        back_button = pygame.Rect(50, 40, 120, 50)
        back_colors = [(140, 40, 40), (170, 60, 60), (200, 80, 80)]
        back_hover = [(160, 50, 50), (190, 70, 70), (220, 90, 90)]
        is_back_hover = self.draw_button(back_button, "返回", back_colors, back_hover)
        self.button_hover = 'back' if is_back_hover else None
        
        level_buttons = []
        for i, level in enumerate(LEVELS):
            col = i % 4
            row = i // 4
            x = 120 + col * 200
            y = 140 + row * 190
            
            is_unlocked = (i + 1) in self.levels_unlocked
            button_rect = pygame.Rect(x, y, 160, 160)
            
            if is_unlocked:
                colors = [(60, 100, 60), (80, 130, 80), (100, 160, 100)]
                hover_colors = [(70, 120, 70), (90, 150, 90), (110, 180, 110)]
            else:
                colors = [(60, 60, 60), (80, 80, 80), (100, 100, 100)]
                hover_colors = None
                
            draw_gradient_rect(self.screen, colors, button_rect, vertical=True)
            
            is_hover = button_rect.collidepoint(self.mouse_pos)
            if is_hover and is_unlocked:
                self.button_hover = f'level_{i}'
                if hover_colors:
                    draw_gradient_rect(self.screen, hover_colors, button_rect, vertical=True)
                    
            border_color = (100, 100, 100) if not is_hover else (200, 200, 200)
            draw_rounded_rect(self.screen, border_color, button_rect, 20, border_width=3)
            
            GameAssets.draw_text(self.screen, f"第 {i + 1} 关", button_rect.centerx, button_rect.centery - 50, FONT_SIZE['medium'], WHITE, center=True, bold=True)
            
            name_font = GameAssets.get_font(FONT_SIZE['small'])
            name_lines = self.wrap_text(level['name'], name_font, 140)
            for j, line in enumerate(name_lines):
                GameAssets.draw_text(self.screen, line, button_rect.centerx, button_rect.centery - 20 + j * 22, FONT_SIZE['small'], WHITE, center=True)
            
            difficulty = level.get('difficulty', '普通')
            if difficulty == '简单':
                diff_color = (100, 200, 100)
            elif difficulty == '普通':
                diff_color = (200, 200, 100)
            elif difficulty == '困难':
                diff_color = (200, 150, 100)
            else:
                diff_color = (200, 100, 100)
            GameAssets.draw_text(self.screen, f"难度: {difficulty}", button_rect.centerx, button_rect.centery + 10, FONT_SIZE['tiny'], diff_color, center=True)
                
            if i in self.level_stars:
                stars = self.level_stars[i]
                star_text = "★" * stars + "☆" * (3 - stars)
                GameAssets.draw_text(self.screen, star_text, button_rect.centerx, button_rect.centery + 35, FONT_SIZE['large'], GOLD, center=True)
            elif is_unlocked:
                GameAssets.draw_text(self.screen, "☆☆☆", button_rect.centerx, button_rect.centery + 35, FONT_SIZE['large'], (150, 150, 150), center=True)
            else:
                GameAssets.draw_text(self.screen, "🔒 已锁定", button_rect.centerx, button_rect.centery + 35, FONT_SIZE['small'], (150, 150, 150), center=True)
                
            level_buttons.append((button_rect, is_unlocked, i))
            
        return back_button, level_buttons
        
    def wrap_text(self, text, font, max_width):
        if font.size(text)[0] <= max_width:
            return [text]
            
        lines = []
        current_line = ""
        for char in text:
            test_line = current_line + char
            if font.size(test_line)[0] <= max_width:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = char
        if current_line:
            lines.append(current_line)
        return lines
        
    def draw_game(self):
        self.draw_background()
        
        for obstacle in self.obstacles:
            if not obstacle.is_destroyed:
                obstacle.draw(self.screen)
                
        for explosion in self.explosions:
            explosion.draw(self.screen)
            
        for particle in self.particles:
            particle.draw(self.screen)
            
        for floating_text in self.floating_texts:
            floating_text.draw(self.screen)
            
        if self.slingshot.is_dragging and not self.current_ball.is_launched:
            ball_start_x = self.slingshot.x
            ball_start_y = self.slingshot.y - 40
            dx = ball_start_x - self.slingshot.drag_end[0]
            dy = ball_start_y - self.slingshot.drag_end[1]
            vx = dx * SLINGSHOT_POWER
            vy = dy * SLINGSHOT_POWER
            
            trajectory = self.calculate_trajectory(
                self.slingshot.drag_end[0], 
                self.slingshot.drag_end[1], 
                vx, vy
            )
            
            for i, point in enumerate(trajectory):
                size = max(3, 10 - i // 4)
                alpha = max(80, 255 - i * 4)
                
                surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                
                if i % 2 == 0:
                    color = (*YELLOW, alpha)
                else:
                    color = (*WHITE, alpha)
                    
                pygame.draw.circle(surface, color, (size, size), size)
                self.screen.blit(surface, (point[0] - size, point[1] - size))
                
            total_distance = math.sqrt(dx * dx + dy * dy)
            power_percent = min(total_distance / SLINGSHOT_MAX_PULL, 1.0)
            
            power_bar_width = 150
            power_bar_height = 20
            power_bar_x = 30
            power_bar_y = 180
            
            GameAssets.draw_text(self.screen, "发射力度", power_bar_x, power_bar_y - 25, FONT_SIZE['small'], BLACK)
            
            pygame.draw.rect(self.screen, DARK_GRAY, (power_bar_x, power_bar_y, power_bar_width, power_bar_height), border_radius=5)
            
            if power_percent < 0.5:
                power_color = GREEN
            elif power_percent < 0.8:
                power_color = YELLOW
            else:
                power_color = RED
                
            pygame.draw.rect(self.screen, power_color, (power_bar_x, power_bar_y, power_bar_width * power_percent, power_bar_height), border_radius=5)
            pygame.draw.rect(self.screen, WHITE, (power_bar_x, power_bar_y, power_bar_width, power_bar_height), 2, border_radius=5)
            
        self.slingshot.draw(self.screen)
        
        for ball in self.balls:
            if ball.is_active:
                ball.draw(self.screen)
                
        if not self.current_ball.is_launched and not self.slingshot.is_dragging:
            self.current_ball.draw(self.screen)
            
        hud_bg = pygame.Surface((220, 130), pygame.SRCALPHA)
        hud_bg.fill((0, 0, 0, 100))
        self.screen.blit(hud_bg, (20, 20))
        
        GameAssets.draw_text(self.screen, f"分数: {self.score}", 35, 35, FONT_SIZE['medium'], WHITE, bold=True)
        GameAssets.draw_text(self.screen, f"球数: {self.current_ball_index + 1}/{len(self.balls_available)}", 35, 65, FONT_SIZE['medium'], WHITE, bold=True)
        GameAssets.draw_text(self.screen, f"类型: {BALL_TYPES[self.selected_ball_type]['name']}", 35, 95, FONT_SIZE['medium'], WHITE, bold=True)
        
        level_hud = pygame.Surface((280, 50), pygame.SRCALPHA)
        level_hud.fill((0, 0, 0, 100))
        self.screen.blit(level_hud, (SCREEN_WIDTH - 300, 20))
        
        level_text = f"关卡 {self.current_level + 1}: {LEVELS[self.current_level]['name']}"
        GameAssets.draw_text(self.screen, level_text, SCREEN_WIDTH - 285, 35, FONT_SIZE['medium'], WHITE, bold=True)
        
        pause_button = pygame.Rect(SCREEN_WIDTH - 140, 90, 120, 45)
        pause_colors = [(140, 100, 40), (170, 120, 60), (200, 140, 80)]
        pause_hover = [(160, 120, 50), (190, 140, 70), (220, 160, 90)]
        is_pause_hover = self.draw_button(pause_button, "暂停", pause_colors, pause_hover)
        if is_pause_hover:
            self.button_hover = 'pause'
            
        restart_button = pygame.Rect(SCREEN_WIDTH - 140, 145, 120, 45)
        restart_colors = [(140, 40, 40), (170, 60, 60), (200, 80, 80)]
        restart_hover = [(160, 50, 50), (190, 70, 70), (220, 90, 90)]
        is_restart_hover = self.draw_button(restart_button, "重开", restart_colors, restart_hover)
        if is_restart_hover:
            self.button_hover = 'restart'
            
        remaining_monsters = [o for o in self.obstacles if o.obstacle_type == 'monster' and not o.is_destroyed]
        monster_text = f"剩余怪物: {len(remaining_monsters)}"
        GameAssets.draw_text(self.screen, monster_text, 35, 130, FONT_SIZE['small'], RED, bold=True)
        
        self.draw_ball_selector()
        
        return pause_button, restart_button
        
    def draw_ball_selector(self):
        unique_ball_types = []
        seen = set()
        for ball_type in self.balls_available[self.current_ball_index:]:
            if ball_type not in seen:
                seen.add(ball_type)
                unique_ball_types.append(ball_type)
                
        if len(unique_ball_types) <= 1:
            return
            
        selector_x = 30
        selector_y = 250
        button_width = 160
        button_height = 55
        spacing = 10
        
        selector_bg = pygame.Surface((button_width + 20, len(unique_ball_types) * (button_height + spacing) + 30), pygame.SRCALPHA)
        selector_bg.fill((0, 0, 0, 80))
        self.screen.blit(selector_bg, (selector_x - 10, selector_y - 15))
        
        GameAssets.draw_text(self.screen, "【选择球类型】", selector_x + 10, selector_y - 5, FONT_SIZE['small'], WHITE, bold=True)
        
        for i, ball_type in enumerate(unique_ball_types):
            button_rect = pygame.Rect(selector_x, selector_y + 5 + i * (button_height + spacing), button_width, button_height)
            
            is_selected = ball_type == self.selected_ball_type
            is_hover = button_rect.collidepoint(self.mouse_pos)
            
            ball_config = BALL_TYPES[ball_type]
            
            if is_selected:
                draw_gradient_rect(self.screen, ball_config['gradient'], button_rect, vertical=True)
                draw_rounded_rect(self.screen, GOLD, button_rect, 10, border_width=4)
                GameAssets.draw_text(self.screen, "● 当前", button_rect.right - 35, button_rect.top + 5, FONT_SIZE['tiny'], GOLD)
            elif is_hover:
                lighter_gradient = [tuple(min(c + 30, 255) for c in color) for color in ball_config['gradient']]
                draw_gradient_rect(self.screen, lighter_gradient, button_rect, vertical=True)
                draw_rounded_rect(self.screen, WHITE, button_rect, 10, border_width=2)
            else:
                faded_gradient = [tuple(int(c * 0.7) for c in color) for color in ball_config['gradient']]
                draw_gradient_rect(self.screen, faded_gradient, button_rect, vertical=True)
                draw_rounded_rect(self.screen, (80, 80, 80), button_rect, 10, border_width=2)
                
            preview_x = button_rect.x + 28
            preview_y = button_rect.centery
            pygame.draw.circle(self.screen, ball_config['color'], (preview_x, preview_y), 14)
            pygame.draw.circle(self.screen, WHITE, (preview_x - 4, preview_y - 4), 5)
            
            text_x = button_rect.x + 55
            GameAssets.draw_text(self.screen, ball_config['name'], text_x, button_rect.centery - 10, FONT_SIZE['small'], WHITE, bold=True)
            
            remaining = self.balls_available[self.current_ball_index:].count(ball_type)
            GameAssets.draw_text(self.screen, f"剩余: {remaining} 个", text_x, button_rect.centery + 8, FONT_SIZE['tiny'], (220, 220, 220))
            
    def draw_level_complete(self):
        self.draw_background()
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 150), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        self.screen.blit(overlay, (0, 0))
        
        for _ in range(5):
            x = random.randint(100, SCREEN_WIDTH - 100)
            y = random.randint(100, SCREEN_HEIGHT // 2)
            self.particles.append(Particle(x, y, GOLD, speed_range=(-3, 3), life_range=(60, 120)))
            
        GameAssets.draw_text(self.screen, "关卡完成!", SCREEN_WIDTH // 2, 100, FONT_SIZE['title'], GOLD, center=True, bold=True)
        
        stars = self.level_stars.get(self.current_level, 0)
        
        star_y = 200
        star_spacing = 100
        for i in range(3):
            star_x = SCREEN_WIDTH // 2 - star_spacing + i * star_spacing
            is_filled = i < stars
            
            if is_filled:
                star_font = GameAssets.get_font(FONT_SIZE['title'], bold=True)
                star_surface = star_font.render("★", True, GOLD)
            else:
                star_font = GameAssets.get_font(FONT_SIZE['title'])
                star_surface = star_font.render("☆", True, GRAY)
                
            star_rect = star_surface.get_rect(center=(star_x, star_y))
            self.screen.blit(star_surface, star_rect)
            
        GameAssets.draw_text(self.screen, f"最终得分: {self.score}", SCREEN_WIDTH // 2, 300, FONT_SIZE['large'], WHITE, center=True, bold=True)
        
        level = LEVELS[self.current_level]
        threshold_text = f"一星: {level['star_thresholds'][0]} | 二星: {level['star_thresholds'][1]} | 三星: {level['star_thresholds'][2]}"
        GameAssets.draw_text(self.screen, threshold_text, SCREEN_WIDTH // 2, 340, FONT_SIZE['small'], LIGHT_GRAY, center=True)
        
        button_width = 160
        button_height = 60
        button_y = 400
        spacing = 30
        
        total_width = button_width * 3 + spacing * 2
        start_x = SCREEN_WIDTH // 2 - total_width // 2
        
        restart_button = pygame.Rect(start_x, button_y, button_width, button_height)
        is_restart_hover = self.draw_button(restart_button, "重玩本关", GRADIENT_ORANGE, [(255, 180, 80), (255, 200, 100), (255, 220, 120)])
        if is_restart_hover:
            self.button_hover = 'restart_complete'
            
        level_select_button = pygame.Rect(start_x + button_width + spacing, button_y, button_width, button_height)
        is_level_hover = self.draw_button(level_select_button, "关卡选择", GRADIENT_BLUE, [(100, 180, 255), (120, 200, 255), (140, 220, 255)])
        if is_level_hover:
            self.button_hover = 'level_select_complete'
            
        next_button = None
        if self.current_level + 1 < len(LEVELS):
            next_button = pygame.Rect(start_x + (button_width + spacing) * 2, button_y, button_width, button_height)
            is_next_hover = self.draw_button(next_button, "下一关", GRADIENT_GREEN, [(100, 220, 100), (120, 240, 120), (140, 255, 140)])
            if is_next_hover:
                self.button_hover = 'next'
                
        return restart_button, level_select_button, next_button
        
    def draw_game_over(self):
        self.draw_background()
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 180), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        self.screen.blit(overlay, (0, 0))
        
        GameAssets.draw_text(self.screen, "挑战失败", SCREEN_WIDTH // 2, 150, FONT_SIZE['title'], RED, center=True, bold=True)
        GameAssets.draw_text(self.screen, "怪物还没有被全部消灭...", SCREEN_WIDTH // 2, 220, FONT_SIZE['large'], WHITE, center=True)
        GameAssets.draw_text(self.screen, f"得分: {self.score}", SCREEN_WIDTH // 2, 280, FONT_SIZE['medium'], YELLOW, center=True)
        
        button_width = 200
        button_height = 60
        button_y = 350
        
        restart_button = pygame.Rect(SCREEN_WIDTH // 2 - button_width - 20, button_y, button_width, button_height)
        is_restart_hover = self.draw_button(restart_button, "重新挑战", GRADIENT_ORANGE, [(255, 180, 80), (255, 200, 100), (255, 220, 120)])
        if is_restart_hover:
            self.button_hover = 'restart_gameover'
            
        menu_button = pygame.Rect(SCREEN_WIDTH // 2 + 20, button_y, button_width, button_height)
        is_menu_hover = self.draw_button(menu_button, "返回主菜单", GRADIENT_BLUE, [(100, 180, 255), (120, 200, 255), (140, 220, 255)])
        if is_menu_hover:
            self.button_hover = 'menu_gameover'
            
        return restart_button, menu_button
        
    def draw_paused(self):
        self.draw_background()
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 150), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        self.screen.blit(overlay, (0, 0))
        
        GameAssets.draw_text(self.screen, "游戏暂停", SCREEN_WIDTH // 2, 120, FONT_SIZE['title'], WHITE, center=True, bold=True)
        
        button_width = 220
        button_height = 65
        button_y = 220
        spacing = 25
        
        resume_button = pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, button_y, button_width, button_height)
        is_resume_hover = self.draw_button(resume_button, "继续游戏", GRADIENT_GREEN, [(100, 220, 100), (120, 240, 120), (140, 255, 140)])
        if is_resume_hover:
            self.button_hover = 'resume'
            
        restart_button = pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, button_y + button_height + spacing, button_width, button_height)
        is_restart_hover = self.draw_button(restart_button, "重玩本关", GRADIENT_ORANGE, [(255, 180, 80), (255, 200, 100), (255, 220, 120)])
        if is_restart_hover:
            self.button_hover = 'restart_paused'
            
        menu_button = pygame.Rect(SCREEN_WIDTH // 2 - button_width // 2, button_y + (button_height + spacing) * 2, button_width, button_height)
        is_menu_hover = self.draw_button(menu_button, "返回主菜单", GRADIENT_BLUE, [(100, 180, 255), (120, 200, 255), (140, 220, 255)])
        if is_menu_hover:
            self.button_hover = 'menu_paused'
            
        return resume_button, restart_button, menu_button
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            elif event.type == pygame.MOUSEMOTION:
                self.mouse_pos = event.pos
                
            elif self.state == STATE_MENU:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    start_button, level_button = self.draw_menu()
                    
                    if start_button.collidepoint(event.pos):
                        self.load_level(0)
                    elif level_button.collidepoint(event.pos):
                        self.state = STATE_LEVEL_SELECT
                        
            elif self.state == STATE_LEVEL_SELECT:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    back_button, level_buttons = self.draw_level_select()
                    
                    if back_button.collidepoint(event.pos):
                        self.state = STATE_MENU
                    else:
                        for button, is_unlocked, level_index in level_buttons:
                            if button.collidepoint(event.pos) and is_unlocked:
                                self.load_level(level_index)
                                break
                                
            elif self.state == STATE_PLAYING:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    pause_button, restart_button = self.draw_game()
                    
                    if pause_button.collidepoint(event.pos):
                        self.state = STATE_PAUSED
                    elif restart_button.collidepoint(event.pos):
                        self.load_level(self.current_level)
                    else:
                        unique_ball_types = []
                        seen = set()
                        for ball_type in self.balls_available[self.current_ball_index:]:
                            if ball_type not in seen:
                                seen.add(ball_type)
                                unique_ball_types.append(ball_type)
                                
                        ball_start_x = self.slingshot.x
                        ball_start_y = self.slingshot.y - 40
                        
                        if len(unique_ball_types) > 1:
                            selector_x = 30
                            selector_y = 250
                            button_width = 160
                            button_height = 55
                            spacing = 10
                            
                            for i, ball_type in enumerate(unique_ball_types):
                                button_rect = pygame.Rect(selector_x, selector_y + i * (button_height + spacing), button_width, button_height)
                                if button_rect.collidepoint(event.pos):
                                    remaining_indices = [j for j, t in enumerate(self.balls_available) if j >= self.current_ball_index and t == ball_type]
                                    if remaining_indices:
                                        target_index = remaining_indices[0]
                                        if target_index != self.current_ball_index:
                                            self.balls_available[self.current_ball_index], self.balls_available[target_index] = \
                                                self.balls_available[target_index], self.balls_available[self.current_ball_index]
                                            self.balls.pop()
                                            self.spawn_new_ball()
                                    break
                                    
                        dx = event.pos[0] - ball_start_x
                        dy = event.pos[1] - ball_start_y
                        distance = math.sqrt(dx * dx + dy * dy)
                        
                        if distance < SLINGSHOT_MAX_PULL + 100 and not self.current_ball.is_launched:
                            self.slingshot.is_dragging = True
                            self.slingshot.drag_start = event.pos
                            self.slingshot.drag_end = event.pos
                            
                elif event.type == pygame.MOUSEBUTTONUP:
                    if self.slingshot.is_dragging and not self.current_ball.is_launched:
                        ball_start_x = self.slingshot.x
                        ball_start_y = self.slingshot.y - 40
                        
                        dx = ball_start_x - self.slingshot.drag_end[0]
                        dy = ball_start_y - self.slingshot.drag_end[1]
                        
                        if abs(dx) > 5 or abs(dy) > 5:
                            self.current_ball.vx = dx * SLINGSHOT_POWER
                            self.current_ball.vy = dy * SLINGSHOT_POWER
                            self.current_ball.is_launched = True
                            self.balls_used += 1
                            
                        self.slingshot.is_dragging = False
                        
                elif event.type == pygame.MOUSEMOTION:
                    if self.slingshot.is_dragging:
                        ball_start_x = self.slingshot.x
                        ball_start_y = self.slingshot.y - 40
                        
                        dx = event.pos[0] - ball_start_x
                        dy = event.pos[1] - ball_start_y
                        distance = math.sqrt(dx * dx + dy * dy)
                        
                        if distance > SLINGSHOT_MAX_PULL:
                            angle = math.atan2(dy, dx)
                            self.slingshot.drag_end = (
                                ball_start_x + math.cos(angle) * SLINGSHOT_MAX_PULL,
                                ball_start_y + math.sin(angle) * SLINGSHOT_MAX_PULL
                            )
                        else:
                            self.slingshot.drag_end = event.pos
                            
                        self.current_ball.x = self.slingshot.drag_end[0] - self.current_ball.radius
                        self.current_ball.y = self.slingshot.drag_end[1] - self.current_ball.radius
                        
            elif self.state == STATE_PAUSED:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    resume_button, restart_button, menu_button = self.draw_paused()
                    
                    if resume_button.collidepoint(event.pos):
                        self.state = STATE_PLAYING
                    elif restart_button.collidepoint(event.pos):
                        self.load_level(self.current_level)
                    elif menu_button.collidepoint(event.pos):
                        self.state = STATE_MENU
                        
            elif self.state == STATE_LEVEL_COMPLETE:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    restart_button, level_select_button, next_button = self.draw_level_complete()
                    
                    if restart_button.collidepoint(event.pos):
                        self.load_level(self.current_level)
                    elif level_select_button.collidepoint(event.pos):
                        self.state = STATE_LEVEL_SELECT
                    elif next_button and next_button.collidepoint(event.pos):
                        self.load_level(self.current_level + 1)
                        
            elif self.state == STATE_GAME_OVER:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    restart_button, menu_button = self.draw_game_over()
                    
                    if restart_button.collidepoint(event.pos):
                        self.load_level(self.current_level)
                    elif menu_button.collidepoint(event.pos):
                        self.state = STATE_MENU
                        
    def update(self):
        if self.state == STATE_PLAYING:
            for ball in self.balls:
                ball.update()
                
            for obstacle in self.obstacles:
                obstacle.update()
                
            self.check_collisions()
            
            self.particles = [p for p in self.particles if not p.is_dead()]
            for p in self.particles:
                p.update()
                
            self.explosions = [e for e in self.explosions if not e.is_dead()]
            for e in self.explosions:
                e.update()
                
            self.floating_texts = [t for t in self.floating_texts if not t.is_dead()]
            for t in self.floating_texts:
                t.update()
            
            if self.current_ball.is_launched:
                if abs(self.current_ball.vx) < 0.5 and abs(self.current_ball.vy) < 0.5:
                    if self.current_ball_index < len(self.balls_available) - 1:
                        self.current_ball_index += 1
                        self.spawn_new_ball()
                        
            self.check_win_condition()
            
    def draw(self):
        self.button_hover = None
        
        if self.state == STATE_MENU:
            self.draw_menu()
        elif self.state == STATE_LEVEL_SELECT:
            self.draw_level_select()
        elif self.state == STATE_PLAYING:
            self.draw_game()
        elif self.state == STATE_PAUSED:
            self.draw_paused()
        elif self.state == STATE_LEVEL_COMPLETE:
            self.draw_level_complete()
        elif self.state == STATE_GAME_OVER:
            self.draw_game_over()
            
        pygame.display.flip()
        
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
            
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()