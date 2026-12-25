#!/usr/bin/env python3
"""Bug Sweep ledger: records proof and refuses verdicts the proof doesn't support.
Standard library only. Works on Windows, macOS and Linux. Data stays in .bug-sweep/."""
import argparse, hashlib, json, os, re, shutil, signal, subprocess, sys, time
from pathlib import Path

LENSES = ["gaps", "logic", "edges", "failures", "data", "security", "ux", "release"]
KINDS = ["build", "lint", "types", "test", "run"]
SEVS = ["critical", "high", "medium", "low"]
SKIP = {".git", ".bug-sweep", "node_modules", "__pycache__", ".pytest_cache", ".mypy_cache",
        ".ruff_cache", ".venv", "venv", ".dart_tool", ".godot", ".next", ".gradle",
        "build", "dist", "coverage", ".coverage"}
MAX_ROUNDS = 5
LOCAL = ".claude/settings.local.json"  # where the guard lives while a sweep runs
ROOT = Path.cwd()
FILE = ROOT / ".bug-sweep" / "ledger.json"


def die(msg):
    print("REFUSED: " + msg)
    sys.exit(2)


def load():
    if not FILE.exists():
        die("no ledger here. Run init from the project root.")
    return json.loads(FILE.read_text(encoding="utf-8"))


def save(d, keep_stop=False):
    if not keep_stop:  # any new work ends a pause and outdates a verdict
        d.pop("pause", None)
        d.pop("verdict", None)
    FILE.parent.mkdir(exist_ok=True)
    (FILE.parent / ".gitignore").write_text("*\n", encoding="utf-8")
    tmp = FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, indent=1), encoding="utf-8")
    os.replace(tmp, FILE)


def files():
    try:
        r = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"],
                           cwd=ROOT, capture_output=True)
        if r.returncode == 0:
            names = {os.fsdecode(n) for n in r.stdout.split(b"\0") if n}
            return sorted(n for n in names if n != LOCAL and not SKIP & set(Path(n).parts))
    except OSError:
        pass
    out = []
    for base, dirs, names in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in SKIP]
        out += [(Path(base) / n).relative_to(ROOT).as_posix() for n in names if n not in SKIP]
    return sorted(n for n in out if n != LOCAL)


def snapshot():
    return {n: hashlib.sha256((ROOT / n).read_bytes()).hexdigest() for n in files() if (ROOT / n).is_file()}


def tree(snap=None):
    """Fingerprint of the project, so old results can't vouch for new code."""
    h = hashlib.sha256()
    for n, x in (snapshot() if snap is None else snap).items():
        h.update(n.encode("utf-8", "surrogateescape") + b"\0" + x.encode())
    return h.hexdigest()


def filehash(name):
    p = ROOT / name
    if not p.is_file():
        die("test file not found: " + name)
    return hashlib.sha256(p.read_bytes()).hexdigest()


def stop(p):
    """Kill a command and everything it started, or a dev server outlives the sweep."""
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
    else:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            pass
    p.kill()


def run(cmd, timeout, fail_on=None):
    """Returns (exit code or None if it never ran properly, tail of output).
    fail_on: a pattern that means failure even when the exit code is 0."""
    shell = len(cmd) == 1 and " " in cmd[0]
    if not shell:
        found = shutil.which(cmd[0])
        if not found and not Path(cmd[0]).exists():
            return None, "command not found: " + cmd[0]
    try:
        p = subprocess.Popen(cmd[0] if shell else [found or cmd[0]] + cmd[1:], cwd=ROOT, shell=shell,
                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, start_new_session=os.name != "nt")
    except OSError as e:
        return None, str(e)
    try:
        out = p.communicate(timeout=timeout)[0]
    except subprocess.TimeoutExpired:
        stop(p)
        return None, "timed out after %ss" % timeout
    except KeyboardInterrupt:
        stop(p)
        raise
    text = out.decode("utf-8", "replace")
    code = None if shell and p.returncode in (126, 127, 9009) else p.returncode
    if fail_on and code == 0:
        hits = [x for x in text.splitlines() if re.search(fail_on, x)]
        if hits:
            return 1, text[-2000:] + "\nExit code was 0, but the output has %d line(s) matching %r:\n%s" % (
                len(hits), fail_on, "\n".join(hits[:10]))
    return code, text[-3000:]


