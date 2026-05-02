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
        
        if len(color) == 4:
            fill_color = color
        else:
            fill_color = (*color, 255)
        
        pygame.draw.rect(surface, fill_color, (r, 0, w - 2 * r, h))
        pygame.draw.rect(surface, fill_color, (0, r, w, h - 2 * r))
        
        pygame.draw.circle(surface, fill_color, (r, r), r)
        pygame.draw.circle(surface, fill_color, (w - r, r), r)
        pygame.draw.circle(surface, fill_color, (r, h - r), r)
        pygame.draw.circle(surface, fill_color, (w - r, h - r), r)
        
        if border_width > 0 and border_color:
            border_surface = pygame.Surface((w, h), pygame.SRCALPHA)
            if len(border_color) == 4:
                b_color = border_color
            else:
                b_color = (*border_color, 255)
            
            pygame.draw.rect(border_surface, b_color, (r, 0, w - 2 * r, border_width))
            pygame.draw.rect(border_surface, b_color, (r, h - border_width, w - 2 * r, border_width))
            pygame.draw.rect(border_surface, b_color, (0, r, border_width, h - 2 * r))
            pygame.draw.rect(border_surface, b_color, (w - border_width, r, border_width, h - 2 * r))
            pygame.draw.circle(border_surface, b_color, (r, r), r, border_width)
            pygame.draw.circle(border_surface, b_color, (w - r, r), r, border_width)
            pygame.draw.circle(border_surface, b_color, (r, h - r), r, border_width)
            pygame.draw.circle(border_surface, b_color, (w - r, h - r), r, border_width)
            surface.blit(border_surface, (0, 0))
            
        screen.blit(surface, (x, y))
    else:
        if len(color) == 4:
            s = pygame.Surface((w, h), pygame.SRCALPHA)
            s.fill(color)
            screen.blit(s, (x, y))
        else:
            pygame.draw.rect(screen, color, rect)
        if border_width > 0 and border_color:
            pygame.draw.rect(screen, border_color, rect, border_width)

