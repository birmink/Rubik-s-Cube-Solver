import solver
from collections import Counter


def build_facelet_string(cubies):
    # Define positions for each face in 3D space
    face_positions = {
        'U': [(x, 1, z) for z in [-1, 0, 1] for x in [-1, 0, 1]],
        'R': [(1, y, z) for y in [1, 0, -1] for z in [1, 0, -1]],
        'F': [(x, y, 1) for y in [1, 0, -1] for x in [-1, 0, 1]],
        'D': [(x, -1, z) for z in [1, 0, -1] for x in [-1, 0, 1]],
        'L': [(-1, y, z) for y in [1, 0, -1] for z in [-1, 0, 1]],  
        'B': [(x, y, -1) for y in [1, 0, -1] for x in [1, 0, -1]],  
    }

    # Center positions
    face_centers = {
        'U': (0, 1, 0), 'D': (0, -1, 0),
        'F': (0, 0, 1), 'B': (0, 0, -1),
        'L': (-1, 0, 0), 'R': (1, 0, 0)
    }

    # Map each face to its center color
    color_for_face = {}
    for face, pos in face_centers.items():
        for cubie in cubies:
            if cubie.position == pos and face in cubie.colors:
                color_for_face[face] = cubie.colors[face]
                break
        else:
            raise ValueError(f"Center for face {face} not found")

    # Build a grid of facelets for each face using cubie data
    face_grids = {}
    for face in ['U', 'R', 'F', 'D', 'L', 'B']:
        face_grids[face] = []
        for pos in face_positions[face]:
            for cubie in cubies:
                if cubie.position == pos:
                    color = cubie.colors.get(face)
                    if not color:
                        raise ValueError(f"Missing color at {pos} on face {face}")
                    face_grids[face].append(color)
                    break
            else:
                raise ValueError(f"No cubie found at position {pos} for face {face}")

    # Map colors back to their corresponding face letters
    color_to_face = {v: k for k, v in color_for_face.items()}

    # Flatten all face grids into one long string and convert colors to face letters
    raw_string = ''.join(''.join(face_grids[face]) for face in ['U', 'R', 'F', 'D', 'L', 'B'])
    translated = ''.join(color_to_face.get(c, '?') for c in raw_string)

    # Verify that the resulting facelet string is valid: 9 stickers per face
    count = Counter(translated)
    for f in 'URFDLB':
        if count[f] != 9:
            raise ValueError(f"Face '{f}' has {count[f]} stickers, expected 9")
    if '?' in translated or len(translated) != 54:
        raise ValueError("Invalid or incomplete facelet string")

    print("Facelet string:", translated)
    return translated

# Converts Kociemba-style solution string to internal move representation
def parse_solution_to_moves(solution_str):
    moves = []
    for move in solution_str.split():
        face = move[0]
        suffix = move[1:] if len(move) > 1 else ''
        if suffix == "'":
            moves.append((face, -1)) 
        elif suffix == "2":
            moves.append((face, 1))    
            moves.append((face, 1))
        else:
            moves.append((face, 1))    
    return moves

# Top-level function to compute the full Kociemba solution as face moves
def full_lbl_solver(cubies):
    try:
        facelet_str = build_facelet_string(cubies)   
        solution = solver.solve(facelet_str)          
        return parse_solution_to_moves(solution)      
    except Exception as e:
        print("Error solving with Kociemba:", e)
        return []