def bug(d, i):
    for b in d["bugs"]:
        if b["id"].lower() == i.lower():
            return b
    die("no finding " + i)


def is_open(b):
    return b["state"] in ("suspected", "confirmed", "likely")


def needcmd(a):
    if not a.cmd:
        die("give the command after --")
    return a.cmd


def cur(d):
    return d["rounds"][-1]


def reopen(d):
    """New work after a CLEAN round needs a round of its own, or nobody reviews it."""
    r = cur(d)
    if r["result"] != "CLEAN":
        return
    if r["n"] >= MAX_ROUNDS:
        r["result"] = "LIMIT"
        return
    d["rounds"].append({"n": r["n"] + 1, "lenses": {}, "start": tree(), "result": None})
    print("Work after the clean round, so round %d is open. Review what changed, then all eight lenses." % (r["n"] + 1))


def init(a):
    if FILE.exists() and not a.restart:
        die("a ledger already exists. Use status to resume, or init --restart for a new sweep.")
    if FILE.exists():
        FILE.replace(FILE.with_name("ledger-%d.json" % time.time_ns()))
    save({"reqs": [], "checks": {}, "bugs": [],
          "rounds": [{"n": 1, "lenses": {}, "start": tree(), "result": None}]})
    print("Round 1 open. Add requirements with req, then run your checks.")


def req(a):
    d = load()
    i = "R%d" % (len(d["reqs"]) + 1)
    d["reqs"].append({"id": i, "text": a.text, "evidence": None, "tree": None})
    save(d)
    print(i)


def met(a):
    d = load()
    if not cur(d)["result"]:
        die("round %d is still open. Confirm requirements last, or a later change makes them stale." % cur(d)["n"])
    if len(a.evidence.strip()) < 12:
        die("say what was run and what was seen.")
    for r in d["reqs"]:
        if r["id"].lower() == a.id.lower():
            if a.cmd:
                code, tail = run(a.cmd, a.timeout)
                print(tail)
                if code != 0:
                    die("the command didn't pass, so %s isn't shown to work. Find out why before going on." % r["id"])
            r["evidence"], r["tree"] = a.evidence, tree()
            save(d)
            return print(r["id"], "met")
    die("no requirement " + a.id)


def check(a):
    d = load()
    if a.skip:
        d["checks"][a.kind] = {"skip": a.skip}
        save(d)
        return print(a.kind, "listed as not checked")
    cmd = needcmd(a)
    before = snapshot()
    code, tail = run(cmd, a.timeout, a.fail_on)
    after = snapshot()
    print(tail)
    changed = sorted(n for n in before.keys() | after.keys() if before.get(n) != after.get(n))
    if changed:
        print("Note: this command changed project files: %s. Restore them if they are only side effects, "
              "and never commit them by accident." % (", ".join(changed[:8]) + (" and more" if len(changed) > 8 else "")))
    # Several commands may share a kind: a named check never overwrites another.
    key = a.kind + (":" + a.name if a.name else "")
    d["checks"].pop(a.kind, None) if a.name and d["checks"].get(a.kind, {}).get("skip") else None
    d["checks"][key] = {"cmd": cmd, "code": code, "trees": [tree(before), tree(after)]}
    save(d)
    print("%s: %s" % (key, "PASS" if code == 0 else "DID NOT RUN" if code is None else "FAIL (exit %s)" % code))
    sys.exit(0 if code == 0 else 1)


def add(a):
    d = load()
    reopen(d)
    i = "B%d" % (len(d["bugs"]) + 1)
    d["bugs"].append({"id": i, "sev": a.sev, "title": a.title, "where": a.where, "trigger": a.trigger,
                      "expected": a.expected, "actual": a.actual, "state": "suspected",
                      "round": cur(d)["n"]})
    save(d)
    print(i, "suspected. Next: prove, likely, park or drop.")


