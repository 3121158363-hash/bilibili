import pygame
import random
import sys
import math

# 初始化Pygame
pygame.init()

# 游戏窗口设置
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
SKY_BLUE = (135, 206, 235)

# 创建游戏窗口
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("飞机大战")
clock = pygame.time.Clock()

# 字体设置
pygame.font.init()
font_small = pygame.font.SysFont("SimHei", 24)
font_medium = pygame.font.SysFont("SimHei", 36)
font_large = pygame.font.SysFont("SimHei", 48)

# 游戏状态
game_state = "menu"  # menu, playing, pause, game_over, instructions
score = 0
lives = 5

# 加载游戏资源
def load_image(filename, size=None):
    try:
        image = pygame.image.load(filename).convert_alpha()
        if size:
            image = pygame.transform.scale(image, size)
        return image
    except pygame.error as e:
        print(f"无法加载图片: {filename}", e)
        # 创建替代的彩色矩形
        surf = pygame.Surface(size if size else (50, 50), pygame.SRCALPHA)
        surf.fill(random.choice([RED, GREEN, BLUE, YELLOW]))
        return surf

# 定义按钮类
class Button:
    def __init__(self, x, y, width, height, text, color, hover_color, text_color):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.is_hovered = False

    def draw(self, surface):
        current_color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(surface, current_color, self.rect)
        pygame.draw.rect(surface, WHITE, self.rect, 2)  # 边框

        text_surf = font_medium.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos)

    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

