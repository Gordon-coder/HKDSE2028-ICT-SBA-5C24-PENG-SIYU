#!/bin/python3
import math
from ortools.sat.python import cp_model

MIN_CLASSES = 2
MAX_CLASSES = 26
MIN_STUDENTS_PER_CLASS = 30
EMPTY_SEAT = "."


def get_neighbor_pairs(rows, columns):
    """Return each pair of seats that touch horizontally, vertically, or diagonally."""
    pairs = []
    earlier_directions = ((-1, -1), (-1, 0), (-1, 1), (0, -1))

    for row in range(rows):
        for column in range(columns):
            seat = row * columns + column
            for row_change, column_change in earlier_directions:
                neighbor_row = row + row_change
                neighbor_column = column + column_change
                if 0 <= neighbor_row < rows and 0 <= neighbor_column < columns:
                    neighbor = neighbor_row * columns + neighbor_column
                    pairs.append((seat, neighbor))

    return pairs


def generate_seating_plan(students_in_classes, rows, columns):
    """Use CP-SAT to assign classes while enforcing counts and adjacency rules."""
    classes = [class_name for class_name, _ in students_in_classes]
    student_counts = [count for _, count in students_in_classes]
    seat_count = rows * columns
    model = cp_model.CpModel()

    # assigned[seat][class_index] is 1 when that class occupies the seat.
    assigned = [
        [
            model.NewBoolVar(f"seat_{seat}_class_{class_index}")
            for class_index in range(len(classes))
        ]
        for seat in range(seat_count)
    ]

    # A seat holds zero or one student; zero means that the seat is empty.
    for seat in range(seat_count):
        model.Add(sum(assigned[seat]) <= 1)

    # Seat exactly the input number of students from each class.
    for class_index, student_count in enumerate(student_counts):
        model.Add(
            sum(assigned[seat][class_index] for seat in range(seat_count))
            == student_count
        )

    # Forbid each class from occupying both ends of any neighboring-seat pair.
    neighbor_pairs = get_neighbor_pairs(rows, columns)
    for first_seat, second_seat in neighbor_pairs:
        for class_index in range(len(classes)):
            model.Add(
                assigned[first_seat][class_index]
                + assigned[second_seat][class_index]
                <= 1
            )

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 60.0
    solver.parameters.num_search_workers = 8
    solver.parameters.log_search_progress = True

    print(
        f"Solving {rows}x{columns} seating grid with "
        f"{len(classes)} classes and {len(neighbor_pairs)} neighbor pairs...",
        flush=True,
    )
    status = solver.Solve(model)
    print(
        f"Solver status: {solver.StatusName(status)} "
        f"(elapsed {solver.WallTime():.2f}s).",
        flush=True,
    )

    if status == cp_model.INFEASIBLE:
        print("The solver proved that no seating plan satisfies these constraints.")
        return None
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        print("The solver stopped without determining whether a plan exists.")
        return None

    # Recover class assignments, then number students within each class.
    seat_classes = []
    for seat in range(seat_count):
        assigned_class = next(
            (
                classes[class_index]
                for class_index in range(len(classes))
                if solver.Value(assigned[seat][class_index])
            ),
            None,
        )
        seat_classes.append(assigned_class)

    student_numbers = {class_name: 0 for class_name in classes}
    plan = []
    for class_name in seat_classes:
        if class_name is None:
            plan.append(EMPTY_SEAT)
            continue

        student_numbers[class_name] += 1
        plan.append(f"{class_name}{student_numbers[class_name]:02d}")

    return [plan[start:start + columns] for start in range(0, seat_count, columns)]


def main():
    try:
        num_of_classes = int(input("Number of classes: "))
        if not MIN_CLASSES <= num_of_classes <= MAX_CLASSES:
            raise ValueError(
                f"Enter between {MIN_CLASSES} and {MAX_CLASSES} classes."
            )

        students_in_classes = []
        for index in range(num_of_classes):
            class_name = chr(ord("A") + index)
            student_count = int(input(f"Students in {class_name} class: "))
            if student_count < MIN_STUDENTS_PER_CLASS:
                raise ValueError(
                    f"Each class must contain at least {MIN_STUDENTS_PER_CLASS} students."
                )
            students_in_classes.append((class_name, student_count))
    except ValueError as error:
        print(f"Input error: {error}")
        return

    total_students = sum(count for _, count in students_in_classes)
    rows = math.ceil(math.sqrt(total_students))
    columns = math.ceil(total_students / rows)

    print(
        "Class counts: "
        + ", ".join(f"{class_name}={count}" for class_name, count in students_in_classes)
    )
    print(f"Students: {total_students}; seating grid: {rows} rows x {columns} columns.")
    plan = generate_seating_plan(students_in_classes, rows, columns)

    if plan is None:
        return

    print("Seating Plan:")
    for row in plan:
        print("  ".join(row))


if __name__ == "__main__":
    main()