def prove(a):
    d = load()
    b, cmd = bug(d, a.id), needcmd(a)
    if b["state"] == "fixed":
        die("%s is already fixed. If it came back, add it as a new finding." % b["id"])
    # Test files named in the command are guarded even if nobody asked for it.
    named = [w for w in " ".join(cmd).split() if (ROOT / w).is_file()
             and any(t in Path(w).name.lower() for t in ("test", "spec"))]
    th = {f: filehash(f) for f in a.test_file + named}
    if not th:
        print("Note: no test file is guarded. Pass --test-file so the fix can't change its own proof.")
    code, tail = run(cmd, a.timeout)
    print(tail)
    if code is None:
        die("the command never ran properly, so it proves nothing.")
    if code == 0:
        die("the command passed, so the bug isn't shown. Sharpen the test or drop the finding.")
    b.update(state="confirmed", cmd=cmd, tests=th, red=tree())
    save(d)
    print("%s confirmed. Check the output above fails because of the bug, not a typo." % b["id"])


def likely(a):
    d = load()
    b = bug(d, a.id)
    if b["state"] not in ("suspected", "likely"):
        die("%s is already %s. likely is only for a bug that can't be reproduced here." % (b["id"], b["state"]))
    b.update(state="likely", evidence=a.evidence)
    save(d)
    print(b["id"], "likely")


def park(a):
    """Low items and product decisions: recorded, reported, not treated as unproven bugs."""
    d = load()
    b = bug(d, a.id)
    if b["state"] == "fixed":
        die(b["id"] + " is already fixed.")
    if a.why_type == "low" and b["sev"] != "low":
        die("only low findings can be parked as low.")
    if a.why_type == "decision" and b["sev"] in ("critical", "high"):
        die("a %s finding can't be parked. Fix it, or leave it open and ask." % b["sev"])
    b.update(state="parked", kind=a.why_type, why=a.why)
    save(d)
    print("%s parked (%s)" % (b["id"], a.why_type))


def drop(a):
    d = load()
    b = bug(d, a.id)
    if b["state"] in ("confirmed", "fixed") and not a.disproved:
        die("%s was reproduced. Fix it, or pass --disproved if the test itself was wrong." % b["id"])
    b.update(state="dropped", why=a.why)
    save(d)
    print(b["id"], "dropped")


def fixed(a):
    d = load()
    b = bug(d, a.id)
    if b["state"] == "likely" and a.manual:
        if b["sev"] in ("critical", "high"):
            print("Note: a serious bug fixed without a test. It will be listed for a manual check.")
        b.update(state="fixed", manual=a.manual, green=tree())
        save(d)
        return print(b["id"], "fixed, not proven by a test")
    if b["state"] != "confirmed":
        die("%s has no failing proof. Run prove first, or likely then fixed --manual." % b["id"])
    if tree() == b["red"]:
        die("no project file changed since the bug was shown.")
    for f, h in b["tests"].items():
        if filehash(f) != h and not a.test_changed:
            die("%s changed since it failed. A fix must not edit its own proof. "
                "Restore it, or pass --test-changed with the reason." % f)
    code, tail = run(b["cmd"], a.timeout)
    print(tail)
    if code != 0:
        die("the proof still fails, so it isn't fixed.")
    b.update(state="fixed", green=tree(), test_changed=a.test_changed)
    save(d)
    print(b["id"], "fixed and proven")


def lens(a):
    d = load()
    reopen(d)
    if cur(d)["result"]:
        die("the sweep has ended: " + cur(d)["result"])
    text = (a.did or a.na).strip()
    if len(text) < 25:
        die("say what was read and traced, or why it doesn't apply.")
    for r in d["rounds"]:
        for name, x in r["lenses"].items():
            if (name != a.name or r is not cur(d)) and text.lower() == (x["did"] or "").strip().lower():
                die("that is the same record as %s in round %d. Say what this look covered." % (name, r["n"]))
    cur(d)["lenses"][a.name] = {"did": a.did, "na": a.na}
    save(d)
    left = [x for x in LENSES if x not in cur(d)["lenses"]]
    print("Round %d. Still to do: %s" % (cur(d)["n"], ", ".join(left) or "none, run round-end"))