# 定义玩家飞机类
class Player:
    def __init__(self):
        self.width = 60
        self.height = 70
        self.x = SCREEN_WIDTH // 2 - self.width // 2
        self.y = SCREEN_HEIGHT - self.height - 20
        self.speed = 6
        self.health = 5
        self.invincible = False
        self.invincible_timer = 0
        self.invincible_duration = 1500  # 1.5秒
        self.shoot_delay = 250  # 射击延迟(毫秒)
        self.last_shot = pygame.time.get_ticks()
        self.bullet_type = "single"  # 初始子弹类型
        self.bullet_level = 0  # 0: 初级, 1: 中级, 2: 高级
        self.frame = 0
        self.frame_count = 0
        self.load_player_images()

    def load_player_images(self):
        # 加载玩家飞机图片
        self.images = {
            "normal": [
                load_image("me1.png", (self.width, self.height)),
                load_image("me2.png", (self.width, self.height))
            ],
            "destroy": [
                load_image("me_destroy_1.png", (self.width, self.height)),
                load_image("me_destroy_2.png", (self.width, self.height)),
                load_image("me_destroy_3.png", (self.width, self.height)),
                load_image("me_destroy_4.png", (self.width, self.height))
            ]
        }

    def update(self):
        # 处理无敌状态
        if self.invincible:
            current_time = pygame.time.get_ticks()
            if current_time - self.invincible_timer > self.invincible_duration:
                self.invincible = False

        # 键盘控制
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < SCREEN_WIDTH - self.width:
            self.x += self.speed
        if keys[pygame.K_UP] and self.y > 0:
            self.y -= self.speed
        if keys[pygame.K_DOWN] and self.y < SCREEN_HEIGHT - self.height:
            self.y += self.speed

        # 更新动画帧
        self.frame_count += 1
        if self.frame_count % 10 == 0:
            self.frame = (self.frame + 1) % 2

    # 在Player类的shoot方法中
    def shoot(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_shot > self.shoot_delay:
            self.last_shot = current_time
            new_bullets = []

            # 确保子弹初始位置更明显，不会被飞机遮挡
            bullet_x = self.x + self.width // 2 - 5  # 居中发射
            bullet_y = self.y - 30  # 从飞机前端上方发射，更远一点

            # 确保创建了子弹对象
            try:
                new_bullet = Bullet(bullet_x, bullet_y, "bullet1.png")
                new_bullets.append(new_bullet)
                print(f"成功发射子弹！初始位置: ({bullet_x}, {bullet_y}), 子弹速度: {new_bullet.speed}")
            except Exception as e:
                print(f"创建子弹失败: {str(e)}")

            return new_bullets
        else:
            # 添加射击冷却调试信息
            # print(f"射击冷却中: {current_time - self.last_shot}ms / {self.shoot_delay}ms")
            return []

    def draw(self, surface):
        # 如果无敌，闪烁显示
        if self.invincible:
            current_time = pygame.time.get_ticks()
            if int(current_time / 100) % 2 == 0:
                return

        # 绘制飞机
        current_image = self.images["normal"][self.frame]
        surface.blit(current_image, (self.x, self.y))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def take_damage(self):
        if not self.invincible:
            self.health -= 1
            self.invincible = True
            self.invincible_timer = pygame.time.get_ticks()
            return True
        return False

    def upgrade_weapon(self, level):
        self.bullet_level = level
        if level == 0:
            self.bullet_type = "single"
            self.shoot_delay = 250
        elif level == 1:
            self.bullet_type = "double"
            self.shoot_delay = 300
        elif level == 2:
            self.bullet_type = "triple"
            self.shoot_delay = 350

# 定义敌人类
# 修复Enemy类的shoot方法
class Enemy:
    def __init__(self):
        # 使用中型敌机作为默认类型
        self.type = "medium"
        self.width = 60
        self.height = 50
        self.speed = random.randint(2, 4)
        self.health = 2
        self.x = random.randint(0, SCREEN_WIDTH - self.width)
        self.y = -self.height
        self.shoot_delay = random.randint(1000, 3000)  # 敌机射击延迟
        self.last_shot = pygame.time.get_ticks()
        self.frame = 0
        self.frame_count = 0
        self.load_enemy_images()

    def load_enemy_images(self):
        # 加载敌机图片
        self.images = {
            "normal": load_image("enemy2.png", (self.width, self.height)),
            "hit": load_image("enemy2_hit.png", (self.width, self.height)),
            "destroy": [
                load_image("enemy2_down1.png", (self.width, self.height)),
                load_image("enemy2_down2.png", (self.width, self.height)),
                load_image("enemy2_down3.png", (self.width, self.height)),
                load_image("enemy2_down4.png", (self.width, self.height))
            ]
}
        self.current_image = self.images["normal"]

    def update(self):
        self.y += self.speed
        # 更新动画帧
        self.frame_count += 1
        if self.frame_count % 15 == 0:
            self.frame = (self.frame + 1) % 1  # 简单的帧动画

    def shoot(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_shot > self.shoot_delay:
            self.last_shot = current_time
            # 创建敌机子弹并设置向下的速度
            enemy_bullet = Bullet(self.x + self.width // 2 - 2, self.y + self.height, "bullet2.png")
            enemy_bullet.speed = 5  # 确保敌机子弹向下移动，与玩家子弹方向相反
            return enemy_bullet
        return None

    def draw(self, surface):
        surface.blit(self.current_image, (self.x, self.y))

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def take_damage(self):
        # 显示被击中的效果
        self.current_image = self.images["hit"]
        pygame.time.set_timer(pygame.USEREVENT + 1, 100)  # 100毫秒后恢复正常状态

        self.health -= 1
        return self.health <= 0

# 定义子弹类
# 修改Bullet类，增强子弹可见性和调试功能
class Bullet:
    def __init__(self, x, y, image_name=None):
        self.x = x
        self.y = y
        self.speed = -15  # 增加子弹速度使其更明显
        self.angle = 0
        self.vx = 0  # 简化为纯垂直移动

        # 改进的图像加载逻辑
        try:
            self.image = load_image(image_name) if image_name else None
        except Exception as e:
            self.image = None
            print(f"警告: 无法加载子弹图片 '{image_name}'，错误: {str(e)}")

        # 如果图片加载失败，创建一个更明显的红色矩形作为备选
        if self.image is None:
            self.image = pygame.Surface((10, 20))  # 更大的子弹尺寸
            self.image.fill((255, 0, 0))  # 亮红色

        # 获取图像尺寸
        self.width = self.image.get_width()
        self.height = self.image.get_height()
        # 确保调试边框始终存在
        self.debug_rect = pygame.Rect(0, 0, self.width + 4, self.height + 4)
        self.debug_rect.center = (self.width // 2, self.height // 2)

    def draw(self, surface):
        # 绘制子弹
        surface.blit(self.image, (self.x, self.y))
        # 绘制非常明显的黄色边框（调试用）
        pygame.draw.rect(surface, (255, 255, 0), (self.x - 2, self.y - 2, self.width + 4, self.height + 4), 2)
        # 添加额外的调试点
        pygame.draw.circle(surface, (0, 255, 0), (int(self.x + self.width // 2), int(self.y + self.height // 2)), 3)

    def update(self):
        self.y += self.speed
        self.x += self.vx
        # 添加调试信息
        # print(f"子弹更新: 位置({self.x}, {self.y}), 速度{self.speed}")

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

    def is_off_screen(self):
        return self.y < -self.height * 2 or self.y > SCREEN_HEIGHT + self.height * 2

# 定义背景类 - 实现流动效果
class SkyBackground:
    def __init__(self):
        self.speed = 2
        # 加载背景图片
        self.background_image = load_image("background.png")
        # 缩放背景图片以适应屏幕
        self.background_image = pygame.transform.scale(self.background_image, (SCREEN_WIDTH, SCREEN_HEIGHT))

        # 设置两个背景图像的位置，实现滚动效果
        self.y1 = 0
        self.y2 = -SCREEN_HEIGHT

    def update(self):
        # 背景滚动
        self.y1 += self.speed
        self.y2 += self.speed

        # 当背景图像完全移出屏幕时，重置其位置
        if self.y1 >= SCREEN_HEIGHT:
            self.y1 = -SCREEN_HEIGHT
        if self.y2 >= SCREEN_HEIGHT:
            self.y2 = -SCREEN_HEIGHT

    def draw(self, surface):
        # 绘制两个背景图像以实现滚动效果
        surface.blit(self.background_image, (0, self.y1))
        surface.blit(self.background_image, (0, self.y2))

# 定义键盘测试函数
def test_keyboard():
    print("键盘测试: 按空格键测试射击功能，按ESC退出测试")
    test_running = True
    while test_running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                test_running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    test_running = False
                elif event.key == pygame.K_SPACE:
                    print("空格键被正确触发！")
    print("键盘测试结束")

# 仅在需要测试时取消下面这行的注释
# test_keyboard()  # 取消注释以测试键盘功能

# 创建游戏对象
player = Player()
enemies = []
bullets = []
enemy_bullets = []
explosions = []
background = SkyBackground()


# 定义爆炸效果类
class Explosion:
    def __init__(self, x, y, size=30, is_player=False):
        self.x = x - size // 2
        self.y = y - size // 2
        self.size = size
        self.frame = 0
        self.max_frames = 4
        self.speed = 1
        self.is_player = is_player
        self.load_explosion_images()

    def load_explosion_images(self):
        # 加载爆炸效果图片
        if self.is_player:
            self.images = [
                load_image("me_destroy_1.png", (self.size, self.size)),
                load_image("me_destroy_2.png", (self.size, self.size)),
                load_image("me_destroy_3.png", (self.size, self.size)),
                load_image("me_destroy_4.png", (self.size, self.size))
            ]
        else:
            self.images = [
                load_image("enemy2_down1.png", (self.size, self.size)),
                load_image("enemy2_down2.png", (self.size, self.size)),
                load_image("enemy2_down3.png", (self.size, self.size)),
                load_image("enemy2_down4.png", (self.size, self.size))
            ]

    def update(self):
        self.frame += self.speed
        return self.frame >= self.max_frames

    def draw(self, surface):
        if self.frame < self.max_frames:
            surface.blit(self.images[int(self.frame)], (self.x, self.y))

# 创建游戏对象
player = Player()
enemies = []
bullets = []
enemy_bullets = []
explosions = []
background = SkyBackground()

# 创建按钮
start_button = Button(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 - 50, 200, 50, "开始游戏", BLUE, SKY_BLUE, WHITE)
quit_button = Button(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 50, 200, 50, "退出游戏", RED, (200, 0, 0), WHITE)
instructions_button_playing = Button(SCREEN_WIDTH - 150, 20, 130, 40, "操作说明", GREEN, (0, 200, 0), WHITE)
instructions_button_pause = Button(SCREEN_WIDTH // 2 - 100, 320, 200, 50, "操作说明", GREEN, (0, 200, 0), WHITE)
instructions_button_game_over = Button(SCREEN_WIDTH // 2 - 100, 360, 200, 50, "操作说明", GREEN, (0, 200, 0), WHITE)
back_button = Button(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 100, 200, 50, "返回游戏", BLUE, SKY_BLUE, WHITE)

# 定义创建敌机的函数
def create_enemies(difficulty_level):
    # 根据难度确定生成的敌机数量范围
    min_enemies = 1
    max_enemies = 3 + difficulty_level  # 难度越高，敌机数量范围越大

    # 随机生成敌机数量
    enemy_count = random.randint(min_enemies, max_enemies)

    # 检查当前敌机数量，避免过多
    current_enemies = len(enemies)
    if current_enemies < 10:  # 限制最大敌机数量
        for _ in range(enemy_count):
            # 随机决定是否生成敌机（控制生成频率）
            spawn_chance = 0.1 + (difficulty_level * 0.05)        # 难度越高，生成概率越大
            if random.random() < spawn_chance:
                enemies.append(Enemy())

# 定义检查碰撞的函数
def check_collisions():
    global score, lives
    # 玩家子弹与敌机的碰撞
    for bullet in bullets[:]:
        for enemy in enemies[:]:
            if bullet.get_rect().colliderect(enemy.get_rect()):
                bullets.remove(bullet)
                if enemy.take_damage():
                    score += 5  # 击落敌机得5分
                    explosions.append(Explosion(enemy.x + enemy.width // 2,
                                                enemy.y + enemy.height // 2,
                                                enemy.width))
                    enemies.remove(enemy)
                break

    # 敌机与玩家的碰撞
    for enemy in enemies[:]:
        if player.get_rect().colliderect(enemy.get_rect()):
            if player.take_damage():
                lives -= 1
                explosions.append(Explosion(player.x + player.width // 2,
                                            player.y + player.height // 2,
                                            player.width, True))
                enemies.remove(enemy)
                if lives <= 0:
                    return "game_over"

    # 敌子弹与玩家的碰撞
    for bullet in enemy_bullets[:]:
        if player.get_rect().colliderect(bullet.get_rect()):
            enemy_bullets.remove(bullet)
            if player.take_damage():
                lives -= 1
                explosions.append(Explosion(player.x + player.width // 2,
                                            player.y + player.height // 2,
                                            player.width, True))
                if lives <= 0:
                    return "game_over"
    return None

# 测试键盘功能的函数应该放在这里
# test_keyboard()  # 取消注释以测试键盘功能

# 定义检查武器升级的函数
def check_weapon_upgrades():
    # 根据分数检查是否需要升级武器
    if score >= 600 and player.bullet_level < 2:
        player.upgrade_weapon(2)  # 高级武器
        return "获得高级炮台！"
    elif score >= 300 and player.bullet_level < 1:
        player.upgrade_weapon(1)  # 中级武器
        return "获得中级炮台！"
    elif score >= 100 and player.bullet_level < 0:
        player.upgrade_weapon(0)  # 初级武器（默认）
    return None

# 渲染游戏界面
def render_game():
    global game_state, instructions_button  # 添加instructions_button到全局变量声明

    # 绘制背景
    background.draw(screen)

    if game_state == "menu":
        # 绘制菜单界面
        title_text = font_large.render("飞机大战", True, WHITE)
        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 100))

        # 绘制按钮
        start_button.draw(screen)
        quit_button.draw(screen)

        # 显示操作提示
        instruction_hint = font_medium.render("点击操作说明查看游戏指南", True, YELLOW)
        screen.blit(instruction_hint, (SCREEN_WIDTH // 2 - instruction_hint.get_width() // 2, SCREEN_HEIGHT - 100))

    elif game_state == "playing":
        # 绘制游戏元素
        player.draw(screen)

        for enemy in enemies:
            enemy.draw(screen)

        for bullet in bullets:
            bullet.draw(screen)

        for bullet in enemy_bullets:
            bullet.draw(screen)

        for explosion in explosions:
            explosion.draw(screen)

        # 绘制分数和生命值
        score_text = font_small.render(f"分数: {score}", True, WHITE)
        screen.blit(score_text, (10, 10))

        lives_text = font_small.render(f"生命: {lives}", True, WHITE)
        screen.blit(lives_text, (10, 40))

        # 绘制武器等级
        weapon_levels = ["初级", "中级", "高级"]
        weapon_text = font_small.render(f"武器: {weapon_levels[player.bullet_level]}", True, WHITE)
        screen.blit(weapon_text, (10, 70))

        # 绘制操作说明按钮
        instructions_button_playing.draw(screen)

        # 显示简单操作提示
        simple_hint = font_small.render("方向键移动 空格键射击 ESC键暂停", True, YELLOW)
        screen.blit(simple_hint, (SCREEN_WIDTH - simple_hint.get_width() - 10, SCREEN_HEIGHT - 30))

    elif game_state == "pause":
        # 绘制暂停界面
        pause_text = font_large.render("游戏暂停", True, WHITE)
        screen.blit(pause_text, (SCREEN_WIDTH // 2 - pause_text.get_width() // 2, 150))

        continue_text = font_medium.render("按空格键继续", True, WHITE)
        screen.blit(continue_text, (SCREEN_WIDTH // 2 - continue_text.get_width() // 2, 250))

        # 显示操作说明按钮
        instructions_button_pause.draw(screen)

    elif game_state == "game_over":
        # 绘制游戏结束界面
        game_over_text = font_large.render("游戏结束", True, RED)
        screen.blit(game_over_text, (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2, 150))

        final_score_text = font_medium.render(f"最终分数: {score}", True, WHITE)
        screen.blit(final_score_text, (SCREEN_WIDTH // 2 - final_score_text.get_width() // 2, 220))

        restart_text = font_medium.render("按R键重新开始", True, WHITE)
        screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, 290))

        # 显示操作说明按钮
        instructions_button_game_over.draw(screen)

    elif game_state == "instructions":
        # 绘制操作说明界面 - 明显显示
        # 创建半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 220))
        screen.blit(overlay, (0, 0))

        title_text = font_large.render("操作说明", True, YELLOW)
        screen.blit(title_text, (SCREEN_WIDTH // 2 - title_text.get_width() // 2, 50))

        # 操作说明文本 - 更明确的格式
        instructions = [
            "● 方向键: 控制飞机上下左右移动",
            "● 空格键: 发射子弹攻击敌机",
            "● ESC键: 暂停游戏/返回游戏",
            "● R键: 游戏结束后重新开始",
            "",
            "★ 游戏目标:",
            "- 击落敌机获得分数",
            "- 躲避敌机和子弹的攻击",
            "- 获得高分以解锁更强的武器",
            "",
            "♦ 武器升级:",
            "- 100分: 初级武器(单发)",
            "- 300分: 中级武器(双发)",
            "- 600分: 高级武器(散射)"
        ]
        # 绘制操作说明，使用更醒目的颜色和布局
        for i, line in enumerate(instructions):
            if "★" in line or "♦" in line:
                text = font_medium.render(line, True, YELLOW)
            elif "●" in line:
                text = font_medium.render(line, True, GREEN)
            else:
                text = font_medium.render(line, True, WHITE)
            screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 120 + i * 40))

        # 绘制返回按钮
        back_button.draw(screen)
# 重置游戏
def reset_game():
    global player, enemies, bullets, enemy_bullets, explosions, score, lives
    player = Player()
enemies = []
bullets = []
enemy_bullets = []
explosions = []
score = 0
lives = 5

# 游戏主循环
running = True
enemy_spawn_timer = pygame.time.get_ticks()
enemy_spawn_interval = 2000  # 初始敌机生成间隔
message_timer = 0
message = ""

while running:
    current_time = pygame.time.get_ticks()
    mouse_pos = pygame.mouse.get_pos()  # 修复缩进，放入while循环内

    # 处理事件
    for event in pygame.event.get():  # 修复缩进，放入while循环内
        if event.type == pygame.QUIT:
            running = False

        # 处理敌机被击中后的恢复事件
        elif event.type == pygame.USEREVENT + 1:
            for enemy in enemies:
                enemy.current_image = enemy.images["normal"]
            pygame.time.set_timer(pygame.USEREVENT + 1, 0)  # 停止定时器

        # 鼠标移动事件（检测按钮悬停）
        elif event.type == pygame.MOUSEMOTION:
            if game_state == "menu":
                start_button.check_hover(mouse_pos)
                quit_button.check_hover(mouse_pos)
            elif game_state == "playing":
                instructions_button_playing.check_hover(mouse_pos)
            elif game_state == "instructions":
                back_button.check_hover(mouse_pos)
            elif game_state == "pause":
                instructions_button_pause.check_hover(mouse_pos)
            elif game_state == "game_over":
                instructions_button_game_over.check_hover(mouse_pos)

        # 鼠标点击事件
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if game_state == "menu":
                if start_button.is_clicked(mouse_pos):
                    game_state = "playing"
                elif quit_button.is_clicked(mouse_pos):
                    running = False
            elif game_state == "playing":
                if instructions_button_playing.is_clicked(mouse_pos):
                    game_state = "instructions"
            elif game_state == "instructions":
                if back_button.is_clicked(mouse_pos):
                    game_state = "playing"
            elif game_state == "pause":
                if instructions_button_pause.is_clicked(mouse_pos):
                    game_state = "instructions"
            elif game_state == "game_over":
                if instructions_button_game_over.is_clicked(mouse_pos):
                    game_state = "instructions"

        # 键盘按键事件
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if game_state == "playing":
                    game_state = "pause"
                elif game_state == "pause" or game_state == "instructions":
                    game_state = "playing"
            elif event.key == pygame.K_SPACE:
                if game_state == "pause":
                    game_state = "playing"
            elif event.key == pygame.K_r:
                if game_state == "game_over":
                    reset_game()
                    game_state = "playing"

    # 游戏逻辑更新
    if game_state == "playing":
        # 更新背景
        background.update()

        # 更新玩家
        player.update()

        # 玩家射击
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE]:
            new_bullets = player.shoot()
            if new_bullets:
                bullets.extend(new_bullets)

        # 生成敌机
        if current_time - enemy_spawn_timer > enemy_spawn_interval:
            enemy_spawn_timer = current_time
            # 根据分数计算难度等级
            difficulty_level = score // 50
            create_enemies(difficulty_level)
            # 随着难度增加，减少敌机生成间隔
            enemy_spawn_interval = max(500, 2000 - (difficulty_level * 100))

        # 更新敌机
        for enemy in enemies[:]:
            enemy.update()
            # 敌机射击
            enemy_bullet = enemy.shoot()
            if enemy_bullet:
                enemy_bullets.append(enemy_bullet)
            # 移除超出屏幕的敌机
            if enemy.y > SCREEN_HEIGHT:
                enemies.remove(enemy)

        # 更新子弹
        for bullet in bullets[:]:
            bullet.update()
            if bullet.is_off_screen():
                bullets.remove(bullet)

        for bullet in enemy_bullets[:]:
            bullet.update()
            if bullet.is_off_screen():
                enemy_bullets.remove(bullet)

        # 更新爆炸效果
        for explosion in explosions[:]:
            if explosion.update():
                explosions.remove(explosion)

        # 检查碰撞
        collision_result = check_collisions()
        if collision_result == "game_over":
            game_state = "game_over"

        # 检查武器升级
        upgrade_message = check_weapon_upgrades()
        if upgrade_message:
            message = upgrade_message
            message_timer = current_time

    # 渲染游戏
    render_game()

    # 显示升级消息
    if message and current_time - message_timer < 2000:  # 显示2秒
        message_surf = font_medium.render(message, True, YELLOW)
        message_rect = message_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        screen.blit(message_surf, message_rect)
    elif message and current_time - message_timer >= 2000:
        message = ""
    # 更新屏幕
    pygame.display.flip()

    # 控制帧率
    clock.tick(FPS)

# 退出游戏
pygame.quit()
sys.exit()
