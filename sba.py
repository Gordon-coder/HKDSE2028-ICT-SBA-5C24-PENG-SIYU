#!/bin/python3
import math
import random

num_of_classes = int(input("number of classes: "))

total_students = 0
students_in_classes = []
for i in range(num_of_classes):
    cls = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[i]
    num_of_students = int(input(f"students in {cls} class:"))
    students_in_classes.append([cls, num_of_students])
    total_students += num_of_students

rows = math.ceil(math.sqrt(total_students))
columns = math.ceil(total_students / rows)

# populate seating plan
plan = [cls for cls, num in students_in_classes for _ in range(num)]
while len(plan) < rows*columns:
    plan.append(" ")
random.shuffle(plan)

pairs = []
for i, cls in enumerate(plan):
    if i % columns != 0: pairs.append((i, i-1))
    if i >= columns: pairs.append((i, i-columns))
    if i % columns != 0 and i >= columns: pairs.append((i, i-columns-1))
    if i % columns != columns-1 and i >= columns: pairs.append((i, i-columns+1))

EMPTY = " "

def evaluation(seating_plan):
    """Count neighboring student pairs from the same class."""
    return sum(
        seating_plan[left] != EMPTY and seating_plan[left] == seating_plan[right]
        for left, right in pairs
    )


# Keep track of which adjacency pairs can be affected by each seat swap.
adjacent_pairs = [[] for _ in plan]
for pair_index, (left, right) in enumerate(pairs):
    adjacent_pairs[left].append(pair_index)
    adjacent_pairs[right].append(pair_index)


def swap_delta(seating_plan, first, second):
    """Return the score change caused by swapping two seats."""
    affected_pairs = set(adjacent_pairs[first]) | set(adjacent_pairs[second])
    delta = 0
    for pair_index in affected_pairs:
        left, right = pairs[pair_index]
        old_left, old_right = seating_plan[left], seating_plan[right]
        old_conflict = old_left != EMPTY and old_left == old_right

        new_left = seating_plan[second] if left == first else (
            seating_plan[first] if left == second else old_left
        )
        new_right = seating_plan[second] if right == first else (
            seating_plan[first] if right == second else old_right
        )
        new_conflict = new_left != EMPTY and new_left == new_right
        delta += new_conflict - old_conflict
    return delta


best_plan = plan.copy()
best_score = evaluation(best_plan)
current_plan = plan.copy()
current_score = best_score
tabu_until = {}
max_search_depth = 10_000
log_interval = 100
label_counts = {}
for label in plan:
    label_counts[label] = label_counts.get(label, 0) + 1
total_possible_swaps = len(plan) * (len(plan) - 1) // 2
same_label_swaps = sum(count * (count - 1) // 2 for count in label_counts.values())
valid_swap_count = total_possible_swaps - same_label_swaps
candidate_count = min(400, valid_swap_count)
stagnation_limit = 120
stagnation = 0
completed = best_score == 0
search_iterations = 0

print(
    f"Tabu search started: initial conflicts={best_score}, "
    f"max iterations={max_search_depth}, candidates/iteration={candidate_count}.",
    flush=True,
)

for iteration in range(1, max_search_depth + 1):
    if completed or candidate_count == 0:
        break
    search_iterations = iteration

    # Sample distinct swaps directly. Seats can be anywhere in the plan;
    # equal labels are skipped because swapping them has no effect.
    candidates = set()
    while len(candidates) < candidate_count:
        first, second = random.sample(range(len(current_plan)), 2)
        if current_plan[first] != current_plan[second]:
            candidates.add((min(first, second), max(first, second)))

    best_candidate_score = math.inf
    best_candidates = []
    fallback_score = math.inf
    fallback_candidates = []

    for first, second in candidates:
        candidate_score = current_score + swap_delta(current_plan, first, second)
        move = (first, second)
        is_tabu = tabu_until.get(move, 0) > iteration

        if candidate_score < fallback_score:
            fallback_score = candidate_score
            fallback_candidates = [move]
        elif candidate_score == fallback_score:
            fallback_candidates.append(move)

        if is_tabu and candidate_score >= best_score:
            continue
        if candidate_score < best_candidate_score:
            best_candidate_score = candidate_score
            best_candidates = [move]
        elif candidate_score == best_candidate_score:
            best_candidates.append(move)

    # If every sampled move is tabu, still take the least harmful available move.
    if not best_candidates:
        best_candidate_score = fallback_score
        best_candidates = fallback_candidates

    first, second = random.choice(best_candidates)
    current_plan[first], current_plan[second] = current_plan[second], current_plan[first]
    current_score = best_candidate_score
    tabu_until[(first, second)] = iteration + random.randint(7, 15)

    if current_score < best_score:
        best_plan = current_plan.copy()
        best_score = current_score
        stagnation = 0
        print(
            f"Iteration {iteration}: new best conflicts={best_score} "
            f"(current conflicts={current_score}).",
            flush=True,
        )
    else:
        stagnation += 1

    completed = best_score == 0

    if iteration % log_interval == 0 and not completed:
        print(
            f"Iteration {iteration}/{max_search_depth}: "
            f"current conflicts={current_score}, best conflicts={best_score}, "
            f"stagnation={stagnation}.",
            flush=True,
        )

    # Random restarts help the search escape a plateau while retaining its best plan.
    if stagnation >= stagnation_limit and not completed:
        print(
            f"Iteration {iteration}: stagnation limit reached; restarting search.",
            flush=True,
        )
        current_plan = plan.copy()
        random.shuffle(current_plan)
        current_score = evaluation(current_plan)
        tabu_until.clear()
        stagnation = 0

plan = best_plan
if not completed:
    print(
        f"Search stopped after {search_iterations} iterations. "
        f"Could not find a conflict-free plan; best conflict count: {best_score}.",
        flush=True,
    )
else:
    print(
        f"Search completed after {search_iterations} iterations with zero conflicts.",
        flush=True,
    )

print("Seating Plan:")
for i in range(rows):
    print("  ".join(plan[i * columns:(i + 1) * columns]))