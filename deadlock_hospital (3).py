"""
Deadlock Module - Smart Hospital OS Simulator

Convention: LOWER number = HIGHER priority (1 = Emergency).

Input : list of dicts -> {"id": "B1", "arrival": 0, "burst": 5, "priority": 2,
                          "first": "ICU_Bed", "second": "Ventilator"}
Output: dict per method -> {"gantt": [(id, start, end)], "results": [...], "avg_wt": x, "avg_tat": y}

Solves the same B1/B2 case with 4 methods from the Deadlocks lecture,
compares them, and explains which one is best for these inputs.
Time is simulated, so every run is repeatable.
"""
import os

os.system("")  # turns on colors in the Windows terminal
USE_COLOR = True  # set to False if you see codes like [92m


# App palette as "R;G;B". White/normal text keeps the screen's own color.
GREEN = "1;127;112"    # #017F70
PINK = "227;62;136"    # #E33E88
RED = "220;38;38"      # only for wrong input / not a deadlock


# ---------- Reused from the Priority Scheduling Module ----------

def _effective_priority(p, time, aging_interval):
    """Aging: every `aging_interval` time units of waiting raises priority by 1 (min 1)."""
    if not aging_interval:
        return p["priority"]
    waited = max(0, time - p["arrival"])
    return max(1, p["priority"] - waited // aging_interval)


def _pick(ready, time, aging_interval):
    # Ties: higher priority -> earlier arrival -> shorter burst -> id
    return min(ready, key=lambda x: (_effective_priority(x, time, aging_interval),
                                     x["arrival"], x["burst"], str(x["id"])))


def _merge_gantt(slots):
    merged = []
    for pid, s, e in slots:
        if merged and merged[-1][0] == pid and merged[-1][2] == s:
            merged[-1] = (pid, merged[-1][1], e)
        else:
            merged.append((pid, s, e))
    return merged


def _metrics(patients, completion):
    results = []
    for p in sorted(patients, key=lambda x: x["arrival"]):
        ct = completion[p["id"]]
        tat = ct - p["arrival"]
        results.append({"id": p["id"], "arrival": p["arrival"], "burst": p["burst"],
                        "priority": p["priority"], "completion": ct,
                        "turnaround": tat, "waiting": tat - p["burst"]})
    n = len(results)
    return results, sum(r["waiting"] for r in results) / n, sum(r["turnaround"] for r in results) / n


# ---------- Pretty printing ----------

def color(text, code):
    return f"\033[38;2;{code}m{text}\033[0m" if USE_COLOR and code else text


def banner(title, code=GREEN):
    line = "═" * 66
    print(color(f"\n╔{line}╗\n║{title.center(66)}║\n╚{line}╝", code))


def log(time, text, code=None):
    print(f"  t={time:<3} " + color(text, code))


def draw_gantt(gantt):
    print("\n  Treatment timeline (one block = 1 time unit)")
    for pid, s, e in gantt:
        print(f"  {pid:<6}|{' ' * s}" + color("█" * (e - s), GREEN) + f"  [{s}-{e}]")


# ---------- Lecture algorithms ----------

def detect_deadlock(graph):
    """Depth-first search. Returns the nodes in a cycle, or [] if there is none."""
    def visit(node, path):
        if node in path:
            return path[path.index(node):]
        for other in graph.get(node, []):
            cycle = visit(other, path + [node])
            if cycle:
                return cycle
        return []

    for node in graph:
        cycle = visit(node, [])
        if cycle:
            return cycle
    return []


def finish_order(available, allocation, demand):
    """Work/Finish loop. demand = Need (safety) or Request (detection)."""
    work, order = set(available), []
    while True:
        pid = next((i for i in allocation if i not in order and demand[i] <= work), None)
        if pid is None:
            return order
        work |= allocation[pid]
        order.append(pid)


# ---------- The four solutions ----------

# (key, title, cost rank: 1 = cheapest to run)
METHODS = [("prevention", "Prevention (Lock Ordering)", 1),
           ("rag", "Avoidance (Allocation Graph)", 2),
           ("banker", "Avoidance (Banker's Algorithm)", 3),
           ("detection", "Detection + Recovery", 4)]


def solve(method, patients, aging_interval=None):
    a, b = sorted(patients, key=lambda p: (p["arrival"], p["priority"], p["burst"], p["id"]))
    time = b["arrival"]
    want = {p["id"]: [p["first"], p["second"]] for p in patients}
    if method == "prevention":      # everyone requests in one global order
        for name in want[a["id"]] + want[b["id"]]:
            if name not in RESOURCES:  # names passed in by the GUI / Integration
                RESOURCES.append(name)
        for pid in want:
            want[pid].sort(key=RESOURCES.index)
        log(0, "Rule: request resources in list order " + " < ".join(want[a["id"]]))

    resources = set(want[a["id"]])
    held = {a["id"]: {want[a["id"]][0]}, b["id"]: set()}
    log(a["arrival"], f"{a['id']} gets {want[a['id']][0]}", GREEN)
    ask = want[b["id"]][0]
    winner = a

    if method == "prevention":
        log(time, f"{b['id']} must ask for {ask} first, it is busy -> waits", PINK)
    elif method == "rag":
        # assignment edge: resource -> holder, claim edge: process -> resource
        graph = {want[a["id"]][0]: [a["id"]], ask: [b["id"]],
                 a["id"]: [want[a["id"]][1]], b["id"]: [want[b["id"]][1]]}
        cycle = detect_deadlock(graph)
        log(time, f"{b['id']} asks for {ask}. Granting makes a cycle:", PINK)
        log(time, "  " + " -> ".join(cycle + cycle[:1]))
        log(time, "DENIED, so no cycle can form", PINK)
    elif method == "banker":
        trial = {a["id"]: held[a["id"]], b["id"]: {ask}}
        need = {pid: resources - trial[pid] for pid in trial}
        free = resources - trial[a["id"]] - trial[b["id"]]
        for pid in trial:
            log(time, f"  {pid}: Allocation={sorted(trial[pid])} Need={sorted(need[pid])}")
        order = finish_order(free, trial, need)
        log(time, f"Pretend-grant {ask} to {b['id']}: Available={sorted(free)}, "
                  f"safe order={order or 'NONE'}")
        log(time, "UNSAFE, so the request must wait", PINK)
    else:
        held[b["id"]] = {ask}
        log(b["arrival"], f"{b['id']} gets {ask}", GREEN)
        request = {pid: {want[pid][1]} for pid in want}
        for pid in want:
            log(time, f"{pid} requests {want[pid][1]} -> BLOCKED", PINK)
        graph = {a["id"]: [b["id"]], b["id"]: [a["id"]]}
        cycle = detect_deadlock(graph)
        stuck = [i for i in held if i not in finish_order(set(), held, request)]
        log(time, "DEADLOCK! Wait-for cycle: " + " -> ".join(cycle + cycle[:1]), PINK)
        log(time, f"Detection algorithm agrees: Finish=false for {', '.join(stuck)}", PINK)
        winner = _pick(patients, time, aging_interval)
        victim = b if winner["id"] == a["id"] else a
        log(time, f"Recovery: preempt {victim['id']}, it releases "
                  f"{', '.join(held[victim['id']])}", PINK)
        held[victim["id"]] = set()

    other = b if winner["id"] == a["id"] else a
    slots, completion = [], {}
    for p in (winner, other):
        pid = p["id"]
        log(time, f"{pid} has {' + '.join(want[pid])} -> treating", GREEN)
        slots.append((pid, time, time + p["burst"]))
        time += p["burst"]
        completion[pid] = time
        log(time, f"{pid} finishes and releases both")
    results, avg_wt, avg_tat = _metrics(patients, completion)
    return {"gantt": _merge_gantt(slots), "results": results, "avg_wt": avg_wt, "avg_tat": avg_tat}


def choose_best(patients, outputs, aging_interval=None):
    """Rank by: urgent patient's wait, then average wait, then cost."""
    start = max(p["arrival"] for p in patients)
    urgent = _pick(patients, start, aging_interval)["id"]
    scores = {}
    for key, _, cost in METHODS:
        wait = next(r["waiting"] for r in outputs[key]["results"] if r["id"] == urgent)
        scores[key] = (wait, outputs[key]["avg_wt"], cost)
    return min(scores, key=scores.get), urgent, scores


def run_deadlock(patients, aging_interval=None):
    """Single entry point for the GUI / Integration (two processes)."""
    outputs = {}
    for number, (key, title, _) in enumerate(METHODS, 1):
        banner(f"SOLUTION {number}: {title}")
        outputs[key] = solve(key, patients, aging_interval)
        draw_gantt(outputs[key]["gantt"])
        print(f"\n  {'ID':<6}{'AT':<5}{'BT':<5}{'PR':<5}{'CT':<5}{'TAT':<6}{'WT':<5}")
        for r in outputs[key]["results"]:
            print(f"  {r['id']:<6}{r['arrival']:<5}{r['burst']:<5}{r['priority']:<5}"
                  f"{r['completion']:<5}{r['turnaround']:<6}{r['waiting']:<5}")
        print(f"  Final state: all resources free, no deadlock")

    best, urgent, scores = choose_best(patients, outputs, aging_interval)
    banner("COMPARISON", PINK)
    print(f"  {'Method':<34}{urgent + ' wait':<12}{'Avg WT':<9}{'Avg TAT':<8}")
    print("  " + "─" * 62)
    for key, title, _ in METHODS:
        row = (f"  {title:<34}{scores[key][0]:<12}{scores[key][1]:<9.2f}"
               f"{outputs[key]['avg_tat']:<8.2f}")
        print(color(row + " ★", PINK) if key == best else row)

    title = next(t for k, t, _ in METHODS if k == best)
    banner(f"BEST ANSWER: {title}", PINK)
    wait, avg, _ = scores[best]
    worst_wait = max(s[0] for s in scores.values())
    worst_avg = max(s[1] for s in scores.values())
    if wait < worst_wait:
        print(f"  Why: the most urgent patient, {urgent}, waits {wait} instead of {worst_wait}.")
        print(f"  Average waiting is {avg:.2f} (the worst method gives {worst_avg:.2f}).")
    elif avg < worst_avg:
        print(f"  Why: lowest average waiting, {avg:.2f} instead of {worst_avg:.2f}.")
    else:
        print("  Why: all four give the same waiting times for these inputs,")
        print("  so the cheapest one wins: it needs no checks and no rollback.")
    if best == "detection":
        print("  Note: preemption is safe here only because the victim had not")
        print("  started treatment. Never pull equipment from a patient mid-procedure.")
    print("  Banker's is made for multiple instances; with one of each resource")
    print("  it reaches the same decision as the allocation graph, with more work.")
    return outputs


# ---------- User input ----------

def read_int(prompt, default, minimum):
    while True:
        text = input(f"{prompt} [{default}]: ").strip()
        if not text:
            return default
        if text.isdecimal() and int(text) >= minimum:
            return int(text)
        print(color(f"  Enter a whole number >= {minimum}.", RED))


def read_text(prompt, default):
    return input(f"{prompt} [{default}]: ").strip() or default


# Default list only: you can type any resources when the program starts
RESOURCES = ["ICU_BED", "VENTILATOR", "OPERATING_ROOM", "DOCTOR", "MRI_SCANNER", "BLOOD_BANK"]


def read_resource_list():
    print("\nHospital resources: " + ", ".join(RESOURCES))
    while True:
        text = input("Type your own list, separated by commas (Enter = keep): ").strip()
        if not text:
            break
        names = ["_".join(part.replace("_", " ").split()).upper() for part in text.split(",")]
        names = list(dict.fromkeys(name for name in names if name))  # no repeats
        if len(names) >= 2:
            RESOURCES[:] = names
            break
        print(color("  Enter at least 2 different resources.", RED))
    for number, name in enumerate(RESOURCES, 1):
        print(f"  {number} = {name}")


def read_resource(prompt, default):
    # Choosing by number means a typo cannot create a different resource
    while True:
        number = read_int(f"{prompt} (1-{len(RESOURCES)})", RESOURCES.index(default) + 1, 1)
        if number <= len(RESOURCES):
            return RESOURCES[number - 1]
        print(color(f"  Choose a number from 1 to {len(RESOURCES)}.", RED))


def read_patient(default_id, default_priority, default_first, default_second, taken_id=None):
    print(f"\n--- Details for process {default_id} ---")
    pid = read_text("  ID", default_id)
    while pid == taken_id:
        print(color("  IDs must be different.", RED))
        pid = input("  ID: ").strip() or default_id
    return {"id": pid,
            "arrival": read_int("  Arrival time", 0, 0),
            "burst": read_int("  Burst (hold time)", 4, 1),
            "priority": read_int("  Priority (1 = Emergency)", default_priority, 1),
            "first": read_resource("  Resource it holds first", default_first),
            "second": read_resource("  Resource it requests next", default_second)}


def explain_no_deadlock(b1, b2):
    """B2 did not reverse B1's order: say why there is no circular wait."""
    shared = {b1["first"], b1["second"]} & {b2["first"], b2["second"]}
    banner("THIS IS NOT A DEADLOCK", RED)
    if not shared:
        print(color("  Why: the two processes share no resource, so neither one waits.", RED))
        print(color("  Try: no deadlock algorithm is needed, both can run at the same time.", RED))
    else:
        if len(shared) == 2:
            print(color("  Why: both ask in the SAME order, so one simply waits for the other.", RED))
        else:
            print(color(f"  Why: only {shared.pop()} is shared, so a circle cannot form.", RED))
        print(color("  Try a different algorithm: Priority Scheduling (your scheduler module)", RED))
        print(color("  can decide who goes first.", RED))
    print(color(f"  For a deadlock: {b2['id']} must hold what {b1['id']} requests next,", RED))
    print(color(f"  and request what {b1['id']} holds first.", RED))


def get_patients():
    print("Press Enter to accept the value in [brackets].")
    print("For a deadlock, B2 must request B1's two resources in REVERSE order.")
    read_resource_list()
    while True:
        b1 = read_patient("B1", 1, RESOURCES[0], RESOURCES[1])
        if b1["first"] != b1["second"]:
            break
        print(color("The two resources must be different. Try again.", RED))
    while True:
        b2 = read_patient("B2", 2, b1["second"], b1["first"], taken_id=b1["id"])
        if b2["first"] == b2["second"]:
            print(color("The two resources must be different. Try again.", RED))
            continue
        if (b2["first"], b2["second"]) == (b1["second"], b1["first"]):
            return [b1, b2]
        explain_no_deadlock(b1, b2)
        if input("\nPress Enter to re-enter B2, or type q to quit: ").strip().lower() == "q":
            return None


def run_tests():
    b1 = {"id": "B1", "arrival": 0, "burst": 6, "priority": 3,
          "first": "OPERATING_ROOM", "second": "VENTILATOR"}
    b2 = {"id": "B2", "arrival": 2, "burst": 3, "priority": 1,
          "first": "VENTILATOR", "second": "OPERATING_ROOM"}
    outputs = run_deadlock([b1, b2])
    assert choose_best([b1, b2], outputs)[0] == "detection"
    assert outputs["rag"]["avg_wt"] == 4 and outputs["detection"]["avg_wt"] == 2.5

    # Urgent patient arrives first -> all methods tie, cheapest wins
    same = [dict(b1, priority=1), dict(b2, priority=2)]
    assert choose_best(same, run_deadlock(same))[0] == "prevention"
    print("All tests passed")


if __name__ == "__main__":
    patients = get_patients()
    if patients:
        run_deadlock(patients)