def draw_gradient_rect(screen, colors, rect, vertical=True):
    x, y, w, h = rect
    surface = pygame.Surface((w, h), pygame.SRCALPHA)
    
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
            pygame.draw.line(surface, (r, g, b, 255), (0, i), (w, i))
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
            pygame.draw.line(surface, (r, g, b, 255), (i, 0), (i, h))
    
    screen.blit(surface, (x, y))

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
            box_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            
            wood_gradient = [self.light_color, self.color, (80, 50, 20)]
            draw_gradient_rect(box_surface, wood_gradient, (0, 0, self.width, self.height), vertical=False)
            
            highlight_surface = pygame.Surface((self.width - 10, self.height // 3), pygame.SRCALPHA)
            draw_gradient_rect(highlight_surface, [(255, 255, 255, 80), (255, 255, 255, 0)], 
                              (0, 0, self.width - 10, self.height // 3), vertical=True)
            box_surface.blit(highlight_surface, (5, 3))
            
            for i in range(4):
                line_x = 10 + i * (self.width // 5)
                pygame.draw.line(box_surface, (60, 35, 15), (line_x, 5), (line_x, self.height - 5), 2)
                pygame.draw.line(box_surface, (50, 30, 10), (line_x + 1, 5), (line_x + 1, self.height - 5), 1)
            
            nail_positions = [(8, 8), (self.width - 12, 8), (8, self.height - 12), (self.width - 12, self.height - 12)]
            for nx, ny in nail_positions:
                pygame.draw.circle(box_surface, (80, 80, 80), (nx + 2, ny + 2), 4)
                pygame.draw.circle(box_surface, (120, 120, 120), (nx, ny), 3)
            
            draw_rounded_rect(box_surface, (50, 30, 10), (0, 0, self.width, self.height), 8, border_width=3)
            
            screen.blit(box_surface, (draw_x, draw_y))
            
        elif self.obstacle_type == 'stone':
            stone_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            
            stone_gradient = [self.light_color, self.color, (60, 60, 60)]
            draw_gradient_rect(stone_surface, stone_gradient, (0, 0, self.width, self.height), vertical=True)
            
            highlight_surface = pygame.Surface((self.width - 10, self.height // 4), pygame.SRCALPHA)
            draw_gradient_rect(highlight_surface, [(255, 255, 255, 60), (255, 255, 255, 0)], 
                              (0, 0, self.width - 10, self.height // 4), vertical=True)
            stone_surface.blit(highlight_surface, (5, 5))
            
            for i in range(4):
                for j in range(3):
                    crack_x = 15 + i * (self.width // 5) + random.randint(-3, 3)
                    crack_y = 20 + j * (self.height // 4) + random.randint(-3, 3)
                    crack_size = random.randint(3, 6)
                    
                    pygame.draw.circle(stone_surface, (70, 70, 70), (crack_x, crack_y), crack_size)
                    pygame.draw.circle(stone_surface, (50, 50, 50), (crack_x + 1, crack_y + 1), crack_size - 1)
            
            draw_rounded_rect(stone_surface, (40, 40, 40), (0, 0, self.width, self.height), 6, border_width=3)
            
            screen.blit(stone_surface, (draw_x, draw_y))
            
        elif self.obstacle_type == 'monster':
            center_x = draw_x + self.width // 2
            center_y = draw_y + self.height // 2
            
            body_surface = pygame.Surface((self.width, self.height + 30), pygame.SRCALPHA)
            
            body_gradient = [self.light_color, self.color, (40, 100, 40)]
            draw_gradient_circle(body_surface, body_gradient, (self.width // 2, self.height // 2 + 15), self.width // 2)
            
            shadow_surface = pygame.Surface((self.width, 20), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow_surface, (0, 0, 0, 50), (5, 5, self.width - 10, 15))
            screen.blit(shadow_surface, (draw_x, draw_y + self.height - 5))
            
            antenna_height = self.height // 3
            antenna_swing = math.sin(pygame.time.get_ticks() * 0.005) * 3
            
            pygame.draw.line(body_surface, self.color, 
                            (self.width // 4, self.height - 10), 
                            (self.width // 4 + antenna_swing, self.height - 10 - antenna_height), 5)
            pygame.draw.line(body_surface, self.color, 
                            (self.width * 3 // 4, self.height - 10), 
                            (self.width * 3 // 4 - antenna_swing, self.height - 10 - antenna_height), 5)
            
            antenna_ball_color = (150, 255, 150)
            if int(pygame.time.get_ticks() / 300) % 2 == 0:
                antenna_ball_color = (200, 255, 200)
            
            pygame.draw.circle(body_surface, antenna_ball_color, 
                             (int(self.width // 4 + antenna_swing), self.height - 10 - antenna_height), 6)
            pygame.draw.circle(body_surface, antenna_ball_color, 
                             (int(self.width * 3 // 4 - antenna_swing), self.height - 10 - antenna_height), 6)
            pygame.draw.circle(body_surface, (255, 255, 255), 
                             (int(self.width // 4 + antenna_swing) - 2, self.height - 10 - antenna_height - 2), 2)
            pygame.draw.circle(body_surface, (255, 255, 255), 
                             (int(self.width * 3 // 4 - antenna_swing) - 2, self.height - 10 - antenna_height - 2), 2)
            
            highlight_surface = pygame.Surface((self.width // 2, self.height // 3), pygame.SRCALPHA)
            draw_gradient_circle(highlight_surface, [(255, 255, 255, 80), (255, 255, 255, 0)], 
                                (self.width // 4, self.height // 6), self.width // 4)
            body_surface.blit(highlight_surface, (self.width // 4, self.height // 6))
            
            screen.blit(body_surface, (draw_x, draw_y - 15))
            
            eye_offset = self.width // 5
            eye_y = center_y - self.height // 8
            
            eye_bg_surface = pygame.Surface((self.width // 3 + 10, self.height // 5), pygame.SRCALPHA)
            draw_rounded_rect(eye_bg_surface, (255, 255, 255, 200), 
                            (0, 0, self.width // 3 + 10, self.height // 5), 10)
            screen.blit(eye_bg_surface, (center_x - self.width // 3 - 5, eye_y - self.height // 10))
            
            pygame.draw.circle(screen, WHITE, (center_x - eye_offset, eye_y), self.width // 5)
            pygame.draw.circle(screen, WHITE, (center_x + eye_offset, eye_y), self.width // 5)
            
            blink_phase = int(pygame.time.get_ticks() / 2000) % 10
            if blink_phase < 8:
                pupil_offset_x = 2
                pygame.draw.circle(screen, (30, 30, 30), (center_x - eye_offset + pupil_offset_x, eye_y), self.width // 12)
                pygame.draw.circle(screen, (30, 30, 30), (center_x + eye_offset + pupil_offset_x, eye_y), self.width // 12)
                
                pygame.draw.circle(screen, WHITE, (center_x - eye_offset + pupil_offset_x - 2, eye_y - 2), self.width // 24)
                pygame.draw.circle(screen, WHITE, (center_x + eye_offset + pupil_offset_x - 2, eye_y - 2), self.width // 24)
            else:
                pygame.draw.line(screen, (30, 30, 30), 
                                (center_x - eye_offset - self.width // 8, eye_y), 
                                (center_x - eye_offset + self.width // 8, eye_y), 3)
                pygame.draw.line(screen, (30, 30, 30), 
                                (center_x + eye_offset - self.width // 8, eye_y), 
                                (center_x + eye_offset + self.width // 8, eye_y), 3)
            
            mouth_y = center_y + self.height // 6
            mouth_width = self.width // 3
            mouth_height = self.height // 6
            
            mouth_surface = pygame.Surface((mouth_width, mouth_height), pygame.SRCALPHA)
            pygame.draw.ellipse(mouth_surface, (30, 20, 20), (0, 0, mouth_width, mouth_height))
            pygame.draw.ellipse(mouth_surface, (255, 100, 100), (2, 2, mouth_width - 4, mouth_height // 2))
            
            screen.blit(mouth_surface, (center_x - mouth_width // 2, mouth_y))
            
            pygame.draw.arc(screen, (20, 10, 10), 
                           (center_x - mouth_width // 2 - 2, mouth_y - 2, mouth_width + 4, mouth_height + 4), 
                           0.1, math.pi - 0.1, 3)
        
        if self.damage_animation > 0:
            flash_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            alpha = int(180 * (self.damage_animation / 20))
            
            if self.obstacle_type == 'monster':
                flash_color = (255, 100, 100, alpha)
            else:
                flash_color = (255, 255, 255, alpha)
                
            pygame.draw.rect(flash_surface, flash_color, (0, 0, self.width, self.height))
            screen.blit(flash_surface, (draw_x, draw_y))
            
        health_percent = self.health / self.max_health
        if health_percent < 1:
            bar_width = self.width + 10
            bar_height = 10
            bar_x = draw_x - 5
            bar_y = draw_y - 20
            
            bar_bg_surface = pygame.Surface((bar_width, bar_height + 6), pygame.SRCALPHA)
            draw_rounded_rect(bar_bg_surface, (0, 0, 0, 100), (0, 0, bar_width, bar_height + 6), 5)
            screen.blit(bar_bg_surface, (bar_x, bar_y - 3))
            
            pygame.draw.rect(screen, DARK_GRAY, (bar_x + 2, bar_y, bar_width - 4, bar_height), border_radius=4)
            
            if health_percent > 0.5:
                health_color = GREEN
                health_gradient = [(80, 200, 80), (100, 255, 100), (80, 200, 80)]
            elif health_percent > 0.25:
                health_color = YELLOW
                health_gradient = [(200, 200, 80), (255, 255, 100), (200, 200, 80)]
            else:
                health_color = RED
                health_gradient = [(200, 80, 80), (255, 100, 100), (200, 80, 80)]
            
            filled_width = int((bar_width - 4) * health_percent)
            if filled_width > 0:
                health_bar_surface = pygame.Surface((filled_width, bar_height - 2), pygame.SRCALPHA)
                draw_gradient_rect(health_bar_surface, health_gradient, (0, 0, filled_width, bar_height - 2), vertical=True)
                screen.blit(health_bar_surface, (bar_x + 2, bar_y + 1))
            
            pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2, border_radius=4)

class Slingshot:
    def __init__(self):
        self.x = SLINGSHOT_X
        self.y = SLINGSHOT_Y
        self.is_dragging = False
        self.drag_start = (self.x, self.y)
        self.drag_end = (self.x, self.y - 40)
        self.release_position = (self.x, self.y)
        self.anchor_x = self.x
        self.anchor_y = self.y - 40
        
    def get_pull_vector(self):
        dx = self.drag_end[0] - self.anchor_x
        dy = self.drag_end[1] - self.anchor_y
        return dx, dy
    
    def get_pull_distance(self):
        dx, dy = self.get_pull_vector()
        return math.sqrt(dx * dx + dy * dy)
    
    def get_launch_direction(self):
        dx, dy = self.get_pull_vector()
        distance = math.sqrt(dx * dx + dy * dy)
        if distance < 5:
            return 0, 0
        return -dx / distance, -dy / distance
    
    def get_launch_power(self):
        distance = self.get_pull_distance()
        return min(distance / SLINGSHOT_MAX_PULL, 1.0)
    
    def get_launch_velocity(self):
        direction_x, direction_y = self.get_launch_direction()
        power = self.get_launch_power()
        speed = power * SLINGSHOT_MAX_PULL * SLINGSHOT_POWER
        return direction_x * speed, direction_y * speed
    
    def set_drag_position(self, mouse_x, mouse_y):
        dx = mouse_x - self.anchor_x
        dy = mouse_y - self.anchor_y
        distance = math.sqrt(dx * dx + dy * dy)
        
        if distance > SLINGSHOT_MAX_PULL:
            ratio = SLINGSHOT_MAX_PULL / distance
            self.drag_end = (
                int(self.anchor_x + dx * ratio),
                int(self.anchor_y + dy * ratio)
            )
        else:
            self.drag_end = (mouse_x, mouse_y)
    
    def get_ball_position(self):
        return self.drag_end
    
    def reset_position(self):
        self.drag_end = (self.anchor_x, self.anchor_y)
        self.is_dragging = False
    
    def draw(self, screen):
        fork_width = 25
        fork_height = 80
        base_width = 70
        base_height = 25
        
        base_surface = pygame.Surface((base_width + 20, base_height + 10), pygame.SRCALPHA)
        draw_gradient_rect(base_surface, [(50, 30, 15), (80, 50, 25), (60, 40, 20)], 
                          (10, 5, base_width, base_height), vertical=True)
        draw_rounded_rect(base_surface, (40, 25, 10), (10, 5, base_width, base_height), 8, border_width=2)
        screen.blit(base_surface, (self.x - base_width // 2 - 10, self.y + 35))
        
        left_fork_rect = pygame.Rect(self.x - fork_width - 10, self.y - 45, 20, fork_height + 10)
        right_fork_rect = pygame.Rect(self.x + fork_width - 10, self.y - 45, 20, fork_height + 10)
        
        fork_surface1 = pygame.Surface((left_fork_rect.width + 4, left_fork_rect.height + 4), pygame.SRCALPHA)
        draw_gradient_rect(fork_surface1, [(60, 35, 18), (110, 65, 35), (140, 90, 55)], 
                          (2, 2, left_fork_rect.width, left_fork_rect.height), vertical=False)
        draw_rounded_rect(fork_surface1, (45, 28, 12), (2, 2, left_fork_rect.width, left_fork_rect.height), 6, border_width=2)
        screen.blit(fork_surface1, (left_fork_rect.x - 2, left_fork_rect.y - 2))
        
        fork_surface2 = pygame.Surface((right_fork_rect.width + 4, right_fork_rect.height + 4), pygame.SRCALPHA)
        draw_gradient_rect(fork_surface2, [(60, 35, 18), (110, 65, 35), (140, 90, 55)], 
                          (2, 2, right_fork_rect.width, right_fork_rect.height), vertical=False)
        draw_rounded_rect(fork_surface2, (45, 28, 12), (2, 2, right_fork_rect.width, right_fork_rect.height), 6, border_width=2)
        screen.blit(fork_surface2, (right_fork_rect.x - 2, right_fork_rect.y - 2))
        
        band_thickness = 10
        left_attach = (self.x - fork_width, self.y - 35)
        right_attach = (self.x + fork_width, self.y - 35)
        
        if self.is_dragging:
            band_color = (190, 160, 120)
            band_stretch = (160, 130, 90)
            
            pygame.draw.line(screen, band_stretch, left_attach, self.drag_end, band_thickness)
            pygame.draw.line(screen, band_stretch, right_attach, self.drag_end, band_thickness)
            
            pygame.draw.line(screen, (220, 190, 150), left_attach, self.drag_end, band_thickness - 3)
            pygame.draw.line(screen, (220, 190, 150), right_attach, self.drag_end, band_thickness - 3)
            
            power = self.get_launch_power()
            if power > 0.05:
                direction_x, direction_y = self.get_launch_direction()
                
                if abs(direction_x) > 0.01 or abs(direction_y) > 0.01:
                    arrow_length = 40 + power * 50
                    arrow_start_x = self.drag_end[0]
                    arrow_start_y = self.drag_end[1]
                    arrow_end_x = arrow_start_x + direction_x * arrow_length
                    arrow_end_y = arrow_start_y + direction_y * arrow_length
                    
                    if power > 0.7:
                        arrow_color = (255, 80, 80)
                        arrow_glow = (255, 150, 150, 100)
                    elif power > 0.4:
                        arrow_color = (255, 200, 80)
                        arrow_glow = (255, 220, 150, 100)
                    else:
                        arrow_color = (80, 255, 80)
                        arrow_glow = (150, 255, 150, 100)
                    
                    arrow_surface = pygame.Surface((int(arrow_length + 30), 40), pygame.SRCALPHA)
                    draw_gradient_circle(arrow_surface, [arrow_glow, (255, 255, 255, 0)], 
                                        (15, 20), 15)
                    
                    angle = math.atan2(direction_y, direction_x)
                    arrow_head_size = 15
                    head_x1 = arrow_end_x - math.cos(angle - 0.6) * arrow_head_size
                    head_y1 = arrow_end_y - math.sin(angle - 0.6) * arrow_head_size
                    head_x2 = arrow_end_x - math.cos(angle + 0.6) * arrow_head_size
                    head_y2 = arrow_end_y - math.sin(angle + 0.6) * arrow_head_size
                    
                    pygame.draw.line(screen, arrow_color, 
                                    (int(arrow_start_x), int(arrow_start_y)), 
                                    (int(arrow_end_x), int(arrow_end_y)), 6)
                    
                    pygame.draw.polygon(screen, arrow_color, [
                        (int(arrow_end_x), int(arrow_end_y)),
                        (int(head_x1), int(head_y1)),
                        (int(head_x2), int(head_y2))
                    ])
                    
                    pygame.draw.line(screen, (255, 255, 255, 150), 
                                    (int(arrow_start_x), int(arrow_start_y) - 2), 
                                    (int(arrow_end_x), int(arrow_end_y) - 2), 2)
        else:
            band_color = (210, 180, 140)
            pygame.draw.line(screen, band_color, left_attach, right_attach, band_thickness)
            pygame.draw.line(screen, (230, 200, 160), left_attach, right_attach, band_thickness - 3)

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
            self.slingshot.reset_position()
            
    def calculate_trajectory(self, start_x, start_y, vx, vy, steps=80, ball_radius=15):
        points = []
        x, y = start_x, start_y
        temp_vx, temp_vy = vx, vy
        
        for step in range(steps):
            points.append((int(x), int(y), step))
            temp_vy += GRAVITY
            temp_vx *= AIR_RESISTANCE
            temp_vy *= AIR_RESISTANCE
            x += temp_vx
            y += temp_vy
            
            if y + ball_radius >= SCREEN_HEIGHT - 50 or x < -ball_radius or x > SCREEN_WIDTH + ball_radius:
                if y + ball_radius >= SCREEN_HEIGHT - 50:
                    points.append((int(x), int(SCREEN_HEIGHT - 50 - ball_radius), step + 1))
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
        
        mountain_colors = [(100, 140, 100), (120, 160, 120), (140, 180, 140)]
        mountain_heights = [120, 150, 100]
        mountain_x_offsets = [0, 300, 600]
        
        for i, (color, height, x_offset) in enumerate(zip(mountain_colors, mountain_heights, mountain_x_offsets)):
            mountain_surface = pygame.Surface((SCREEN_WIDTH, height), pygame.SRCALPHA)
            mountain_points = [
                (x_offset, height),
                (x_offset + 200, height - 80),
                (x_offset + 400, height)
            ]
            pygame.draw.polygon(mountain_surface, color, mountain_points)
            pygame.draw.polygon(mountain_surface, (255, 255, 255, 180), [
                (x_offset + 180, height - 70),
                (x_offset + 200, height - 80),
                (x_offset + 220, height - 70),
                (x_offset + 200, height - 60)
            ])
            self.screen.blit(mountain_surface, (0, SCREEN_HEIGHT - 50 - height))
        
        ground_surface = pygame.Surface((SCREEN_WIDTH, 60), pygame.SRCALPHA)
        draw_gradient_rect(ground_surface, [(60, 130, 60), (80, 150, 80), (50, 120, 50)], 
                          (0, 0, SCREEN_WIDTH, 60), vertical=True)
        self.screen.blit(ground_surface, (0, SCREEN_HEIGHT - 60))
        
        top_grass_surface = pygame.Surface((SCREEN_WIDTH, 15), pygame.SRCALPHA)
        draw_gradient_rect(top_grass_surface, [(100, 180, 100), (80, 160, 80)], 
                          (0, 0, SCREEN_WIDTH, 15), vertical=True)
        self.screen.blit(top_grass_surface, (0, SCREEN_HEIGHT - 60))
        
        for i in range(SCREEN_WIDTH // 20):
            grass_x = i * 20 + random.randint(-3, 3)
            grass_base_y = SCREEN_HEIGHT - 60
            grass_height = random.randint(8, 18)
            
            for j in range(3):
                blade_x = grass_x + j * 4 - 4
                blade_height = grass_height + random.randint(-3, 3)
                curve = random.randint(-2, 2)
                
                pygame.draw.line(self.screen, (40, 100, 40), 
                                (blade_x, grass_base_y), 
                                (blade_x + curve, grass_base_y - blade_height), 2)
        
        flower_positions = [(100, SCREEN_HEIGHT - 65), (350, SCREEN_HEIGHT - 68), 
                           (600, SCREEN_HEIGHT - 63), (850, SCREEN_HEIGHT - 66)]
        flower_colors = [(255, 150, 200), (255, 255, 150), (200, 150, 255), (255, 200, 150)]
        
        for (x, y), color in zip(flower_positions, flower_colors):
            pygame.draw.line(self.screen, (50, 120, 50), (x, y + 5), (x, y + 15), 2)
            for angle in range(0, 360, 72):
                petal_x = x + math.cos(math.radians(angle)) * 5
                petal_y = y + math.sin(math.radians(angle)) * 5
                pygame.draw.circle(self.screen, color, (int(petal_x), int(petal_y)), 4)
            pygame.draw.circle(self.screen, (255, 220, 100), (x, y), 3)
        
        sun_x, sun_y = 950, 70
        sun_surface = pygame.Surface((140, 140), pygame.SRCALPHA)
        
        for r in range(70, 0, -1):
            alpha = int(80 * (1 - r / 70))
            pygame.draw.circle(sun_surface, (255, 255, 180, alpha), (70, 70), r)
        
        for angle in range(0, 360, 30):
            ray_x = 70 + math.cos(math.radians(angle)) * 50
            ray_y = 70 + math.sin(math.radians(angle)) * 50
            pygame.draw.line(sun_surface, (255, 220, 100, 150), 
                           (70, 70), (int(ray_x), int(ray_y)), 4)
        
        pygame.draw.circle(sun_surface, (*YELLOW, 255), (70, 70), 40)
        pygame.draw.circle(sun_surface, (255, 255, 150, 255), (65, 65), 18)
        
        pygame.draw.circle(sun_surface, (80, 60, 40, 255), (60, 70), 4)
        pygame.draw.circle(sun_surface, (80, 60, 40, 255), (80, 70), 4)
        
        smile_surface = pygame.Surface((30, 15), pygame.SRCALPHA)
        pygame.draw.arc(smile_surface, (80, 60, 40, 255), (0, 0, 30, 15), 0.2, math.pi - 0.2, 3)
        sun_surface.blit(smile_surface, (55, 78))
        
        self.screen.blit(sun_surface, (sun_x - 70, sun_y - 70))
        
        time = pygame.time.get_ticks() * 0.02
        for i, offset in enumerate(self.cloud_offsets):
            cloud_x = ((offset + time + i * 150) % (SCREEN_WIDTH + 250)) - 125
            cloud_y = 70 + i * 35
            
            cloud_surface = pygame.Surface((150, 70), pygame.SRCALPHA)
            
            pygame.draw.circle(cloud_surface, (255, 255, 255, 220), (50, 35), 30)
            pygame.draw.circle(cloud_surface, (255, 255, 255, 240), (90, 40), 25)
            pygame.draw.circle(cloud_surface, (255, 255, 255, 200), (25, 40), 20)
            pygame.draw.circle(cloud_surface, (255, 255, 255, 220), (70, 30), 28)
            pygame.draw.circle(cloud_surface, (255, 255, 255, 180), (110, 35), 18)
            
            self.screen.blit(cloud_surface, (cloud_x, cloud_y))
            
    def draw_button(self, rect, text, base_color, hover_color=None, text_color=WHITE, border_radius=15, center_text=True):
        is_hover = rect.collidepoint(self.mouse_pos)
        
        colors = hover_color if (is_hover and hover_color) else base_color
        
        button_surface = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        
        if isinstance(colors, list) and len(colors) >= 1:
            main_color = colors[len(colors) // 2]
            if len(main_color) == 3:
                main_color = (*main_color, 255)
            
            draw_rounded_rect(button_surface, main_color, (0, 0, rect.width, rect.height), border_radius)
            
            if len(colors) >= 2:
                highlight_surface = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
                lighter_color = colors[0]
                if len(lighter_color) == 3:
                    lighter_color = (*lighter_color, 150)
                draw_rounded_rect(highlight_surface, lighter_color, (0, 0, rect.width, rect.height // 2), border_radius)
                button_surface.blit(highlight_surface, (0, 0))
        else:
            fill_color = colors
            if len(fill_color) == 3:
                fill_color = (*fill_color, 255)
            draw_rounded_rect(button_surface, fill_color, (0, 0, rect.width, rect.height), border_radius)
        
        border_color = (180, 180, 180, 255) if not is_hover else (255, 255, 255, 255)
        draw_rounded_rect(button_surface, border_color, (0, 0, rect.width, rect.height), border_radius, border_width=3)
        
        text_font = GameAssets.get_font(FONT_SIZE['medium'], bold=True)
        
        shadow_surface = text_font.render(text, True, (0, 0, 0))
        shadow_surface.set_alpha(100)
        
        text_surface = text_font.render(text, True, text_color)
        
        if center_text:
            text_x = (rect.width - text_surface.get_width()) // 2
            text_y = (rect.height - text_surface.get_height()) // 2
        else:
            text_x = 20
            text_y = (rect.height - text_surface.get_height()) // 2
        
        button_surface.blit(shadow_surface, (text_x + 2, text_y + 2))
        button_surface.blit(text_surface, (text_x, text_y))
        
        self.screen.blit(button_surface, (rect.x, rect.y))
        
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
        
        title_bg = pygame.Surface((400, 80), pygame.SRCALPHA)
        title_bg.fill((0, 0, 0, 100))
        draw_rounded_rect(title_bg, (120, 60, 160), (0, 0, 400, 80), 40, border_width=3, border_color=(200, 150, 255))
        self.screen.blit(title_bg, (SCREEN_WIDTH // 2 - 200, 30))
        
        GameAssets.draw_text(self.screen, "选择关卡", SCREEN_WIDTH // 2, 70, FONT_SIZE['subtitle'], WHITE, center=True, bold=True)
        
        back_button = pygame.Rect(50, 40, 120, 50)
        back_colors = [(140, 40, 40), (180, 60, 60), (220, 80, 80)]
        back_hover = [(160, 50, 50), (200, 70, 70), (240, 90, 90)]
        is_back_hover = self.draw_button(back_button, "返回", back_colors, back_hover)
        self.button_hover = 'back' if is_back_hover else None
        
        level_buttons = []
        card_width = 170
        card_height = 180
        spacing_x = 50
        spacing_y = 40
        
        total_cols = 4
        start_x = (SCREEN_WIDTH - (total_cols * card_width + (total_cols - 1) * spacing_x)) // 2
        start_y = 140
        
        for i, level in enumerate(LEVELS):
            col = i % total_cols
            row = i // total_cols
            x = start_x + col * (card_width + spacing_x)
            y = start_y + row * (card_height + spacing_y)
            
            is_unlocked = (i + 1) in self.levels_unlocked
            button_rect = pygame.Rect(x, y, card_width, card_height)
            
            is_hover = button_rect.collidepoint(self.mouse_pos)
            
            if is_unlocked:
                if is_hover:
                    colors = [(80, 140, 80), (100, 170, 100), (120, 200, 120)]
                else:
                    colors = [(60, 120, 60), (80, 150, 80), (100, 180, 100)]
            else:
                colors = [(50, 50, 50), (70, 70, 70), (90, 90, 90)]
            
            card_surface = pygame.Surface((card_width, card_height), pygame.SRCALPHA)
            draw_gradient_rect(card_surface, colors, (0, 0, card_width, card_height), vertical=True)
            
            if is_hover and is_unlocked:
                glow_surface = pygame.Surface((card_width + 10, card_height + 10), pygame.SRCALPHA)
                draw_rounded_rect(glow_surface, (255, 255, 200, 100), (0, 0, card_width + 10, card_height + 10), 25)
                self.screen.blit(glow_surface, (x - 5, y - 5))
                self.button_hover = f'level_{i}'
            
            border_color = GOLD if is_hover and is_unlocked else (100, 100, 100)
            draw_rounded_rect(card_surface, border_color, (0, 0, card_width, card_height), 20, border_width=4)
            
            header_surface = pygame.Surface((card_width - 20, 40), pygame.SRCALPHA)
            if is_unlocked:
                header_color = (80, 60, 40, 150)
            else:
                header_color = (40, 40, 40, 150)
            draw_rounded_rect(header_surface, header_color, (0, 0, card_width - 20, 40), 10)
            card_surface.blit(header_surface, (10, 10))
            
            level_num_font = GameAssets.get_font(FONT_SIZE['medium'], bold=True)
            level_num_surface = level_num_font.render(f"第 {i + 1} 关", True, WHITE)
            level_num_rect = level_num_surface.get_rect(center=(card_width // 2, 30))
            card_surface.blit(level_num_surface, level_num_rect)
            
            name_font = GameAssets.get_font(FONT_SIZE['small'], bold=True)
            name_lines = self.wrap_text(level['name'], name_font, card_width - 20)
            for j, line in enumerate(name_lines):
                name_surface = name_font.render(line, True, WHITE)
                name_rect = name_surface.get_rect(center=(card_width // 2, 65 + j * 20))
                card_surface.blit(name_surface, name_rect)
            
            difficulty = level.get('difficulty', '普通')
            if difficulty == '简单':
                diff_color = (100, 255, 100)
                diff_bg = (50, 150, 50, 150)
            elif difficulty == '普通':
                diff_color = (255, 255, 100)
                diff_bg = (150, 150, 50, 150)
            elif difficulty == '困难':
                diff_color = (255, 180, 100)
                diff_bg = (150, 100, 50, 150)
            else:
                diff_color = (255, 100, 100)
                diff_bg = (150, 50, 50, 150)
            
            diff_bg_surface = pygame.Surface((80, 22), pygame.SRCALPHA)
            draw_rounded_rect(diff_bg_surface, diff_bg, (0, 0, 80, 22), 11)
            card_surface.blit(diff_bg_surface, (card_width // 2 - 40, 95))
            
            diff_font = GameAssets.get_font(FONT_SIZE['tiny'], bold=True)
            diff_surface = diff_font.render(difficulty, True, diff_color)
            diff_rect = diff_surface.get_rect(center=(card_width // 2, 106))
            card_surface.blit(diff_surface, diff_rect)
            
            stars = self.level_stars.get(i, 0)
            
            star_y = 130
            star_spacing = 35
            for star_idx in range(3):
                star_x = card_width // 2 - star_spacing + star_idx * star_spacing
                is_filled = star_idx < stars
                
                if is_filled:
                    star_font = GameAssets.get_font(FONT_SIZE['large'], bold=True)
                    star_surface = star_font.render("★", True, GOLD)
                else:
                    star_font = GameAssets.get_font(FONT_SIZE['large'])
                    star_color = (150, 150, 150) if is_unlocked else (80, 80, 80)
                    star_surface = star_font.render("☆", True, star_color)
                
                star_rect = star_surface.get_rect(center=(star_x, star_y))
                card_surface.blit(star_surface, star_rect)
            
            if not is_unlocked:
                lock_overlay = pygame.Surface((card_width, card_height), pygame.SRCALPHA)
                lock_overlay.fill((0, 0, 0, 120))
                
                lock_center_x = card_width // 2
                lock_center_y = card_height - 45
                
                lock_surface = pygame.Surface((50, 55), pygame.SRCALPHA)
                
                lock_body_rect = (5, 20, 40, 30)
                draw_rounded_rect(lock_surface, (100, 100, 100), lock_body_rect, 5)
                draw_rounded_rect(lock_surface, (150, 150, 150), lock_body_rect, 5, border_width=2)
                
                pygame.draw.circle(lock_surface, (120, 120, 120), (25, 15), 10)
                pygame.draw.circle(lock_surface, (170, 170, 170), (25, 15), 10, 2)
                pygame.draw.rect(lock_surface, (120, 120, 120), (15, 15, 20, 10))
                
                keyhole_surface = pygame.Surface((12, 15), pygame.SRCALPHA)
                draw_rounded_rect(keyhole_surface, (50, 50, 50), (0, 0, 12, 15), 6)
                lock_surface.blit(keyhole_surface, (19, 25))
                
                lock_overlay.blit(lock_surface, (lock_center_x - 25, lock_center_y - 25))
                
                lock_text_font = GameAssets.get_font(FONT_SIZE['small'], bold=True)
                lock_text_surface = lock_text_font.render("已锁定", True, (180, 180, 180))
                lock_text_rect = lock_text_surface.get_rect(center=(card_width // 2, card_height - 15))
                lock_overlay.blit(lock_text_surface, lock_text_rect)
                
                card_surface.blit(lock_overlay, (0, 0))
            
            self.screen.blit(card_surface, (x, y))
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
            vx, vy = self.slingshot.get_launch_velocity()
            
            if abs(vx) > 0.1 or abs(vy) > 0.1:
                ball_config = BALL_TYPES[self.current_ball.ball_type]
                trajectory = self.calculate_trajectory(
                    self.slingshot.drag_end[0], 
                    self.slingshot.drag_end[1], 
                    vx, vy,
                    ball_radius=ball_config['radius']
                )
                
                for i, (x, y, step) in enumerate(trajectory):
                    if i % 3 == 0:
                        size = max(4, 12 - step // 6)
                        alpha = max(60, 220 - step * 3)
                        
                        surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                        
                        if step < 15:
                            color = (*RED, alpha)
                        elif step < 40:
                            color = (*ORANGE, alpha)
                        else:
                            color = (*YELLOW, alpha)
                            
                        pygame.draw.circle(surface, color, (size, size), size)
                        self.screen.blit(surface, (x - size, y - size))
                
        self.slingshot.draw(self.screen)
        
        for ball in self.balls:
            if ball.is_active:
                ball.draw(self.screen)
                
        if not self.current_ball.is_launched and not self.slingshot.is_dragging:
            self.current_ball.draw(self.screen)
        
        hud_x = 20
        hud_y = 20
        hud_width = 220
        hud_content_height = 140
        
        power_bar_height = 55
        power_bar_space = 10
        
        left_hud_height = hud_content_height + (power_bar_height + power_bar_space if self.slingshot.is_dragging else 0)
        
        left_hud_bg = pygame.Surface((hud_width, left_hud_height), pygame.SRCALPHA)
        draw_rounded_rect(left_hud_bg, (0, 0, 0, 140), (0, 0, hud_width, left_hud_height), 15)
        draw_rounded_rect(left_hud_bg, (100, 150, 255, 60), (0, 0, hud_width, left_hud_height), 15, border_width=2)
        self.screen.blit(left_hud_bg, (hud_x, hud_y))
        
        GameAssets.draw_text(self.screen, "游戏状态", hud_x + 15, hud_y + 8, FONT_SIZE['small'], GOLD, bold=True)
        
        score_y = hud_y + 28
        GameAssets.draw_text(self.screen, f"★ 分数: {self.score}", hud_x + 15, score_y, FONT_SIZE['medium'], WHITE, bold=True)
        
        ball_config = BALL_TYPES[self.selected_ball_type]
        ball_y = score_y + 28
        GameAssets.draw_text(self.screen, f"● 球数: {self.current_ball_index + 1}/{len(self.balls_available)}", 
                             hud_x + 15, ball_y, FONT_SIZE['medium'], WHITE, bold=True)
        
        type_y = ball_y + 28
        GameAssets.draw_text(self.screen, f"类型: {ball_config['name']}", 
                             hud_x + 15, type_y, FONT_SIZE['small'], ball_config['color'], bold=True)
        GameAssets.draw_text(self.screen, ball_config['description'], 
                             hud_x + 15, type_y + 16, FONT_SIZE['tiny'], LIGHT_GRAY)
        
        if self.slingshot.is_dragging:
            power_bar_y = hud_y + hud_content_height + 5
            power_bar_width = hud_width - 30
            
            power_bg_surface = pygame.Surface((power_bar_width + 20, power_bar_height), pygame.SRCALPHA)
            draw_rounded_rect(power_bg_surface, (0, 0, 0, 100), (0, 0, power_bar_width + 20, power_bar_height), 10)
            self.screen.blit(power_bg_surface, (hud_x - 5, power_bar_y - 5))
            
            power_percent = self.slingshot.get_launch_power()
            
            GameAssets.draw_text(self.screen, "发射力度", hud_x + 10, power_bar_y + 2, FONT_SIZE['tiny'], GOLD, bold=True)
            
            bar_x = hud_x + 10
            bar_y = power_bar_y + 18
            bar_width = power_bar_width
            bar_height = 24
            
            pygame.draw.rect(self.screen, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height), border_radius=8)
            
            filled_width = int(bar_width * power_percent)
            if filled_width > 0:
                for i in range(filled_width):
                    ratio = i / bar_width
                    if ratio < 0.33:
                        color = (80, 220, 80)
                    elif ratio < 0.66:
                        color = (255, 220, 80)
                    else:
                        color = (255, 80, 80)
                    pygame.draw.line(self.screen, color, 
                                     (bar_x + i, bar_y + 2), 
                                     (bar_x + i, bar_y + bar_height - 2))
            
            pygame.draw.rect(self.screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2, border_radius=8)
            
            power_text = f"{int(power_percent * 100)}%"
            GameAssets.draw_text(self.screen, power_text, 
                                bar_x + bar_width // 2, 
                                bar_y + 2, 
                                FONT_SIZE['tiny'], WHITE, center=True, bold=True)
            
            direction_x, direction_y = self.slingshot.get_launch_direction()
            if abs(direction_x) > 0.01 or abs(direction_y) > 0.01:
                angle = math.degrees(math.atan2(-direction_y, direction_x))
                if angle < 0:
                    angle += 360
                
                angle_bg = pygame.Surface((80, 20), pygame.SRCALPHA)
                draw_rounded_rect(angle_bg, (0, 0, 0, 120), (0, 0, 80, 20), 8)
                self.screen.blit(angle_bg, (hud_x - 5, power_bar_y + power_bar_height + 5))
                
                GameAssets.draw_text(self.screen, f"角度: {angle:.0f}°", 
                                     hud_x + 35, power_bar_y + power_bar_height + 8, 
                                     FONT_SIZE['tiny'], WHITE, center=True, bold=True)
        
        right_hud_x = SCREEN_WIDTH - 200
        right_hud_y = 20
        right_hud_width = 180
        right_hud_height = 110
        
        right_hud_bg = pygame.Surface((right_hud_width, right_hud_height), pygame.SRCALPHA)
        draw_rounded_rect(right_hud_bg, (0, 0, 0, 140), (0, 0, right_hud_width, right_hud_height), 15)
        draw_rounded_rect(right_hud_bg, (255, 180, 100, 60), (0, 0, right_hud_width, right_hud_height), 15, border_width=2)
        self.screen.blit(right_hud_bg, (right_hud_x, right_hud_y))
        
        GameAssets.draw_text(self.screen, "关卡信息", right_hud_x + 12, right_hud_y + 8, FONT_SIZE['small'], GOLD, bold=True)
        
        level_y = right_hud_y + 28
        level_text = f"第 {self.current_level + 1} 关"
        GameAssets.draw_text(self.screen, level_text, right_hud_x + 12, level_y, FONT_SIZE['small'], WHITE, bold=True)
        GameAssets.draw_text(self.screen, LEVELS[self.current_level]['name'], 
                             right_hud_x + 12, level_y + 18, FONT_SIZE['tiny'], LIGHT_GRAY)
        
        remaining_monsters = [o for o in self.obstacles if o.obstacle_type == 'monster' and not o.is_destroyed]
        monster_count_color = RED if len(remaining_monsters) > 0 else GREEN
        GameAssets.draw_text(self.screen, f"怪物: {len(remaining_monsters)}", 
                             right_hud_x + 12, level_y + 42, FONT_SIZE['small'], monster_count_color, bold=True)
        
        if self.current_level in self.level_stars:
            current_stars = self.level_stars[self.current_level]
            star_text = "★" * current_stars + "☆" * (3 - current_stars)
            GameAssets.draw_text(self.screen, star_text, right_hud_x + right_hud_width // 2, 
                                 level_y + 42, FONT_SIZE['small'], GOLD, center=True, bold=True)
        
        button_x = right_hud_x
        button_width = right_hud_width
        button_height = 38
        button_spacing = 8
        
        pause_button = pygame.Rect(button_x, right_hud_y + right_hud_height + 15, button_width, button_height)
        pause_colors = [(60, 100, 180), (80, 130, 210), (100, 160, 240)]
        pause_hover = [(80, 120, 200), (100, 150, 230), (120, 180, 255)]
        is_pause_hover = self.draw_button(pause_button, "暂停游戏", pause_colors, pause_hover)
        if is_pause_hover:
            self.button_hover = 'pause'
        
        restart_button = pygame.Rect(button_x, right_hud_y + right_hud_height + 15 + button_height + button_spacing, button_width, button_height)
        restart_colors = [(180, 60, 60), (210, 80, 80), (240, 100, 100)]
        restart_hover = [(200, 80, 80), (230, 100, 100), (255, 120, 120)]
        is_restart_hover = self.draw_button(restart_button, "重新开始", restart_colors, restart_hover)
        if is_restart_hover:
            self.button_hover = 'restart'
        
        ball_selector_buttons = []
        if not self.slingshot.is_dragging:
            ball_selector_buttons = self.draw_ball_selector()
        
        return pause_button, restart_button, ball_selector_buttons
        
    def draw_ball_selector(self):
        unique_ball_types = []
        seen = set()
        for ball_type in self.balls_available[self.current_ball_index:]:
            if ball_type not in seen:
                seen.add(ball_type)
                unique_ball_types.append(ball_type)
                
        if len(unique_ball_types) <= 1:
            return []
            
        selector_x = 25
        selector_y = 195
        button_width = 170
        button_height = 55
        spacing = 8
        
        total_height = len(unique_ball_types) * (button_height + spacing) + 35
        selector_surface = pygame.Surface((button_width + 20, total_height), pygame.SRCALPHA)
        
        draw_rounded_rect(selector_surface, (0, 0, 0, 140), (0, 0, button_width + 20, total_height), 12)
        draw_rounded_rect(selector_surface, (255, 200, 100, 50), (0, 0, button_width + 20, total_height), 12, border_width=2)
        
        title_surface = pygame.Surface((button_width + 10, 25), pygame.SRCALPHA)
        GameAssets.draw_text(title_surface, "弹药库", 10, 5, FONT_SIZE['small'], GOLD, bold=True)
        selector_surface.blit(title_surface, (5, 5))
        
        button_rects = []
        
        for i, ball_type in enumerate(unique_ball_types):
            button_rect = pygame.Rect(selector_x, selector_y + 25 + i * (button_height + spacing), button_width, button_height)
            button_rects.append((button_rect, ball_type))
            
            is_selected = ball_type == self.selected_ball_type
            is_hover = button_rect.collidepoint(self.mouse_pos)
            
            ball_config = BALL_TYPES[ball_type]
            
            button_surface = pygame.Surface((button_width, button_height), pygame.SRCALPHA)
            
            if is_selected:
                draw_gradient_rect(button_surface, ball_config['gradient'], (0, 0, button_width, button_height), vertical=True)
                
                selected_badge = pygame.Surface((50, 18), pygame.SRCALPHA)
                draw_rounded_rect(selected_badge, GOLD, (0, 0, 50, 18), 9)
                GameAssets.draw_text(selected_badge, "选中", 25, 2, FONT_SIZE['tiny'], BLACK, center=True, bold=True)
                button_surface.blit(selected_badge, (button_width - 55, 5))
            elif is_hover:
                lighter_gradient = [tuple(min(c + 40, 255) for c in color) for color in ball_config['gradient']]
                draw_gradient_rect(button_surface, lighter_gradient, (0, 0, button_width, button_height), vertical=True)
            else:
                faded_gradient = [tuple(int(c * 0.6) for c in color) for color in ball_config['gradient']]
                draw_gradient_rect(button_surface, faded_gradient, (0, 0, button_width, button_height), vertical=True)
            
            if is_selected:
                draw_rounded_rect(button_surface, GOLD, (0, 0, button_width, button_height), 12, border_width=3)
            elif is_hover:
                draw_rounded_rect(button_surface, WHITE, (0, 0, button_width, button_height), 12, border_width=2)
            else:
                draw_rounded_rect(button_surface, (100, 100, 100), (0, 0, button_width, button_height), 12, border_width=2)
                
            preview_center = (28, button_height // 2)
            
            ball_draw_surface = pygame.Surface((button_width, button_height), pygame.SRCALPHA)
            pygame.draw.circle(ball_draw_surface, ball_config['color'], preview_center, 16)
            
            highlight_surface = pygame.Surface((10, 10), pygame.SRCALPHA)
            pygame.draw.circle(highlight_surface, (255, 255, 255, 180), (5, 5), 5)
            ball_draw_surface.blit(highlight_surface, (preview_center[0] - 8, preview_center[1] - 8))
            
            text_x = 55
            GameAssets.draw_text(ball_draw_surface, ball_config['name'], text_x, button_height // 2 - 14, FONT_SIZE['small'], WHITE, bold=True)
            
            remaining = self.balls_available[self.current_ball_index:].count(ball_type)
            remaining_text = f"×{remaining}"
            GameAssets.draw_text(ball_draw_surface, remaining_text, text_x, button_height // 2 + 4, FONT_SIZE['medium'], GOLD, bold=True)
            
            desc_font = GameAssets.get_font(FONT_SIZE['tiny'])
            desc_lines = self.wrap_text(ball_config['description'], desc_font, 90)
            for j, line in enumerate(desc_lines):
                GameAssets.draw_text(ball_draw_surface, line, text_x, button_height // 2 + 18 + j * 12, FONT_SIZE['tiny'], LIGHT_GRAY)
            
            button_surface.blit(ball_draw_surface, (0, 0))
            
            button_offset_x = 10
            button_offset_y = 25 + i * (button_height + spacing)
            selector_surface.blit(button_surface, (button_offset_x, button_offset_y))
        
        self.screen.blit(selector_surface, (selector_x - 10, selector_y - 5))
        
        return button_rects
            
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
                    pause_button, restart_button, ball_selector_buttons = self.draw_game()
                    
                    if pause_button.collidepoint(event.pos):
                        self.state = STATE_PAUSED
                    elif restart_button.collidepoint(event.pos):
                        self.load_level(self.current_level)
                    else:
                        ball_selector_clicked = False
                        for button_rect, ball_type in ball_selector_buttons:
                            if button_rect.collidepoint(event.pos):
                                remaining_indices = [j for j, t in enumerate(self.balls_available) if j >= self.current_ball_index and t == ball_type]
                                if remaining_indices:
                                    target_index = remaining_indices[0]
                                    if target_index != self.current_ball_index:
                                        self.balls_available[self.current_ball_index], self.balls_available[target_index] = \
                                            self.balls_available[target_index], self.balls_available[self.current_ball_index]
                                        self.balls.pop()
                                        self.spawn_new_ball()
                                ball_selector_clicked = True
                                break
                        
                        if not ball_selector_clicked and not self.current_ball.is_launched:
                            ball_center = (
                                self.current_ball.x + self.current_ball.radius,
                                self.current_ball.y + self.current_ball.radius
                            )
                            
                            dx_to_ball = event.pos[0] - ball_center[0]
                            dy_to_ball = event.pos[1] - ball_center[1]
                            distance_to_ball = math.sqrt(dx_to_ball * dx_to_ball + dy_to_ball * dy_to_ball)
                            
                            dx_to_anchor = event.pos[0] - self.slingshot.anchor_x
                            dy_to_anchor = event.pos[1] - self.slingshot.anchor_y
                            distance_to_anchor = math.sqrt(dx_to_anchor * dx_to_anchor + dy_to_anchor * dy_to_anchor)
                            
                            if distance_to_ball < 100 or distance_to_anchor < SLINGSHOT_MAX_PULL + 120:
                                self.slingshot.is_dragging = True
                                self.slingshot.drag_start = event.pos
                                self.slingshot.set_drag_position(event.pos[0], event.pos[1])
                                
                                ball_pos = self.slingshot.get_ball_position()
                                self.current_ball.x = ball_pos[0] - self.current_ball.radius
                                self.current_ball.y = ball_pos[1] - self.current_ball.radius
                            
                elif event.type == pygame.MOUSEBUTTONUP:
                    if self.slingshot.is_dragging and not self.current_ball.is_launched:
                        pull_distance = self.slingshot.get_pull_distance()
                        
                        if pull_distance > 15:
                            vx, vy = self.slingshot.get_launch_velocity()
                            
                            self.current_ball.vx = vx
                            self.current_ball.vy = vy
                            self.current_ball.is_launched = True
                            self.balls_used += 1
                            
                            ball_pos = self.slingshot.get_ball_position()
                            self.slingshot.release_position = ball_pos
                            
                        self.slingshot.is_dragging = False
                        
                elif event.type == pygame.MOUSEMOTION:
                    if self.slingshot.is_dragging and not self.current_ball.is_launched:
                        self.slingshot.set_drag_position(event.pos[0], event.pos[1])
                        
                        ball_pos = self.slingshot.get_ball_position()
                        self.current_ball.x = ball_pos[0] - self.current_ball.radius
                        self.current_ball.y = ball_pos[1] - self.current_ball.radius
                        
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