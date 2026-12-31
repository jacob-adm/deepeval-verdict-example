"""Made-up pass/fail scores with a known winner. Standard library only, so every tool's own
environment builds exactly the same scores from the same seed."""
import random

QUESTIONS, REPEATS = 50, 6

def question(rng):
    """Chance that the original answers this question right. Shaped like step 2's practice runs: many
    questions always right, a few never, the rest in between. About 70% on average."""
    u = rng.random()
    return 1.0 if u < 0.40 else 0.0 if u < 0.45 else rng.uniform(0.1, 0.95)

def lift(p, share):
    return p + share * (1 - p)

def scores(seed, versions, gain=0.0, drift=0.0, n=QUESTIONS, repeats=REPEATS):
    """[original, change 1, ...]; each is a list of repeats, each repeat a list of 0/1 per question.
    Only change 1 is better, by GAIN on average, and it helps two questions in three. DRIFT moves
    every uncertain question of one repeat together, as when a judge is stricter for a whole run."""
    rng = random.Random(f"{seed}/{versions}/{gain}/{drift}/{n}/{repeats}")
    base = [question(rng) for _ in range(n)]
    share = gain / (0.31125 * 2 / 3)  # 0.31125 is the average room left above the original
    better = [lift(p, share) if rng.random() < 2 / 3 else p for p in base]
    out = []
    for v in range(versions + 1):
        chance, runs = (better if v == 1 and gain else base), []
        for _ in range(repeats):
            shift = rng.gauss(0, drift) if drift else 0.0
            runs.append([int(rng.random() < (p if p in (0.0, 1.0) else p + shift)) for p in chance])
        out.append(runs)
    return out

def average(runs):
    """Each question's average over the repeats."""
    return [sum(q) / len(q) for q in zip(*runs)]
