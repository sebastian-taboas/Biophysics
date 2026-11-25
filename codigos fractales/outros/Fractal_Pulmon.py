# -*- coding: utf-8 -*-
"""
Created on Fri Nov 19 18:26:26 2021

@author: pc
"""

import turtle
turtle.TurtleScreen._RUNNING = True

def arbol(longitudRama,r,t):
    if longitudRama > 1:
        t.pensize(r)
        t.forward(longitudRama*-20.)
        t.right(-55.7365)
        arbol(longitudRama/2.,r/2.,t)
        t.left(-111.473)
        arbol(longitudRama/2.,r/2.,t)
        t.right(-55.7365)
        t.backward(longitudRama*-20.)
    elif longitudRama < 1 and longitudRama >0.40:
        t.pensize(r)
        t. forward(longitudRama*-20.)
        t.right(-55.7365)
        arbol(longitudRama*2.**(-0.0831),r*2.**(-0.0831),t)
        t.left(-111.473)
        arbol(longitudRama*2.**(-0.0831),r*2.**(-0.0831),t)
        t.right(-55.7365)
        t.backward(longitudRama*-20.)


window = turtle.Screen()
window.tracer(2)
t = turtle.Turtle()
t.speed(10)
#t.color("red")

t.left(90)
#t.up()
t.forward(200)
#t.down()

#mejores resultados con longitudRama=9, r = 10
arbol(9.,10.,t)
window.update()
#turtle.mainloop()
window.exitonclick()