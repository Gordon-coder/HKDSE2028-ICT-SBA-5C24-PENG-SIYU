#!/bin/python3
import math

num_of_classes = int(input("number of classes: "))

total_students = 0
students_in_classes = []
for i in range(num_of_classes):
    cls = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[i]
    num_of_students = int(input(f"students in {cls} class:"))
    students_in_classes.append([cls, num_of_students])
    total_students += num_of_students

rows = math.floor(math.sqrt(total_students))
columns = total_students // rows + (1 if total_students % rows != 0 else 0)

plan = [[None for j in range(columns)] for i in range(rows)]

index_map = []

r = 0
c = 0
for i in range(total_students):
    index_map.append((r, c))
    if c > 0 and r < rows - 1:
        c -= 1
        r += 1
    else:
        if r == rows - 1:
            while c > 0:
                c -= 1
                r += 1
        c = r+1
        r = 0
        while c >= columns:
            c -= 1
            r += 1

completed = False

for i in range(total_students):
    r, c = index_map[i]

    try:
        top = plan[r-1][c]
    except IndexError:
        top = None

    try:
        left = plan[r][c-1]
    except IndexError:
        left = None

    try:
        topleft = plan[r-1][c-1]
    except IndexError:
        topleft = None

    try:
        topright = plan[r-1][c+1]
    except IndexError:
        topright = None

    index = 0
    students_in_classes.sort(key=lambda x: x[1], reverse=True)
    for j, (cls, num) in enumerate(students_in_classes):
        if num > 0:
            if cls in (top, left, topleft, topright):
                index += 1
                continue
            else:
                students_in_classes[j][1] -= 1
                break
    else:
        break

    plan[r][c] = students_in_classes[index][0]
else:
    completed = True

if not completed:
    print("Could not complete seating plan without adjacent students from the same class.")

print("Seating Plan:")
for row in plan:
    print("  ".join(student if student is not None else "." for student in row))
