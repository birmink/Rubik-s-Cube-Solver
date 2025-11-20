#Simple test program to debug facelets on rotations

def print_cube(facelets):
    if len(facelets) != 54:
        print("Invalid facelet string length.")
        return

    # Split into faces
    U = facelets[0:9]
    R = facelets[9:18]
    F = facelets[18:27]
    D = facelets[27:36]
    L = facelets[36:45]
    B = facelets[45:54]

    def format_face(face):
        return [face[0:3], face[3:6], face[6:9]]

    U_face = format_face(U)
    R_face = format_face(R)
    F_face = format_face(F)
    D_face = format_face(D)
    L_face = format_face(L)
    B_face = format_face(B)

    def print_face_row(row):
        return ' '.join(row)

    print("      Up")
    for row in U_face:
        print("      " + print_face_row(row))

    print("Left Front Right Back")
    for i in range(3):
        print(print_face_row(L_face[i]) + '   ' +
              print_face_row(F_face[i]) + '   ' +
              print_face_row(R_face[i]) + '   ' +
              print_face_row(B_face[i]))

    print("      Down")
    for row in D_face:
        print("      " + print_face_row(row))

# Example usage
facelet_str = "BBBUUUUUUDBBRRRRRRRRRUFFUFFFDDFDDFDDFFULLLLLLLLLBBDBBD"
print_cube(facelet_str)
