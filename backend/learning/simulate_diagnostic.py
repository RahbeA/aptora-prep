"""
Simulate students taking ACT-DX1 and check the scorer against their "true" scores.

    python manage.py shell -c "import learning.simulate_diagnostic as s; s.main()"

The fake students follow the same model the scorer assumes, so this checks that
the engine is internally consistent (routing, ranges, category flags). It does not
prove the model matches real students; only real diagnostic + full-test data can.
"""

import argparse
import random
import statistics

import learning.act_diagnostic_scoring as ds
from learning.act_diagnostic_scoring import Diagnostic


def simulate(dx, rng, include_science=False):
    g = rng.gauss(0, 1)
    theta = {s: 0.8 * g + 0.6 * rng.gauss(0, 1) for s in ("english", "math", "reading", "science")}
    delta = {(s, c): rng.gauss(0, 0.5) for s, cats in dx.dx["categories"].items() for c in cats}

    responses, done = [], []
    while True:
        mid = dx.next_module(done, responses, include_science)
        if mid is None:
            break
        m = dx.modules[mid]
        for it in m["items"]:
            sec, cat = m["section"], ds.category_of(it["skill"])
            p = ds.p_correct(theta[sec] + delta[(sec, cat)], it["difficulty"])
            if rng.random() < p:
                choice, guessed = it["answer"], rng.random() < 0.1
            else:
                choice, guessed = rng.choice([i for i in range(4) if i != it["answer"]]), rng.random() < 0.4
            responses.append({"item": it["id"], "choice": choice, "guessed": guessed,
                              "time_ms": int(rng.uniform(0.5, 1.3) * m["target_seconds_per_item"] * 1000)})
        done.append(mid)

    true_scale = {}
    for s in ds.COMPOSITE_SECTIONS:
        ref = dx.ref[s]
        raw = sum(ds.p_correct(theta[s] + delta[(s, c)], lvl) for c, lvl in ref["items"])
        true_scale[s] = ref["table"][ds.round_half_up(raw)]
    true_comp = ds.round_half_up(sum(true_scale.values()) / 3)
    return responses, true_comp, theta, delta


def run(students=2000, seed=7):
    dx = Diagnostic.from_db()
    problems = dx.validate()
    print("validation:", "clean" if not problems else problems)
    rng = random.Random(seed)
    errors, inside, widths, hard = [], 0, [], 0
    flagged = flagged_right = 0
    for _ in range(students):
        responses, true_comp, theta, delta = simulate(dx, rng)
        out = dx.score(responses)
        c = out["composite"]
        errors.append(abs(c["estimate"] - true_comp))
        inside += c["range"][0] <= true_comp <= c["range"][1]
        widths.append(c["range"][1] - c["range"][0])
        hard += out["route"].get("M2H") == "hard"
        for cat in out["categories"]:
            if cat["status"] == "focus":
                flagged += 1
                flagged_right += delta[(cat["section"], cat["category"])] < 0
    n = students
    mae = statistics.mean(errors)
    within2 = sum(e <= 2 for e in errors) / n
    print(f"students: {n}")
    print(f"composite: mean abs error {mae:.2f}, "
          f"within 2 points {within2:.0%}")
    print(f"80% range: contains true score {inside / n:.0%}, median width {statistics.median(widths)} points")
    print(f"routed to hard math: {hard / n:.0%}")
    print(f"'focus' flags that point at a truly below-average category: {flagged_right / max(flagged, 1):.0%}")
    return {"mae": mae, "within2": within2}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--students", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=7)
    a, _ = ap.parse_known_args()
    run(students=a.students, seed=a.seed)


if __name__ == "__main__":
    main()
