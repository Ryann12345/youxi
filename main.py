import pygame
import math
import random
from config import *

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
        
    def draw(self, screen):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))

class Ball(PhysicsObject):
    def __init__(self, x, y, ball_type='normal'):
        ball_config = BALL_TYPES[ball_type]
        self.ball_type = ball_type
        self.radius = ball_config['radius']
        super().__init__(x - self.radius, y - self.radius, self.radius * 2, self.radius * 2, ball_config['mass'], ball_config['color'])
        self.bounce = ball_config['bounce']
        self.is_launched = False
        self.is_active = True
        self.has_split = False
        self.has_exploded = False
        
    def update(self, dt=1):
        if not self.is_launched:
            return
        super().update(dt)
        
    def draw(self, screen):
        center = self.get_center()
        pygame.draw.circle(screen, self.color, (int(center[0]), int(center[1])), self.radius)
        pygame.draw.circle(screen, WHITE, (int(center[0] - self.radius/3), int(center[1] - self.radius/3)), self.radius // 4)
        
        if self.ball_type == 'explosive':
            pygame.draw.circle(screen, YELLOW, (int(center[0]), int(center[1])), self.radius + 3, 2)
        elif self.ball_type == 'split':
            pygame.draw.circle(screen, PINK, (int(center[0]), int(center[1])), self.radius + 3, 2)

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
        self.is_destroyed = False
        self.damage_threshold = 20
        
    def take_damage(self, damage):
        self.health -= damage
        if self.health <= 0:
            self.is_destroyed = True
            return self.points
        return 0
        
    def update(self, dt=1):
        super().update(dt)
        
        if abs(self.vx) < 0.1 and abs(self.vy) < 0.1:
            self.vx = 0
            self.vy = 0
            
    def draw(self, screen):
        if self.is_destroyed:
            return
            
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        
        if self.obstacle_type == 'wood':
            pygame.draw.rect(screen, (101, 67, 33), (self.x, self.y, self.width, self.height), 2)
            for i in range(3):
                pygame.draw.line(screen, (101, 67, 33), 
                               (self.x + 10 + i * 25, self.y + 5), 
                               (self.x + 10 + i * 25, self.y + self.height - 5), 2)
                               
        elif self.obstacle_type == 'stone':
            pygame.draw.rect(screen, DARK_GRAY, (self.x, self.y, self.width, self.height), 2)
            for i in range(2):
                for j in range(2):
                    pygame.draw.circle(screen, DARK_GRAY, 
                                     (int(self.x + 15 + i * 30), int(self.y + 15 + j * 30)), 
                                     3)
                                     
        elif self.obstacle_type == 'monster':
            center_x = self.x + self.width // 2
            center_y = self.y + self.height // 2
            
            pygame.draw.circle(screen, WHITE, (center_x - 10, center_y - 5), 8)
            pygame.draw.circle(screen, WHITE, (center_x + 10, center_y - 5), 8)
            pygame.draw.circle(screen, BLACK, (center_x - 10, center_y - 5), 4)
            pygame.draw.circle(screen, BLACK, (center_x + 10, center_y - 5), 4)
            
            pygame.draw.line(screen, BLACK, (center_x - 15, center_y + 10), (center_x + 15, center_y + 10), 3)

class Slingshot:
    def __init__(self):
        self.x = SLINGSHOT_X
        self.y = SLINGSHOT_Y
        self.is_dragging = False
        self.drag_start = (self.x, self.y)
        self.drag_end = (self.x, self.y)
        
    def draw(self, screen):
        pygame.draw.rect(screen, BROWN, (self.x - 15, self.y - 20, 10, 80), border_radius=5)
        pygame.draw.rect(screen, BROWN, (self.x + 5, self.y - 20, 10, 80), border_radius=5)
        
        pygame.draw.line(screen, BROWN, (self.x - 10, self.y + 60), (self.x + 10, self.y + 60), 15)
        
        if self.is_dragging:
            pygame.draw.line(screen, (210, 180, 140), 
                           (self.x - 10, self.y - 10), 
                           self.drag_end, 8)
            pygame.draw.line(screen, (210, 180, 140), 
                           (self.x + 10, self.y - 10), 
                           self.drag_end, 8)
        else:
            pygame.draw.line(screen, (210, 180, 140), 
                           (self.x - 10, self.y - 10), 
                           (self.x + 10, self.y - 10), 8)

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("魔法弹弓大冒险")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        
        self.state = STATE_MENU
        self.current_level = 0
        self.score = 0
        self.balls_used = 0
        self.balls_available = []
        self.current_ball_index = 0
        
        self.slingshot = Slingshot()
        self.balls = []
        self.obstacles = []
        self.particles = []
        self.explosions = []
        
        self.selected_ball_type = 'normal'
        
        self.levels_unlocked = [1]
        self.level_stars = {}
        
        self.running = True
        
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
        self.current_ball_index = 0
        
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
            self.current_ball = Ball(self.slingshot.x, self.slingshot.y - 20, ball_type)
            self.balls.append(self.current_ball)
            self.selected_ball_type = ball_type
            
    def calculate_trajectory(self, start_x, start_y, vx, vy, steps=50):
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
            
            for obstacle in self.obstacles:
                if obstacle.is_destroyed:
                    continue
                    
                if (ball_center[0] > obstacle.x and 
                    ball_center[0] < obstacle.x + obstacle.width and
                    ball_center[1] > obstacle.y and 
                    ball_center[1] < obstacle.y + obstacle.height):
                    
                    dx = ball_center[0] - (obstacle.x + obstacle.width / 2)
                    dy = ball_center[1] - (obstacle.y + obstacle.height / 2)
                    
                    speed = math.sqrt(ball.vx ** 2 + ball.vy ** 2)
                    damage = int(speed * 10 * ball.mass)
                    
                    if damage > 0:
                        points = obstacle.take_damage(damage)
                        if points > 0:
                            self.score += points
                            self.create_particles(obstacle.get_center()[0], obstacle.get_center()[1], obstacle.color)
                            
                        ball.vx = -ball.vx * ball.bounce
                        ball.vy = -ball.vy * ball.bounce
                        
                        if ball.ball_type == 'explosive' and not ball.has_exploded:
                            self.create_explosion(ball_center[0], ball_center[1])
                            ball.has_exploded = True
                            ball.is_active = False
                            
                        elif ball.ball_type == 'split' and not ball.has_split:
                            self.create_split_balls(ball_center[0], ball_center[1])
                            ball.has_split = True
                            ball.is_active = False
                            
    def create_particles(self, x, y, color):
        for _ in range(15):
            particle = {
                'x': x,
                'y': y,
                'vx': random.uniform(-8, 8),
                'vy': random.uniform(-8, 8),
                'life': 30,
                'color': color,
                'size': random.randint(2, 6)
            }
            self.particles.append(particle)
            
    def create_explosion(self, x, y):
        explosion_config = BALL_TYPES['explosive']
        explosion_radius = explosion_config['explosion_radius']
        explosion_force = explosion_config['explosion_force']
        
        self.explosions.append({
            'x': x,
            'y': y,
            'radius': 5,
            'max_radius': explosion_radius,
            'growing': True
        })
        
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
                    self.create_particles(obs_center[0], obs_center[1], obstacle.color)
                    
        self.create_particles(x, y, ORANGE)
        self.create_particles(x, y, YELLOW)
        
    def create_split_balls(self, x, y):
        split_config = BALL_TYPES['split']
        split_count = split_config['split_count']
        split_radius = split_config['split_radius']
        
        for i in range(split_count):
            angle = (2 * math.pi * i) / split_count
            speed = random.uniform(5, 10)
            
            split_ball = Ball(x, y, 'normal')
            split_ball.radius = split_radius
            split_ball.width = split_radius * 2
            split_ball.height = split_radius * 2
            split_ball.is_launched = True
            split_ball.vx = math.cos(angle) * speed
            split_ball.vy = math.sin(angle) * speed - 5
            split_ball.color = PURPLE
            split_ball.ball_type = 'normal'
            
            self.balls.append(split_ball)
            
    def update_particles(self):
        for particle in self.particles[:]:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['vy'] += 0.3
            particle['life'] -= 1
            
            if particle['life'] <= 0:
                self.particles.remove(particle)
                
    def update_explosions(self):
        for explosion in self.explosions[:]:
            if explosion['growing']:
                explosion['radius'] += 15
                if explosion['radius'] >= explosion['max_radius']:
                    explosion['growing'] = False
            else:
                self.explosions.remove(explosion)
                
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
                pass
                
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
        self.screen.fill(SKY_BLUE)
        
        pygame.draw.rect(self.screen, GRASS_GREEN, (0, SCREEN_HEIGHT - 50, SCREEN_WIDTH, 50))
        
        pygame.draw.circle(self.screen, YELLOW, (850, 80), 40)
        for i in range(8):
            angle = (2 * math.pi * i) / 8
            start_x = 850 + math.cos(angle) * 45
            start_y = 80 + math.sin(angle) * 45
            end_x = 850 + math.cos(angle) * 60
            end_y = 80 + math.sin(angle) * 60
            pygame.draw.line(self.screen, YELLOW, (int(start_x), int(start_y)), (int(end_x), int(end_y)), 4)
            
        for i in range(3):
            cloud_x = 150 + i * 300
            cloud_y = 60 + i * 20
            pygame.draw.circle(self.screen, WHITE, (cloud_x, cloud_y), 30)
            pygame.draw.circle(self.screen, WHITE, (cloud_x + 30, cloud_y + 10), 25)
            pygame.draw.circle(self.screen, WHITE, (cloud_x - 30, cloud_y + 10), 25)
            
    def draw_menu(self):
        self.draw_background()
        
        title_surface = self.font.render("魔法弹弓大冒险", True, PURPLE)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title_surface, title_rect)
        
        subtitle_surface = pygame.font.Font(None, 48).render("Magic Slingshot Adventure", True, BLUE)
        subtitle_rect = subtitle_surface.get_rect(center=(SCREEN_WIDTH // 2, 200))
        self.screen.blit(subtitle_surface, subtitle_rect)
        
        start_button = pygame.Rect(SCREEN_WIDTH // 2 - 100, 300, 200, 60)
        pygame.draw.rect(self.screen, GREEN, start_button, border_radius=15)
        pygame.draw.rect(self.screen, WHITE, start_button, 3, border_radius=15)
        start_text = self.font.render("开始游戏", True, WHITE)
        start_rect = start_text.get_rect(center=start_button.center)
        self.screen.blit(start_text, start_rect)
        
        level_button = pygame.Rect(SCREEN_WIDTH // 2 - 100, 400, 200, 60)
        pygame.draw.rect(self.screen, BLUE, level_button, border_radius=15)
        pygame.draw.rect(self.screen, WHITE, level_button, 3, border_radius=15)
        level_text = self.font.render("关卡选择", True, WHITE)
        level_rect = level_text.get_rect(center=level_button.center)
        self.screen.blit(level_text, level_rect)
        
        return start_button, level_button
        
    def draw_level_select(self):
        self.draw_background()
        
        title_surface = self.font.render("选择关卡", True, PURPLE)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 80))
        self.screen.blit(title_surface, title_rect)
        
        back_button = pygame.Rect(50, 50, 100, 40)
        pygame.draw.rect(self.screen, RED, back_button, border_radius=10)
        pygame.draw.rect(self.screen, WHITE, back_button, 2, border_radius=10)
        back_text = pygame.font.Font(None, 28).render("返回", True, WHITE)
        back_rect = back_text.get_rect(center=back_button.center)
        self.screen.blit(back_text, back_rect)
        
        level_buttons = []
        for i, level in enumerate(LEVELS):
            col = i % 4
            row = i // 4
            x = 150 + col * 200
            y = 180 + row * 180
            
            is_unlocked = (i + 1) in self.levels_unlocked
            button_color = GREEN if is_unlocked else GRAY
            
            button = pygame.Rect(x, y, 150, 150)
            pygame.draw.rect(self.screen, button_color, button, border_radius=20)
            pygame.draw.rect(self.screen, WHITE, button, 3, border_radius=20)
            
            level_text = pygame.font.Font(None, 48).render(f"{i + 1}", True, WHITE)
            level_rect = level_text.get_rect(center=(button.centerx, button.centery - 30))
            self.screen.blit(level_text, level_rect)
            
            name_text = pygame.font.Font(None, 24).render(level['name'], True, WHITE)
            name_rect = name_text.get_rect(center=(button.centerx, button.centery + 10))
            self.screen.blit(name_text, name_rect)
            
            if i in self.level_stars:
                stars = self.level_stars[i]
                star_text = pygame.font.Font(None, 36).render("★" * stars, True, YELLOW)
                star_rect = star_text.get_rect(center=(button.centerx, button.centery + 45))
                self.screen.blit(star_text, star_rect)
                
            level_buttons.append((button, is_unlocked, i))
            
        return back_button, level_buttons
        
    def draw_game(self):
        self.draw_background()
        
        for obstacle in self.obstacles:
            if not obstacle.is_destroyed:
                obstacle.draw(self.screen)
                
        for explosion in self.explosions:
            alpha = int(255 * (1 - explosion['radius'] / explosion['max_radius']))
            surface = pygame.Surface((explosion['radius'] * 2, explosion['radius'] * 2), pygame.SRCALPHA)
            pygame.draw.circle(surface, (*ORANGE, alpha), (explosion['radius'], explosion['radius']), explosion['radius'])
            self.screen.blit(surface, (explosion['x'] - explosion['radius'], explosion['y'] - explosion['radius']))
            
        for particle in self.particles:
            pygame.draw.circle(self.screen, particle['color'], (int(particle['x']), int(particle['y'])), particle['size'])
            
        if self.slingshot.is_dragging and not self.current_ball.is_launched:
            dx = self.slingshot.x - self.slingshot.drag_end[0]
            dy = self.slingshot.y - 20 - self.slingshot.drag_end[1]
            vx = dx * SLINGSHOT_POWER
            vy = dy * SLINGSHOT_POWER
            
            trajectory = self.calculate_trajectory(
                self.slingshot.drag_end[0], 
                self.slingshot.drag_end[1], 
                vx, vy
            )
            
            for i, point in enumerate(trajectory):
                size = max(2, 8 - i // 5)
                alpha = max(50, 255 - i * 5)
                color = (*YELLOW, alpha)
                temp_surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                pygame.draw.circle(temp_surface, color, (size, size), size)
                self.screen.blit(temp_surface, (point[0] - size, point[1] - size))
                
        self.slingshot.draw(self.screen)
        
        for ball in self.balls:
            if ball.is_active:
                ball.draw(self.screen)
                
        if not self.current_ball.is_launched and not self.slingshot.is_dragging:
            self.current_ball.draw(self.screen)
            
        score_text = self.font.render(f"分数: {self.score}", True, BLACK)
        self.screen.blit(score_text, (20, 20))
        
        ball_info = f"球: {self.current_ball_index + 1}/{len(self.balls_available)}"
        ball_text = self.font.render(ball_info, True, BLACK)
        self.screen.blit(ball_text, (20, 60))
        
        type_text = self.font.render(f"当前: {BALL_TYPES[self.selected_ball_type]['name']}", True, BLACK)
        self.screen.blit(type_text, (20, 100))
        
        level_text = self.font.render(f"关卡 {self.current_level + 1}: {LEVELS[self.current_level]['name']}", True, BLACK)
        self.screen.blit(level_text, (SCREEN_WIDTH - 300, 20))
        
        pause_button = pygame.Rect(SCREEN_WIDTH - 120, 50, 100, 40)
        pygame.draw.rect(self.screen, ORANGE, pause_button, border_radius=10)
        pygame.draw.rect(self.screen, WHITE, pause_button, 2, border_radius=10)
        pause_text = pygame.font.Font(None, 28).render("暂停", True, WHITE)
        pause_rect = pause_text.get_rect(center=pause_button.center)
        self.screen.blit(pause_text, pause_rect)
        
        restart_button = pygame.Rect(SCREEN_WIDTH - 120, 100, 100, 40)
        pygame.draw.rect(self.screen, RED, restart_button, border_radius=10)
        pygame.draw.rect(self.screen, WHITE, restart_button, 2, border_radius=10)
        restart_text = pygame.font.Font(None, 28).render("重开", True, WHITE)
        restart_rect = restart_text.get_rect(center=restart_button.center)
        self.screen.blit(restart_text, restart_rect)
        
        return pause_button, restart_button
        
    def draw_level_complete(self):
        self.draw_background()
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 128), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        self.screen.blit(overlay, (0, 0))
        
        title_surface = pygame.font.Font(None, 64).render("关卡完成!", True, YELLOW)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title_surface, title_rect)
        
        stars = self.level_stars.get(self.current_level, 0)
        star_text = pygame.font.Font(None, 72).render("★" * stars, True, YELLOW)
        empty_star_text = pygame.font.Font(None, 72).render("☆" * (3 - stars), True, GRAY)
        full_star_text = star_text.copy()
        full_star_text.blit(empty_star_text, (star_text.get_width(), 0))
        star_rect = full_star_text.get_rect(center=(SCREEN_WIDTH // 2, 230))
        self.screen.blit(full_star_text, star_rect)
        
        score_surface = self.font.render(f"最终得分: {self.score}", True, WHITE)
        score_rect = score_surface.get_rect(center=(SCREEN_WIDTH // 2, 300))
        self.screen.blit(score_surface, score_rect)
        
        threshold_text = f"一星: {LEVELS[self.current_level]['star_thresholds'][0]} | 二星: {LEVELS[self.current_level]['star_thresholds'][1]} | 三星: {LEVELS[self.current_level]['star_thresholds'][2]}"
        threshold_surface = pygame.font.Font(None, 28).render(threshold_text, True, LIGHT_GRAY)
        threshold_rect = threshold_surface.get_rect(center=(SCREEN_WIDTH // 2, 340))
        self.screen.blit(threshold_surface, threshold_rect)
        
        restart_button = pygame.Rect(SCREEN_WIDTH // 2 - 220, 400, 180, 60)
        pygame.draw.rect(self.screen, ORANGE, restart_button, border_radius=15)
        pygame.draw.rect(self.screen, WHITE, restart_button, 3, border_radius=15)
        restart_text = self.font.render("重玩本关", True, WHITE)
        restart_rect = restart_text.get_rect(center=restart_button.center)
        self.screen.blit(restart_text, restart_rect)
        
        level_select_button = pygame.Rect(SCREEN_WIDTH // 2 - 90, 400, 180, 60)
        pygame.draw.rect(self.screen, BLUE, level_select_button, border_radius=15)
        pygame.draw.rect(self.screen, WHITE, level_select_button, 3, border_radius=15)
        level_select_text = self.font.render("关卡选择", True, WHITE)
        level_select_rect = level_select_text.get_rect(center=level_select_button.center)
        self.screen.blit(level_select_text, level_select_rect)
        
        next_button = None
        if self.current_level + 1 < len(LEVELS):
            next_button = pygame.Rect(SCREEN_WIDTH // 2 + 40, 400, 180, 60)
            pygame.draw.rect(self.screen, GREEN, next_button, border_radius=15)
            pygame.draw.rect(self.screen, WHITE, next_button, 3, border_radius=15)
            next_text = self.font.render("下一关", True, WHITE)
            next_rect = next_text.get_rect(center=next_button.center)
            self.screen.blit(next_text, next_rect)
            
        return restart_button, level_select_button, next_button
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            elif self.state == STATE_MENU:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    start_button, level_button = self.draw_menu()
                    
                    if start_button.collidepoint(mouse_pos):
                        self.load_level(0)
                    elif level_button.collidepoint(mouse_pos):
                        self.state = STATE_LEVEL_SELECT
                        
            elif self.state == STATE_LEVEL_SELECT:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    back_button, level_buttons = self.draw_level_select()
                    
                    if back_button.collidepoint(mouse_pos):
                        self.state = STATE_MENU
                    else:
                        for button, is_unlocked, level_index in level_buttons:
                            if button.collidepoint(mouse_pos) and is_unlocked:
                                self.load_level(level_index)
                                break
                                
            elif self.state == STATE_PLAYING:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    pause_button, restart_button = self.draw_game()
                    
                    if pause_button.collidepoint(mouse_pos):
                        self.state = STATE_PAUSED
                    elif restart_button.collidepoint(mouse_pos):
                        self.load_level(self.current_level)
                    else:
                        dx = mouse_pos[0] - self.slingshot.x
                        dy = mouse_pos[1] - self.slingshot.y
                        distance = math.sqrt(dx * dx + dy * dy)
                        
                        if distance < SLINGSHOT_MAX_PULL + 50 and not self.current_ball.is_launched:
                            self.slingshot.is_dragging = True
                            self.slingshot.drag_start = mouse_pos
                            self.slingshot.drag_end = mouse_pos
                            
                elif event.type == pygame.MOUSEBUTTONUP:
                    if self.slingshot.is_dragging and not self.current_ball.is_launched:
                        dx = self.slingshot.x - self.slingshot.drag_end[0]
                        dy = self.slingshot.y - 20 - self.slingshot.drag_end[1]
                        
                        self.current_ball.vx = dx * SLINGSHOT_POWER
                        self.current_ball.vy = dy * SLINGSHOT_POWER
                        self.current_ball.is_launched = True
                        
                        self.balls_used += 1
                        self.slingshot.is_dragging = False
                        
                elif event.type == pygame.MOUSEMOTION:
                    if self.slingshot.is_dragging:
                        mouse_pos = pygame.mouse.get_pos()
                        dx = mouse_pos[0] - self.slingshot.x
                        dy = mouse_pos[1] - self.slingshot.y
                        distance = math.sqrt(dx * dx + dy * dy)
                        
                        if distance > SLINGSHOT_MAX_PULL:
                            angle = math.atan2(dy, dx)
                            self.slingshot.drag_end = (
                                self.slingshot.x + math.cos(angle) * SLINGSHOT_MAX_PULL,
                                self.slingshot.y + math.sin(angle) * SLINGSHOT_MAX_PULL
                            )
                        else:
                            self.slingshot.drag_end = mouse_pos
                            
                        self.current_ball.x = self.slingshot.drag_end[0] - self.current_ball.radius
                        self.current_ball.y = self.slingshot.drag_end[1] - self.current_ball.radius
                        
            elif self.state == STATE_PAUSED:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    resume_button = pygame.Rect(SCREEN_WIDTH // 2 - 100, 250, 200, 60)
                    restart_button = pygame.Rect(SCREEN_WIDTH // 2 - 100, 330, 200, 60)
                    menu_button = pygame.Rect(SCREEN_WIDTH // 2 - 100, 410, 200, 60)
                    
                    if resume_button.collidepoint(mouse_pos):
                        self.state = STATE_PLAYING
                    elif restart_button.collidepoint(mouse_pos):
                        self.load_level(self.current_level)
                    elif menu_button.collidepoint(mouse_pos):
                        self.state = STATE_MENU
                        
            elif self.state == STATE_LEVEL_COMPLETE:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = pygame.mouse.get_pos()
                    restart_button, level_select_button, next_button = self.draw_level_complete()
                    
                    if restart_button.collidepoint(mouse_pos):
                        self.load_level(self.current_level)
                    elif level_select_button.collidepoint(mouse_pos):
                        self.state = STATE_LEVEL_SELECT
                    elif next_button and next_button.collidepoint(mouse_pos):
                        self.load_level(self.current_level + 1)
                        
    def update(self):
        if self.state == STATE_PLAYING:
            for ball in self.balls:
                ball.update()
                
            for obstacle in self.obstacles:
                obstacle.update()
                
            self.check_collisions()
            self.update_particles()
            self.update_explosions()
            
            if self.current_ball.is_launched:
                if abs(self.current_ball.vx) < 0.5 and abs(self.current_ball.vy) < 0.5:
                    if self.current_ball_index < len(self.balls_available) - 1:
                        self.current_ball_index += 1
                        self.spawn_new_ball()
                        
            self.check_win_condition()
            
    def draw_paused(self):
        self.draw_background()
        
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 128), (0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))
        self.screen.blit(overlay, (0, 0))
        
        title_surface = pygame.font.Font(None, 64).render("游戏暂停", True, WHITE)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title_surface, title_rect)
        
        resume_button = pygame.Rect(SCREEN_WIDTH // 2 - 100, 250, 200, 60)
        pygame.draw.rect(self.screen, GREEN, resume_button, border_radius=15)
        pygame.draw.rect(self.screen, WHITE, resume_button, 3, border_radius=15)
        resume_text = self.font.render("继续游戏", True, WHITE)
        resume_rect = resume_text.get_rect(center=resume_button.center)
        self.screen.blit(resume_text, resume_rect)
        
        restart_button = pygame.Rect(SCREEN_WIDTH // 2 - 100, 330, 200, 60)
        pygame.draw.rect(self.screen, ORANGE, restart_button, border_radius=15)
        pygame.draw.rect(self.screen, WHITE, restart_button, 3, border_radius=15)
        restart_text = self.font.render("重玩本关", True, WHITE)
        restart_rect = restart_text.get_rect(center=restart_button.center)
        self.screen.blit(restart_text, restart_rect)
        
        menu_button = pygame.Rect(SCREEN_WIDTH // 2 - 100, 410, 200, 60)
        pygame.draw.rect(self.screen, BLUE, menu_button, border_radius=15)
        pygame.draw.rect(self.screen, WHITE, menu_button, 3, border_radius=15)
        menu_text = self.font.render("返回主菜单", True, WHITE)
        menu_rect = menu_text.get_rect(center=menu_button.center)
        self.screen.blit(menu_text, menu_rect)
        
    def draw(self):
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
