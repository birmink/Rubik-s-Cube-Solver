# Rubik’s Cube Solver & Visualizer

Interactive Rubik’s Cube solver with a 3D visualizer built using Pygame and OpenGL.  
Supports manual cube manipulation, real-time animations, and automated solving using the Kociemba algorithm.

This project demonstrates **graphics programming**, **algorithm integration**, and **interactive software design**.

---

## Features

- 3D Rubik’s Cube visualization
- Interactive cube rotation using mouse controls
- Keyboard-controlled scrambling and solving
- Animated solution playback
- Integration with a Rubik’s Cube solving algorithm
- Modular and object-oriented design

---

## Project Overview

The project consists of:
- A visualizer built with **Pygame** and **OpenGL**
- A Rubik’s Cube data model representing cube state
- A solver that computes a valid solution sequence
- Animation logic to step through solution moves visually

The cube can be scrambled, manipulated, and solved within the same interface.

---

## Controls

- **Mouse drag** – Rotate the cube view
- **Keyboard input** – Trigger scramble or solve actions
- **Spacebar** – Solve the current cube state
- **Additional keys** – May control rotation or reset (depending on implementation)

---

## Solver

The project uses a Rubik’s Cube solving algorithm to generate solution sequences from arbitrary cube states.  
Solutions are displayed step-by-step through smooth animations rather than instant state changes.

This separation between **logic** and **visualization** improves clarity and extensibility.

---

## How to Run

From the project directory, install dependencies and run:

```bash
python main.py
```
Ensure that pygame and PyOpenGL are installed before running.

---

## Requirements & Installation

- Python 3.x
- Pygame
- PyOpenGL

Install dependencies:

```bash
pip install pygame PyOpenGL
```
---

## Concepts Demonstrated

- 3D graphics rendering
- Event-driven programming
- Algorithm integration
- State representation and transformations
- Object-oriented Python design
- Animation and user interaction

---

## Educational Value

This project is suitable for coursework or practice involving:
- Computer Graphics
- Algorithms and Problem Solving
- Game Development
- Interactive Systems
- Software Engineering Design

---

## Author

Kimberly Birmingham

---

## License

Educational use only.