def round_end(a):
    d = load()
    r = cur(d)
    if r["result"]:
        die("the sweep has ended: " + r["result"])
    left = [x for x in LENSES if x not in r["lenses"]]
    if left:
        die("lenses not done this round: " + ", ".join(left))
    sus = [b["id"] for b in d["bugs"] if b["state"] == "suspected"]
    if sus:
        die("unresolved suspicions: %s. Prove, mark likely, park or drop each." % ", ".join(sus))
    found = [b for b in d["bugs"] if b["round"] == r["n"] and b["sev"] != "low" and b["state"] not in ("dropped", "parked")]
    bad = [b for b in found if b["sev"] in ("critical", "high")]
    now = tree()
    r["end"] = now
    if not found and now == r["start"]:
        r["result"] = "CLEAN"
    elif r["n"] >= 4 and bad:
        r["result"] = "RETHINK"
    elif r["n"] >= MAX_ROUNDS:
        r["result"] = "LIMIT"
    if r["result"]:
        save(d)
        return print("Round %d: %s. Rerun every check, then verdict." % (r["n"], r["result"]))
    why = "%d finding(s) above low" % len(found) if found else "code changed during the round"
    d["rounds"].append({"n": r["n"] + 1, "lenses": {}, "start": now, "result": None})
    save(d)
    print("Round %d not clean: %s. Round %d open. Review your own changes first, then all eight lenses."
          % (r["n"], why, r["n"] + 1))


def judge(d):
    """Blocks stop release. Notes stop a plain READY."""
    now, block, note = tree(), [], []
    r = cur(d)
    if r["result"] != "CLEAN":
        block.append("no clean round yet (%s)" % (r["result"] or "round %d still open" % r["n"]))
    elif r["end"] != now:
        block.append("code changed after the clean round, so record a lens to open another")
    for b in d["bugs"]:
        if is_open(b):
            line = "%s open (%s): %s" % (b["id"], b["sev"], b["title"])
            (block if b["sev"] in ("critical", "high") else note).append(line)
        elif b["state"] == "parked":
            note.append("%s %s: %s" % (b["id"], "needs a decision" if b["kind"] == "decision" else "low", b["title"]))
        elif b["state"] == "fixed" and b.get("manual"):
            note.append("%s fixed but not proven by a test: %s" % (b["id"], b["manual"]))
        elif b["state"] == "fixed" and b.get("test_changed"):
            note.append("%s had its test changed: %s" % (b["id"], b["test_changed"]))
    kinds = {k.split(":")[0] for k in d["checks"]}
    for k, c in d["checks"].items():
        if "skip" in c:
            (block if k == "test" else note).append("%s not checked: %s" % (k, c["skip"]))
        elif c["code"] != 0:
            block.append("%s check is not passing" % k)
        elif now not in c["trees"]:
            block.append("%s result is older than the code, rerun it" % k)
    for k in KINDS:
        if k not in kinds:
            (block if k in ("test", "run") else note).append("%s never checked" % k)
    if not d["reqs"]:
        block.append("no requirements recorded")
    for q in d["reqs"]:
        if not q["evidence"]:
            block.append("%s not shown to work: %s" % (q["id"], q["text"]))
        elif q["tree"] != now:
            block.append("%s was confirmed on older code, confirm it again: %s" % (q["id"], q["text"]))
    return block, note


def verdict(a):
    d = load()
    block, note = judge(d)
    word = "NOT READY" if block else "READY WITH KNOWN ISSUES" if note else "READY"
    print("VERDICT: " + word)
    for t, items in (("Blocking", block), ("Known issues and gaps", note)):
        if items:
            print(t + ":")
            print("\n".join("  - " + x for x in items))
    if cur(d)["result"]:
        d["verdict"] = word
        if d.pop("guard", None):
            unhook()
            print("Guard off.")
        save(d, keep_stop=True)
    sys.exit(1 if block else 0)


def pause(a):
    """Lets a guarded session stop on purpose: a question, a missing device, a report-only run."""
    d = load()
    d["pause"] = a.why
    save(d, keep_stop=True)
    print("Paused. Tell the person why. Any new ledger work ends the pause.")


