# -*- coding: utf-8 -*-
"""
Created on Tue Nov 26 10:25:41 2024

@author: 
"""

import turtle

"""
Función para generar el sistema L basado en reglas de producción.
Cada iteración aplica las reglas a la cadena actual para generar una nueva cadena.
Matemáticamente, esto es un sistema de reescritura: 
    - Comenzamos con un axioma (cadena inicial).
    - En cada iteración, cada símbolo se reemplaza según una regla definida.

"""
def create_l_system(iters, axiom, rules):
    start_string = axiom
    for _ in range(iters):
        start_string = "".join(rules[i] if i in rules else i for i in start_string)
    return start_string


def draw_l_system(t, instructions, angle, distance):
    for cmd in instructions:
        if cmd == 'F':  # Avanzar en línea recta.
            t.forward(distance)
        elif cmd == '+':  # Girar a la derecha.
            t.right(angle)
        elif cmd == '-':  # Girar a la izquierda.
            t.left(angle)


def main(iterations, axiom, rules, angle, length=8, size=2, y_offset=0,
        x_offset=0, offset_angle=0, width=800, height=800):
    inst = create_l_system(iterations, axiom, rules)

    t = turtle.Turtle()
    wn = turtle.Screen()
    wn.setup(width, height)

    t.up()
    t.home()
    t.down()

    t.speed(0)  
    t.pensize(size)
   
    draw_l_system(t, inst, angle, length)  
    t.hideturtle()  
    wn.exitonclick()


"""
Curva de Koch.
- Axioma: "F" (línea inicial).
- Regla: "F -> F+F-F-F+F" (extensión de línea y rotaciones).
- Ángulo: 90°.
- Iteraciones: Número de pasos de reescritura.

"""
if __name__ == "__main__":
    iterations = 4  # Profundidad del fractal.
    axiom = "F"  # Axioma inicial.
    rules = {"F": "F+F-F-F+F"}  # Reglas de producción.
    angle = 90  # Ángulo de rotación.
    
    # Llamamos a la función principal para dibujar.
    main(iterations, axiom, rules, angle, length=10, size=2)

