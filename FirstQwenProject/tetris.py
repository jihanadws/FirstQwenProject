import pygame
import random
import time

# Initialize pygame
pygame.init()

# Constants
SCREEN_WIDTH = 500
SCREEN_HEIGHT = 600
GRID_SIZE = 20
GRID_WIDTH = 10
GRID_HEIGHT = 20
SIDEBAR_WIDTH = 120

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
GRAY = (128, 128, 128)

# Tetromino shapes
SHAPES = [
    [[1, 1, 1, 1]],  # I
    [[1, 1], [1, 1]],  # O
    [[0, 1, 0], [1, 1, 1]],  # T
    [[0, 1, 1], [1, 1, 0]],  # S
    [[1, 1, 0], [0, 1, 1]],  # Z
    [[1, 0, 0], [1, 1, 1]],  # J
    [[0, 0, 1], [1, 1, 1]]   # L
]

# Tetromino colors
COLORS = [CYAN, YELLOW, MAGENTA, GREEN, RED, BLUE, ORANGE]

class Tetromino:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.shape_idx = random.randint(0, len(SHAPES) - 1)
        self.shape = SHAPES[self.shape_idx]
        self.color = COLORS[self.shape_idx]
        self.rotation = 0

    def rotate(self):
        # Transpose the matrix and reverse each row to rotate 90 degrees clockwise
        rows = len(self.shape)
        cols = len(self.shape[0])
        rotated = [[0 for _ in range(rows)] for _ in range(cols)]
        
        for r in range(rows):
            for c in range(cols):
                rotated[c][rows-1-r] = self.shape[r][c]
                
        return rotated

class TetrisGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Tetris Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 36)
        self.small_font = pygame.font.SysFont(None, 24)
        
        self.reset_game()
        
    def reset_game(self):
        self.grid = [[0 for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.current_piece = self.new_piece()
        self.next_piece = self.new_piece()
        self.game_over = False
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.fall_speed = 0.5  # seconds
        self.fall_time = 0
        
    def new_piece(self):
        return Tetromino(GRID_WIDTH // 2 - 1, 0)
    
    def valid_position(self, piece, x, y, shape=None):
        shape_to_check = shape if shape else piece.shape
        
        for r, row in enumerate(shape_to_check):
            for c, cell in enumerate(row):
                if cell:
                    pos_x, pos_y = x + c, y + r
                    if (pos_x < 0 or pos_x >= GRID_WIDTH or 
                        pos_y >= GRID_HEIGHT or 
                        (pos_y >= 0 and self.grid[pos_y][pos_x])):
                        return False
        return True
    
    def merge_piece(self):
        for r, row in enumerate(self.current_piece.shape):
            for c, cell in enumerate(row):
                if cell:
                    pos_y = self.current_piece.y + r
                    pos_x = self.current_piece.x + c
                    if pos_y >= 0:  # Only merge if piece is visible
                        self.grid[pos_y][pos_x] = self.current_piece.color
    
    def clear_lines(self):
        lines_to_clear = []
        for r in range(GRID_HEIGHT):
            if all(self.grid[r]):
                lines_to_clear.append(r)
                
        for line in lines_to_clear:
            del self.grid[line]
            self.grid.insert(0, [0 for _ in range(GRID_WIDTH)])
            
        # Update score
        if lines_to_clear:
            self.lines_cleared += len(lines_to_clear)
            self.score += [100, 300, 500, 800][min(len(lines_to_clear)-1, 3)] * self.level
            self.level = self.lines_cleared // 10 + 1
            self.fall_speed = max(0.05, 0.5 - (self.level - 1) * 0.05)
    
    def draw_grid(self):
        # Draw the main game area
        game_area = pygame.Rect(
            (SCREEN_WIDTH - SIDEBAR_WIDTH) // 2 - GRID_WIDTH * GRID_SIZE // 2,
            50,
            GRID_WIDTH * GRID_SIZE,
            GRID_HEIGHT * GRID_SIZE
        )
        
        pygame.draw.rect(self.screen, WHITE, game_area, 2)
        
        # Draw grid cells
        for r in range(GRID_HEIGHT):
            for c in range(GRID_WIDTH):
                if self.grid[r][c]:
                    pygame.draw.rect(
                        self.screen,
                        self.grid[r][c],
                        (
                            game_area.x + c * GRID_SIZE,
                            game_area.y + r * GRID_SIZE,
                            GRID_SIZE - 1,
                            GRID_SIZE - 1
                        )
                    )
        
        # Draw current piece
        if not self.game_over:
            for r, row in enumerate(self.current_piece.shape):
                for c, cell in enumerate(row):
                    if cell:
                        pygame.draw.rect(
                            self.screen,
                            self.current_piece.color,
                            (
                                game_area.x + (self.current_piece.x + c) * GRID_SIZE,
                                game_area.y + (self.current_piece.y + r) * GRID_SIZE,
                                GRID_SIZE - 1,
                                GRID_SIZE - 1
                            )
                        )
    
    def draw_sidebar(self):
        sidebar_x = (SCREEN_WIDTH - SIDEBAR_WIDTH) // 2 + GRID_WIDTH * GRID_SIZE // 2 + 10
        
        # Draw next piece preview
        next_text = self.font.render("Next Piece:", True, WHITE)
        self.screen.blit(next_text, (sidebar_x, 30))
        
        # Draw next piece
        if self.next_piece:
            for r, row in enumerate(self.next_piece.shape):
                for c, cell in enumerate(row):
                    if cell:
                        pygame.draw.rect(
                            self.screen,
                            self.next_piece.color,
                            (
                                sidebar_x + c * GRID_SIZE,
                                70 + r * GRID_SIZE,
                                GRID_SIZE - 1,
                                GRID_SIZE - 1
                            )
                        )
        
        # Draw score
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (sidebar_x, 150))
        
        # Draw level
        level_text = self.font.render(f"Level: {self.level}", True, WHITE)
        self.screen.blit(level_text, (sidebar_x, 190))
        
        # Draw lines cleared
        lines_text = self.font.render(f"Lines: {self.lines_cleared}", True, WHITE)
        self.screen.blit(lines_text, (sidebar_x, 230))
        
        # Draw controls
        controls_y = 280
        controls = [
            "CONTROLS:",
            "← → : Move",
            "↑ : Rotate",
            "↓ : Soft Drop",
            "Space : Hard Drop",
            "R : Restart",
            "ESC : Quit"
        ]
        
        for i, text in enumerate(controls):
            ctrl_text = self.small_font.render(text, True, WHITE)
            self.screen.blit(ctrl_text, (sidebar_x, controls_y + i * 20))
    
    def draw_game_over(self):
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(128)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
            
            game_over_text = self.font.render("GAME OVER", True, WHITE)
            score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
            restart_text = self.font.render("Press R to Restart", True, WHITE)
            
            self.screen.blit(game_over_text, (SCREEN_WIDTH//2 - game_over_text.get_width()//2, SCREEN_HEIGHT//2 - 40))
            self.screen.blit(score_text, (SCREEN_WIDTH//2 - score_text.get_width()//2, SCREEN_HEIGHT//2))
            self.screen.blit(restart_text, (SCREEN_WIDTH//2 - restart_text.get_width()//2, SCREEN_HEIGHT//2 + 40))
    
    def draw(self):
        self.screen.fill(BLACK)
        
        # Draw title
        title = self.font.render("TETRIS", True, WHITE)
        self.screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 10))
        
        self.draw_grid()
        self.draw_sidebar()
        self.draw_game_over()
        
        pygame.display.flip()
    
    def run(self):
        last_time = time.time()
        
        while True:
            current_time = time.time()
            delta_time = current_time - last_time
            last_time = current_time
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return
                    
                    if event.key == pygame.K_r:
                        self.reset_game()
                    
                    if not self.game_over:
                        if event.key == pygame.K_LEFT:
                            if self.valid_position(self.current_piece, self.current_piece.x - 1, self.current_piece.y):
                                self.current_piece.x -= 1
                                
                        elif event.key == pygame.K_RIGHT:
                            if self.valid_position(self.current_piece, self.current_piece.x + 1, self.current_piece.y):
                                self.current_piece.x += 1
                                
                        elif event.key == pygame.K_DOWN:
                            if self.valid_position(self.current_piece, self.current_piece.x, self.current_piece.y + 1):
                                self.current_piece.y += 1
                                
                        elif event.key == pygame.K_UP:
                            rotated_shape = self.current_piece.rotate()
                            if self.valid_position(self.current_piece, self.current_piece.x, self.current_piece.y, rotated_shape):
                                self.current_piece.shape = rotated_shape
                                
                        elif event.key == pygame.K_SPACE:
                            # Hard drop
                            while self.valid_position(self.current_piece, self.current_piece.x, self.current_piece.y + 1):
                                self.current_piece.y += 1
                            self.merge_piece()
                            self.clear_lines()
                            self.current_piece = self.next_piece
                            self.next_piece = self.new_piece()
                            
                            if not self.valid_position(self.current_piece, self.current_piece.x, self.current_piece.y):
                                self.game_over = True
            
            # Game logic
            if not self.game_over:
                self.fall_time += delta_time
                if self.fall_time >= self.fall_speed:
                    self.fall_time = 0
                    if self.valid_position(self.current_piece, self.current_piece.x, self.current_piece.y + 1):
                        self.current_piece.y += 1
                    else:
                        self.merge_piece()
                        self.clear_lines()
                        self.current_piece = self.next_piece
                        self.next_piece = self.new_piece()
                        
                        if not self.valid_position(self.current_piece, self.current_piece.x, self.current_piece.y):
                            self.game_over = True
            
            # Draw everything
            self.draw()
            self.clock.tick(60)

if __name__ == "__main__":
    game = TetrisGame()
    game.run()
    pygame.quit()