def settings():
    p = ROOT / LOCAL
    if not p.exists():
        return {}
    try:
        s = json.loads(p.read_text(encoding="utf-8-sig") or "{}")
        if isinstance(s, dict) and isinstance(s.get("hooks", {}), dict) and isinstance(s.get("hooks", {}).get("Stop", []), list):
            return s
    except ValueError:
        pass
    die("%s isn't valid, so it was left alone. The sweep works without the guard." % LOCAL)


def ours(group):
    return any("ledger.py" in str(h.get("args", "")) and "guard" in str(h.get("args", ""))
               for h in (group.get("hooks") or [] if isinstance(group, dict) else []) if isinstance(h, dict))


def write_settings(s, made):
    p = ROOT / LOCAL
    if not s and made.get("file"):
        p.unlink(missing_ok=True)
        if made.get("dir"):
            try:
                p.parent.rmdir()
            except OSError:
                pass
        return
    p.parent.mkdir(exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(s, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, p)


def unhook():
    s, note = settings(), FILE.parent / "guard.json"
    made = json.loads(note.read_text(encoding="utf-8")) if note.exists() else {}
    if "hooks" in s and "Stop" in s["hooks"]:
        s["hooks"]["Stop"] = [g for g in s["hooks"]["Stop"] if not ours(g)]
        if not s["hooks"]["Stop"]:
            del s["hooks"]["Stop"]
        if not s["hooks"]:
            del s["hooks"]
        write_settings(s, made)
    note.unlink(missing_ok=True)


def hide():
    """Keep the local settings file out of git without editing the project's .gitignore."""
    try:
        q = dict(cwd=ROOT, capture_output=True, text=True)
        if subprocess.run(["git", "check-ignore", "-q", LOCAL], **q).returncode == 1:
            r = subprocess.run(["git", "rev-parse", "--git-path", "info/exclude"], **q)
            if r.returncode == 0:
                p = ROOT / r.stdout.strip()
                p.parent.mkdir(parents=True, exist_ok=True)
                old = p.read_text(encoding="utf-8") if p.exists() else ""
                p.write_text(old + ("" if not old or old.endswith("\n") else "\n") + LOCAL + "\n", encoding="utf-8")
    except OSError:
        pass


def guard(a):
    if a.mode == "check":
        try:
            return guard_check(a)
        except (Exception, SystemExit):
            return  # a broken guard must never trap a session
    d = load()
    if a.mode == "off":
        unhook()
        d.pop("guard", None)
        save(d, keep_stop=True)
        return print("Guard off.")
    s, p = settings(), ROOT / LOCAL
    note = FILE.parent / "guard.json"
    if not note.exists():
        note.write_text(json.dumps({"file": not p.exists(), "dir": not p.parent.exists()}), encoding="utf-8")
    group = s.setdefault("hooks", {}).setdefault("Stop", [])
    group[:] = [g for g in group if not ours(g)]
    # args form: started directly, no shell, so spaces in Windows paths are safe.
    group.append({"hooks": [{"type": "command", "command": sys.executable, "timeout": 20,
                             "args": [str(Path(__file__).resolve()), "guard", "check", "--root", str(ROOT)]}]})
    write_settings(s, {})
    hide()
    d["guard"] = {"session": os.environ.get("CLAUDE_CODE_SESSION_ID")}
    save(d, keep_stop=True)
    print("Guard on: stopping before a final verdict sends the work back. verdict, pause or guard off releases it.")


def guard_check(a):
    """Stop hook. Prints a block decision, or nothing to let the session stop."""
    global ROOT, FILE
    ROOT = Path(a.root)
    FILE = ROOT / ".bug-sweep" / "ledger.json"
    said = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    if not FILE.exists():
        return
    d = json.loads(FILE.read_text(encoding="utf-8"))
    mine = d.get("guard")
    if not mine or d.get("pause") or d.get("verdict"):
        return
    if mine.get("session") and said.get("session_id") != mine["session"]:
        return
    if any(x.get("status") in (None, "running", "pending") for x in said.get("background_tasks") or []):
        return
    mark, seen = FILE.parent / "guard-last", hashlib.sha256(FILE.read_bytes()).hexdigest()
    if said.get("stop_hook_active") and mark.exists() and mark.read_text() == seen:
        return  # sent back once and nothing moved: let it stop rather than loop
    mark.write_text(seen)
    r = cur(d)
    left = [x for x in LENSES if x not in r["lenses"]]
    waiting = [b["id"] for b in d["bugs"] if is_open(b)]
    if r["result"]:
        todo = "The rounds are over (%s). Rerun the checks, confirm each requirement, run verdict, then report." % r["result"]
    else:
        todo = "Round %d is open. Lenses left: %s. Open findings: %s." % (
            r["n"], ", ".join(left) or "none, run round-end", ", ".join(waiting) or "none")
    print(json.dumps({"decision": "block", "reason": "The bug sweep isn't finished. " + todo +
                      " If you need the person, or they asked for something else or to stop, run pause --why first."}))


def status(a):
    d = load()
    r = cur(d)
    if d.get("pause"):
        print("Paused:", d["pause"])
    print("Round %d %s" % (r["n"], r["result"] or "open"))
    print("Lenses left:", ", ".join(x for x in LENSES if x not in r["lenses"]) or "none")
    for q in d["reqs"]:
        print("%s [%s] %s" % (q["id"], "met" if q["evidence"] else "open", q["text"]))
    for b in d["bugs"]:
        print("%s [%s, %s, round %d] %s (%s)" % (b["id"], b["state"], b["sev"], b["round"], b["title"], b["where"]))
    for k, c in d["checks"].items():
        print("check %s: %s" % (k, "not checked" if "skip" in c else "pass" if c["code"] == 0 else "not passing"))


def main():
    for x in (sys.stdout, sys.stderr):  # a Windows console can't print every character
        if hasattr(x, "reconfigure"):
            x.reconfigure(errors="replace")
    p = argparse.ArgumentParser(description=__doc__)
    s = p.add_subparsers(dest="c", required=True)

    def sub(name, fn, *args):
        q = s.add_parser(name)
        q.set_defaults(fn=fn)
        for names, kw in args:
            q.add_argument(*names, **kw)
        return q

    R = dict(required=True)
    to = (["--timeout"], dict(type=int, default=900))
    sub("init", init, (["--restart"], dict(action="store_true")))
    sub("req", req, (["text"], {}))
    sub("met", met, (["id"], {}), (["--evidence"], R), to)
    sub("check", check, (["kind"], dict(choices=KINDS)), (["--name"], {}), (["--skip"], dict(metavar="WHY")),
        (["--fail-on"], dict(metavar="PATTERN")), to)
    sub("add", add, (["--sev"], dict(required=True, choices=SEVS)), (["--title"], R), (["--where"], R),
        (["--trigger"], R), (["--expected"], R), (["--actual"], R))
    sub("prove", prove, (["id"], {}), (["--test-file"], dict(action="append", default=[])), to)
    sub("likely", likely, (["id"], {}), (["--evidence"], R))
    sub("park", park, (["id"], {}), (["--as"], dict(dest="why_type", required=True, choices=["low", "decision"])), (["--why"], R))
    sub("drop", drop, (["id"], {}), (["--why"], R), (["--disproved"], dict(action="store_true")))
    sub("fixed", fixed, (["id"], {}), (["--manual"], dict(metavar="CHECK")),
        (["--test-changed"], dict(metavar="WHY")), to)
    l = sub("lens", lens, (["name"], dict(choices=LENSES)))
    g = l.add_mutually_exclusive_group(required=True)
    g.add_argument("--did")
    g.add_argument("--na")
    sub("round-end", round_end)
    sub("verdict", verdict)
    sub("status", status)
    sub("pause", pause, (["--why"], R))
    sub("guard", guard, (["mode"], dict(choices=["on", "off", "check"])), (["--root"], {}))
    # Split at the first "--" ourselves, so flags inside the command are never read as ours.
    argv, tail = sys.argv[1:], []
    if "--" in argv:
        i = argv.index("--")
        argv, tail = argv[:i], argv[i + 1:]
    a = p.parse_args(argv)
    a.cmd = tail
    a.fn(a)


if __name__ == "__main__":
    main()
