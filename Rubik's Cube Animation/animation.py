import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import random
from solver import build_facelet_string, parse_solution_to_moves
import kociemba


global_rot_x = 25
global_rot_y = 30
mouse_down = False
last_mouse_pos = (0, 0)


FACE_TO_VEC = {
    'U': (0, 1, 0), 'D': (0, -1, 0),
    'F': (0, 0, 1), 'B': (0, 0, -1),
    'L': (-1, 0, 0), 'R': (1, 0, 0)
}


AXIS_CYCLES = {
    (1, 0, 0): ['U', 'F', 'D', 'B'],
    (-1, 0, 0): ['U', 'B', 'D', 'F'],
    (0, 1, 0): ['F', 'R', 'B', 'L'],
    (0, -1, 0): ['F', 'L', 'B', 'R'],
    (0, 0, 1): ['U', 'L', 'D', 'R'],
    (0, 0, -1): ['U', 'R', 'D', 'L']
}


class Cubie:
    def __init__(self, position, colors):
        self.position = position              
        self.colors = colors                  
        self.rotation_axis = None             
        self.rotation_angle = 0               
        self.rotating = False                 
        self.direction = 1                    

    
    def start_rotation(self, axis, direction):
        self.rotation_axis = axis
        self.rotation_angle = 0
        self.rotating = True
        self.direction = direction

    # Update rotation and stop when 90 degrees reached
    def update_rotation(self, delta):
        if self.rotating:
            self.rotation_angle += self.direction * delta
            if abs(self.rotation_angle) >= 90:
                self.rotation_angle = 90 * self.direction
                self.rotating = False
                return True
        return False


def scramble_cube(move_count=20):
    faces = ['U', 'D', 'F', 'B', 'L', 'R']
    directions = [-1, 1]
    scramble_moves = []
    for _ in range(move_count):
        face = random.choice(faces)
        direction = random.choice(directions)
        scramble_moves.append((face, direction))
    return scramble_moves

# Create a list of all cubies
def create_cube():
    cubies = []
    for x in [-1, 0, 1]:
        for y in [-1, 0, 1]:
            for z in [-1, 0, 1]:
                if x == y == z == 0:
                    continue  
                face_colors = {}
                if y == 1: face_colors['U'] = 'Y'
                if y == -1: face_colors['D'] = 'W'
                if z == 1: face_colors['F'] = 'B'
                if z == -1: face_colors['B'] = 'G'
                if x == -1: face_colors['L'] = 'O'
                if x == 1: face_colors['R'] = 'R'
                cubies.append(Cubie((x, y, z), face_colors))
    return cubies

# Rotate logical position based on axis and direction
def rotate_position(pos, axis, direction):
    x, y, z = pos
    if axis == (1, 0, 0): return (x, -z * direction, y * direction)
    if axis == (-1, 0, 0): return (x, z * direction, -y * direction)
    if axis == (0, 1, 0): return (z * direction, y, -x * direction)
    if axis == (0, -1, 0): return (-z * direction, y, x * direction)
    if axis == (0, 0, 1): return (-y * direction, x * direction, z)
    if axis == (0, 0, -1): return (y * direction, -x * direction, z)
    return pos

# Update face colors rotated
def rotate_colors(cubie, axis, direction):
    cycle = AXIS_CYCLES.get(axis)
    if not cycle:
        return
    new_colors = cubie.colors.copy()
    for i in range(4):
        from_face = cycle[i]
        to_face = cycle[(i + direction) % 4]
        if from_face in cubie.colors:
            new_colors[to_face] = cubie.colors[from_face]
        elif to_face in new_colors:
            del new_colors[to_face]
    cubie.colors = new_colors

#static cubie
def draw_static_cubie(cubie):
    size = 0.9
    colors_rgb = {'W': (1,1,1), 'Y': (1,1,0), 'G': (0,1,0), 'B': (0,0,1), 'O': (1,0.5,0), 'R': (1,0,0)}
    faces = [
        ([[-1,1,-1],[1,1,-1],[1,1,1],[-1,1,1]], 'U'),
        ([[-1,-1,-1],[-1,-1,1],[1,-1,1],[1,-1,-1]], 'D'),
        ([[-1,-1,1],[-1,1,1],[1,1,1],[1,-1,1]], 'F'),
        ([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1]], 'B'),
        ([[-1,-1,-1],[-1,1,-1],[-1,1,1],[-1,-1,1]], 'L'),
        ([[1,-1,-1],[1,-1,1],[1,1,1],[1,1,-1]], 'R')
    ]
    glPushMatrix()
    glTranslatef(*[v * 1.1 for v in cubie.position])
    for face_vertices, face_key in faces:
        glBegin(GL_QUADS)
        glColor3fv(colors_rgb.get(cubie.colors.get(face_key, None), (0, 0, 0)))
        for vertex in face_vertices:
            glVertex3f(*[coord * size / 2 for coord in vertex])
        glEnd()
    glPopMatrix()

#rotating cubies together for a face turn animation
def draw_rotating_face(cubies, axis, angle):
    glPushMatrix()
    axis = np.array(axis, dtype=float)
    axis /= np.linalg.norm(axis)
    positions = np.array([c.position for c in cubies])
    center = np.mean(positions, axis=0)
    axis_index = np.argmax(np.abs(axis))
    center[axis_index] = cubies[0].position[axis_index]
    glTranslatef(*center)
    glRotatef(angle, *axis)
    glTranslatef(*-center)
    for cubie in cubies:
        draw_static_cubie(cubie)
    glPopMatrix()


