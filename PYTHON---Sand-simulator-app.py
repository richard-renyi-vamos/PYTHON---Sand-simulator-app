import pygame
import random
import time

# --- Constants ---
# Simulation parameters
GRID_WIDTH = 100
GRID_HEIGHT = 100
CELL_SIZE = 8

# Pygame Setup
SCREEN_WIDTH = GRID_WIDTH * CELL_SIZE
SCREEN_HEIGHT = GRID_HEIGHT * CELL_SIZE
CAPTION = "Python Sand Simulator"

# Colors (R, G, B)
COLOR_BLACK = (0, 0, 0)
COLOR_SAND = (255, 223, 0)  # Yellow/Gold
COLOR_STONE = (100, 100, 100) # Gray
COLOR_AIR = COLOR_BLACK

# Material IDs
AIR = 0
SAND = 1
STONE = 2

# --- Initialization ---
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption(CAPTION)
clock = pygame.time.Clock()

# Initialize the world grid with AIR
world = [[AIR for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]

def get_color(material_id):
    """Maps a material ID to its RGB color."""
    if material_id == SAND:
        return COLOR_SAND
    elif material_id == STONE:
        return COLOR_STONE
    else:
        return COLOR_AIR

def is_valid(x, y):
    """Checks if coordinates are within the grid bounds."""
    return 0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT

def initialize_walls():
    """Adds a base layer of STONE to contain the sand."""
    for x in range(GRID_WIDTH):
        world[GRID_HEIGHT - 1][x] = STONE # Bottom wall
    
    # Optional: Add side walls
    for y in range(GRID_HEIGHT):
        world[y][0] = STONE
        world[y][GRID_WIDTH - 1] = STONE

initialize_walls()

def update_sand_physics():
    """
    Applies simple gravity rules to the sand particles.
    The simulation runs from bottom-up (low y to high y) to ensure
    particles are updated correctly before checking the new position.
    """
    
    # Iterate from the second-to-last row up to the top row
    for y in range(GRID_HEIGHT - 2, -1, -1):
        # Iterate across the row
        for x in range(1, GRID_WIDTH - 1):
            if world[y][x] == SAND:
                # Rule 1: Fall straight down if possible
                if world[y + 1][x] == AIR:
                    world[y + 1][x] = SAND
                    world[y][x] = AIR
                else:
                    # Rule 2: Try to slide diagonally left or right
                    # Check bottom-left and bottom-right
                    left_empty = world[y + 1][x - 1] == AIR
                    right_empty = world[y + 1][x + 1] == AIR

                    if left_empty and right_empty:
                        # If both are empty, choose randomly
                        if random.choice([True, False]):
                            world[y + 1][x + 1] = SAND
                            world[y][x] = AIR
                        else:
                            world[y + 1][x - 1] = SAND
                            world[y][x] = AIR
                    elif left_empty:
                        # Fall left
                        world[y + 1][x - 1] = SAND
                        world[y][x] = AIR
                    elif right_empty:
                        # Fall right
                        world[y + 1][x + 1] = SAND
                        world[y][x] = AIR
                    # If neither, the sand settles and stays put.

def draw_world():
    """Renders the grid onto the Pygame screen."""
    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            material_id = world[y][x]
            color = get_color(material_id)
            
            # Draw the cell rectangle
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(screen, color, rect)

def handle_input():
    """Handles mouse clicks for placing particles."""
    mouse_buttons = pygame.mouse.get_pressed()
    
    if mouse_buttons[0]: # Left click
        mouse_pos = pygame.mouse.get_pos()
        grid_x = mouse_pos[0] // CELL_SIZE
        grid_y = mouse_pos[1] // CELL_SIZE
        
        # Place a small "brush" of sand
        brush_size = 3
        for dx in range(-brush_size // 2, brush_size // 2 + 1):
            for dy in range(-brush_size // 2, brush_size // 2 + 1):
                x = grid_x + dx
                y = grid_y + dy
                if is_valid(x, y) and world[y][x] == AIR:
                    world[y][x] = SAND
    elif mouse_buttons[2]: # Right click
        mouse_pos = pygame.mouse.get_pos()
        grid_x = mouse_pos[0] // CELL_SIZE
        grid_y = mouse_pos[1] // CELL_SIZE
        
        # Erase a small "brush"
        brush_size = 5
        for dx in range(-brush_size // 2, brush_size // 2 + 1):
            for dy in range(-brush_size // 2, brush_size // 2 + 1):
                x = grid_x + dx
                y = grid_y + dy
                if is_valid(x, y) and world[y][x] != STONE: # Cannot erase stone walls
                    world[y][x] = AIR


# --- Main Game Loop ---
running = True
while running:
    # 1. Handle Events (Quit)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_q: # Press 'Q' to quit
                running = False

    # 2. Input
    handle_input()
    
    # 3. Update
    # Run the physics simulation step
    update_sand_physics()

    # 4. Draw
    screen.fill(COLOR_BLACK) # Clear the screen
    draw_world()
    
    # Update the full display surface to the screen
    pygame.display.flip()

    # Control the simulation speed (e.g., 60 frames per second)
    clock.tick(60) 

pygame.quit()