def get_face_cubies(cubies, face):
    axis_map = {'U': (1, 'y'), 'D': (-1, 'y'), 'F': (1, 'z'), 'B': (-1, 'z'), 'L': (-1, 'x'), 'R': (1, 'x')}
    value, axis = axis_map[face]
    return [c for c in cubies if {'x': c.position[0], 'y': c.position[1], 'z': c.position[2]}[axis] == value]

#rotating a face
def animate_rotation(cubies, face, direction):
    axis_map = {
        'U': (0, 1, 0), 'D': (0, -1, 0),
        'F': (0, 0, 1), 'B': (0, 0, -1),
        'L': (-1, 0, 0), 'R': (1, 0, 0)
    }
    axis = axis_map[face]
    rotating = get_face_cubies(cubies, face)
    for c in rotating:
        c.start_rotation(axis, direction)
    return rotating

# Update the logical state of cubies after a completed face rotation
def update_logical_positions(rotating_cubies, axis, direction):
    for cubie in rotating_cubies:
        cubie.position = rotate_position(cubie.position, axis, direction)
        rotate_colors(cubie, axis, direction)


def render_text_lines(text, font, max_width=700):
    words = text.split(' ')
    lines = []
    current_line = ''
    for word in words:
        test_line = current_line + word + ' '
        if font.size(test_line)[0] <= max_width:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = word + ' '
    lines.append(current_line)
    return lines


def main():
    global global_rot_x, global_rot_y, mouse_down, last_mouse_pos
    pygame.init()
    pygame.font.init()
    font = pygame.font.SysFont('consolas', 20)

    display = (800, 600)
    screen = pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Rubik's Cube")
    glEnable(GL_DEPTH_TEST)

    cubies = create_cube()
    scramble_queue = scramble_cube()
    scramble_string = " ".join([face + ("'" if d == 1 else "") for face, d in scramble_queue])
    print("Initial Scramble:", scramble_string)
    solution_text = ""
    clock = pygame.time.Clock()
    current_move_state = None

    running = True
    while running:
        delta_time = clock.tick(60) / 1000.0
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()
        gluPerspective(45, (display[0]/display[1]), 0.1, 100)
        glTranslatef(0.0, 0.0, -15)
        glRotatef(global_rot_x, 1, 0, 0)
        glRotatef(global_rot_y, 0, 1, 0)

        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_down = True
                last_mouse_pos = pygame.mouse.get_pos()
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                mouse_down = False
            elif event.type == pygame.MOUSEMOTION and mouse_down:
                x, y = pygame.mouse.get_pos()
                dx, dy = x - last_mouse_pos[0], y - last_mouse_pos[1]
                global_rot_x += dy * 0.5
                global_rot_y += dx * 0.5
                last_mouse_pos = (x, y)
            elif event.type == pygame.KEYDOWN:
                char = event.unicode
                if char in ['u', 'r', 'f', 'd', 'l', 'b']:
                    face = char.upper()
                    direction = -1
                    rotating_cubies = animate_rotation(cubies, face, direction)
                    current_move_state = {
                        'face': face,
                        'direction': direction,
                        'cubies': rotating_cubies
                    }
                elif char in ['U', 'R', 'F', 'D', 'L', 'B']:
                    face = char
                    direction = 1
                    rotating_cubies = animate_rotation(cubies, face, direction)
                    current_move_state = {
                        'face': face,
                        'direction': direction,
                        'cubies': rotating_cubies
                    }
                elif char == 's':
                    solution_text = "Scramble: " + scramble_cube(cubies)
                elif event.key == pygame.K_SPACE:
                    try:
                        logical_state = [Cubie(c.position, c.colors.copy()) for c in cubies]
                        facelet_str = build_facelet_string(logical_state)
                        solution = kociemba.solve(facelet_str)
                        moves = parse_solution_to_moves(solution)
                        move_names = []
                        for face, direction in moves:
                            suffix = "'" if direction == -1 else "2" if direction == 2 else ""
                            move_names.append(face + suffix)
                        solution_text = " ".join(move_names)
                        print("Moves:", solution_text)
                    except Exception as e:
                        print("Solve error:", e)
                        solution_text = "Solve error"

        # Animate rotating face
        if current_move_state:
            for c in current_move_state['cubies']:
                c.update_rotation(delta_time * 180)
            draw_rotating_face(
                current_move_state['cubies'],
                current_move_state['cubies'][0].rotation_axis,
                current_move_state['cubies'][0].rotation_angle
            )
            if all(not c.rotating for c in current_move_state['cubies']):
                update_logical_positions(
                    current_move_state['cubies'],
                    current_move_state['cubies'][0].rotation_axis,
                    current_move_state['direction']
                )
                current_move_state = None

        
        for c in cubies:
            if not current_move_state or c not in current_move_state['cubies']:
                draw_static_cubie(c)

        
        if solution_text:
            text_lines = render_text_lines("Moves: " + solution_text, font)
            overlay = pygame.Surface((display[0], len(text_lines) * 25), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 0))  
            for i, line in enumerate(text_lines):
                rendered = font.render(line, True, (255, 255, 255))
                overlay.blit(rendered, (10, i * 25))
            screen.blit(overlay, (0, 0)) 

        pygame.display.set_caption("Rubik's Cube - Logic Solve Output")
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
