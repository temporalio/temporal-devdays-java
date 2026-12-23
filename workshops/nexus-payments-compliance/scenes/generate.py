#!/usr/bin/env python3
# ABOUTME: Generates the Track's Predict scenes: animated SVGs (SMIL, no script, so
# they play inside an <img> in an assignment) in assets/. Each Challenge has a
# "-predict" scene shown with the question and a "-reveal" scene that plays out what
# really happens. Re-run after editing: python3 scenes/generate.py
import html
import os
import re

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "instruqt", "assets")
W, H = 760, 300
T = 9  # seconds per loop; every animation shares it so the scene stays in step

C = dict(bg="#f4f5f9", surface="#ffffff", line="#d9dbe6", ink="#141414", muted="#5b5d6e",
         accent="#444ce7", soft="#e7e8fd", ok="#0d8a5c", oksoft="#daf5e9", now="#b86b00",
         nowsoft="#fdf0d6", bad="#c2362c", badsoft="#fbe2df", pay="#2f6fde", comp="#8a3ffc", code="#111114")
FONT = "font-family='Instrument Sans, system-ui, -apple-system, Segoe UI, sans-serif'"
MONO = "font-family='JetBrains Mono, ui-monospace, Menlo, monospace'"


def kt(*ts):
    """keyTimes from seconds."""
    return ";".join(f"{t / T:.4f}" for t in ts)


def anim(attr, values, times, mode="linear"):
    return (f"<animate attributeName='{attr}' values='{';'.join(map(str, values))}' keyTimes='{kt(*times)}' "
            f"dur='{T}s' repeatCount='indefinite' calcMode='{mode}'/>")


def move(points, times):
    vals = ";".join(f"{x},{y}" for x, y in points)
    return (f"<animateTransform attributeName='transform' type='translate' values='{vals}' keyTimes='{kt(*times)}' "
            f"dur='{T}s' repeatCount='indefinite' calcMode='spline' "
            f"keySplines='{';'.join(['.4 0 .2 1'] * (len(points) - 1))}'/>")


def text(x, y, s, size=13, color=C["ink"], weight=500, anchor="start", mono=False, extra=""):
    return (f"<text x='{x}' y='{y}' font-size='{size}' fill='{color}' font-weight='{weight}' text-anchor='{anchor}' "
            f"{MONO if mono else FONT} {extra}>{s}</text>")


def namespace(x, y, w, h, name, color):
    return (f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='14' fill='{C['surface']}' stroke='{color}' "
            f"stroke-width='1.5' stroke-dasharray='6 5'/>"
            f"<rect x='{x + 14}' y='{y - 11}' width='{len(name) * 7.4 + 18}' height='22' rx='11' fill='{color}'/>"
            + text(x + 23, y + 4.5, name, 12, "#fff", 600, mono=True))


def box(x, y, w, h, label, sub=None, color=C["ink"], fill=C["surface"], extra=""):
    s = f"<g {extra}><rect x='{x}' y='{y}' width='{w}' height='{h}' rx='10' fill='{fill}' stroke='{color}' stroke-width='1.5'/>"
    s += text(x + w / 2, y + (h / 2 + 4 if sub is None else h / 2 - 2), label, 13, color, 600, "middle")
    if sub:
        s += text(x + w / 2, y + h / 2 + 14, sub, 11, C["muted"], 500, "middle", mono=True)
    return s + "</g>"


def worker(x, y, label, alive_times=None, w=150):
    """A Worker chip. alive_times: list of (t, alive) switch points; None = always up."""
    s = f"<g><rect x='{x}' y='{y}' width='{w}' height='30' rx='15' fill='{C['oksoft']}'>"
    if alive_times:
        vals, ts = zip(*[(C["oksoft"] if a else C["badsoft"], t) for t, a in alive_times])
        s += anim("fill", vals, ts, "discrete")
    s += "</rect>"
    s += f"<circle cx='{x + 16}' cy='{y + 15}' r='4.5' fill='{C['ok']}'>"
    if alive_times:
        vals, ts = zip(*[(C["ok"] if a else C["bad"], t) for t, a in alive_times])
        s += anim("fill", vals, ts, "discrete")
    s += "</circle>"
    s += text(x + 28, y + 19.5, label, 12.5, C["ink"], 600)
    if alive_times:
        vals, ts = zip(*[("0" if a else "1", t) for t, a in alive_times])
        s += (f"<g opacity='0'>{anim('opacity', vals, ts, 'discrete')}"
              f"<line x1='{x + w + 6}' y1='{y + 9}' x2='{x + w + 18}' y2='{y + 21}' stroke='{C['bad']}' stroke-width='2.5' stroke-linecap='round'/>"
              f"<line x1='{x + w + 18}' y1='{y + 9}' x2='{x + w + 6}' y2='{y + 21}' stroke='{C['bad']}' stroke-width='2.5' stroke-linecap='round'/></g>")
    return s + "</g>"


DOTS = set()  # the payments drawn in the scene being built; svg() keys them, then clears it


def dot(label, points, times, color=C["pay"], fade=None):
    DOTS.add(label)
    s = f"<g>{move(points, times)}"
    if fade:
        s += anim("opacity", fade[0], fade[1])
    s += (f"<circle r='13' fill='{color}'/>" + text(0, 4.5, label, 11, "#fff", 700, "middle"))
    return s + "</g>"


def caption(lines, times=None):
    """Captions along the bottom. lines: list of (text, t_from, t_to); None times = always."""
    s = ""
    for i, (msg, a, b) in enumerate(lines):
        s += f"<g opacity='{0 if a is not None else 1}'>"
        if a is not None:
            s += anim("opacity", [0, 0, 1, 1, 0, 0], [0, max(0, a - .01), a + .25, b - .25, b, T])
        s += text(W / 2, H - 16, msg, 14, C["ink"], 600, "middle") + "</g>"
    return s


def dot_key(meaning=None):
    """Says what the lettered dots are: one line under the Namespaces, naming only this scene's payments.
    meaning replaces the default wording, for scenes where a dot is a call rather than a payment."""
    if not DOTS:
        return ""
    labels = sorted(DOTS)
    s, x, y = "", 34, 252
    for lbl in labels:
        s += f"<circle cx='{x + 9}' cy='{y}' r='9' fill='{C['pay']}'/>" + text(x + 9, y + 3.5, lbl, 9.5, "#fff", 700, "middle")
        x += 22
    names = [f"TXN-{l}" for l in labels]
    which = names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]
    noun = "a payment" if len(names) == 1 else "payments"
    each = "a" if len(names) == 1 else "each a"
    return s + text(x + 4, y + 4.5, "= " + (meaning or f"{noun} {which}, {each} PaymentProcessing Workflow"), 12, C["muted"], 500)


def svg(name, body, title, key=None):
    body += dot_key(key)
    DOTS.clear()
    doc = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' width='{W}' height='{H}' role='img' aria-label='{html.escape(title)}'>"
           f"<title>{html.escape(title)}</title><rect width='{W}' height='{H}' rx='16' fill='{C['bg']}'/>{body}</svg>")
    with open(os.path.join(OUT, name + ".svg"), "w") as f:
        f.write(doc + "\n")


def check(x, y, t_on, color=C["ok"]):
    return (f"<g opacity='0'>{anim('opacity', [0, 0, 1, 1], [0, t_on, t_on + .3, T])}"
            f"<circle cx='{x}' cy='{y}' r='11' fill='{color}'/>"
            f"<path d='M{x - 5} {y} l3.5 3.5 6.5 -7' stroke='#fff' stroke-width='2.4' fill='none' stroke-linecap='round'/></g>")


def hourglass(x, y, t_on, t_off=T):
    return (f"<g opacity='0'>{anim('opacity', [0, 0, 1, .35, 1, .35, 1, 0, 0], [0, t_on, t_on + .3, t_on + .9, t_on + 1.5, t_on + 2.1, min(t_off - .3, t_on + 2.7), t_off, T])}"
            f"<circle cx='{x}' cy='{y}' r='11' fill='{C['now']}'/>" + text(x, y + 4, "…", 13, "#fff", 700, "middle") + "</g>")


os.makedirs(OUT, exist_ok=True)
import re as _re
for _f in os.listdir(OUT):
    if _re.match(r"^\d\d-(predict|reveal)\.svg$", _f):
        os.remove(os.path.join(OUT, _f))

# --------------------------------------------------------------------------- 1: the monolith
def monolith(reveal):
    b = namespace(30, 40, 700, 190, "payments-namespace", C["pay"])
    b += box(60, 95, 130, 56, "Send payments", None, C["accent"], C["soft"])
    b += box(430, 70, 270, 120, "", None, C["muted"])
    b += text(445, 92, "One Worker runs everything", 12, C["muted"], 600)
    b += box(445, 105, 115, 46, "Payments", "validate · pay", C["pay"])
    b += box(570, 105, 115, 46, "Compliance", "check", C["comp"])
    alive = [(0, True), (2.6, False), (T, False)] if reveal else None
    b += worker(495, 157, "Monolith Worker", alive, 160)
    q = [(250, 123), (290, 123), (330, 123)]
    if not reveal:
        for i, (lbl, done_y) in enumerate((("A", 70), ("C", 123), ("D", 176))):
            t0 = .6 + i * .5
            b += dot(lbl, [(190, 123), (190, 123), (500, 128), (720, done_y), (720, done_y)],
                     [0, t0, t0 + 1.6, t0 + 3, T], fade=([0, 1, 1, 1, 0, 0], [0, t0, t0 + 3, t0 + 3.5, t0 + 3.8, T]))
        b += caption([("Three payments go in. The Monolith Worker runs all of it, then they finish.", None, None)])
    else:
        for i, lbl in enumerate("ACD"):
            t0 = 2.8 + i * .4
            b += dot(lbl, [(190, 123), (190, 123), q[i], q[i]], [0, t0, t0 + 1.2, T],
                     fade=([0, 1, 1, 1, .45, 1, .45, 1], [0, t0, t0 + 1.2, t0 + 1.8, t0 + 2.4, t0 + 3, t0 + 3.6, T]))
        b += caption([("The Monolith Worker stops…", .2, 2.9),
                      ("…and every payment waits. Even TXN-D, which never needed Compliance.", 3.2, T)])
    return b


svg("01-predict", monolith(False), "Three payments run through one Monolith Worker that does both Payments and Compliance")
svg("01-reveal", monolith(True), "The Monolith Worker stops and all three payments wait, TXN-D included")

# --------------------------------------------------------------------------- 2: the contract
def contract(reveal):
    b = namespace(30, 40, 250, 190, "payments-namespace", C["pay"])
    b += namespace(480, 40, 250, 190, "compliance-namespace", C["comp"])
    b += box(60, 100, 190, 56, "PaymentProcessing", "Workflow", C["pay"])
    b += box(510, 100, 190, 56, "ComplianceChecker", "Compliance's code", C["comp"])
    if not reveal:
        b += f"<g>{anim('opacity', [1, .4, 1], [0, T / 2, T])}" + box(318, 92, 124, 72, "?", "what to call", C["muted"]) + "</g>"
        b += caption([("Payments needs Compliance's answer. What should it depend on?", None, None)])
    else:
        card = (f"<rect x='300' y='72' width='160' height='118' rx='10' fill='{C['surface']}' stroke='{C['accent']}' stroke-width='2'/>"
                + text(380, 94, "@Service", 12, C["accent"], 700, "middle", True)
                + text(380, 112, "ComplianceNexusService", 11, C["ink"], 700, "middle", True)
                + f"<line x1='312' y1='122' x2='448' y2='122' stroke='{C['line']}'/>"
                + text(380, 142, "@Operation", 11.5, C["accent"], 700, "middle", True)
                + text(380, 160, "checkCompliance(req)", 11, C["ink"], 500, "middle", True)
                + text(380, 178, "→ ComplianceResult", 11, C["muted"], 500, "middle", True))
        b += f"<g opacity='0'>{anim('opacity', [0, 0, 1, 1], [0, .4, 1.2, T])}{card}</g>"
        b += (f"<g opacity='0'>{anim('opacity', [0, 0, 1, 1], [0, 2, 2.6, T])}"
              f"<path d='M250 128 H296' stroke='{C['pay']}' stroke-width='2.5' marker-end='url(#ar)'/>"
              f"<path d='M464 128 H506' stroke='{C['comp']}' stroke-width='2' stroke-dasharray='4 4'/>"
              + text(273, 120, "uses", 11, C["pay"], 600, "middle") + text(485, 120, "serves", 11, C["comp"], 600, "middle") + "</g>")
        b = ("<defs><marker id='ar' viewBox='0 0 10 10' refX='8' refY='5' markerWidth='7' markerHeight='7' orient='auto'>"
             f"<path d='M0 0 L10 5 L0 10z' fill='{C['pay']}'/></marker></defs>") + b
        b += caption([("The menu: one interface both teams share. Payments never imports Compliance's code.", 2.4, T)])
    return b


svg("02-predict", contract(False), "Payments and Compliance in two Namespaces, with a question mark between them")
svg("02-reveal", contract(True), "A shared ComplianceNexusService interface sits between the two teams")

# --------------------------------------------------------------------------- 3: the handler
def handler(reveal):
    b = namespace(250, 40, 480, 190, "compliance-namespace", C["comp"])
    b += box(40, 104, 150, 50, "a Nexus call", "checkCompliance", C["accent"], C["soft"])
    b += box(280, 104, 140, 50, "Handler", "checkCompliance()", C["comp"])
    if not reveal:
        b += dot("A", [(190, 129), (190, 129), (276, 129), (276, 129)], [0, 1, 2.2, T], C["pay"])
        b += f"<g>{anim('opacity', [1, .35, 1], [0, T / 2, T])}" + box(470, 92, 220, 74, "?", "what runs the check", C["muted"]) + "</g>"
        b += caption([("A call reaches Compliance's handler. What should the handler do with it?", None, None)])
    else:
        b += dot("A", [(190, 129), (190, 129), (276, 129), (470, 129), (470, 129), (276, 129), (190, 129), (190, 129)],
                 [0, .6, 1.8, 3.2, 5.6, 6.8, 8, T], C["pay"])
        b += (f"<g opacity='0'>{anim('opacity', [0, 0, 1, 1, 0, 0], [0, 2.6, 3.2, 7.6, 8.2, T])}"
              + box(470, 92, 230, 74, "ComplianceWorkflow", "started by the handler", C["comp"], "#f4ecff")
              + "</g>")
        b += (f"<g opacity='0'>{anim('opacity', [0, 0, 1, 1, 0, 0], [0, 3.6, 4, 5.4, 5.8, T])}"
              + text(585, 190, "runs the check Activity, retries if it fails", 11.5, C["comp"], 600, "middle") + "</g>")
        b += check(680, 129, 5.4)
        b += caption([("fromWorkflowMethod: the handler starts a ComplianceWorkflow…", .6, 4.6),
                      ("…and its result goes back to the caller.", 4.8, T)])
    return b


svg("03-predict", handler(False), "A Nexus call arrives at Compliance's handler", key="the Nexus call that payment TXN-A sends to checkCompliance")
svg("03-reveal", handler(True), "The handler starts a ComplianceWorkflow and returns its result", key="the Nexus call that payment TXN-A sends to checkCompliance")

# --------------------------------------------------------------------------- 4: register
def register(reveal):
    b = namespace(30, 40, 700, 190, "compliance-namespace", C["comp"])
    b += text(60, 82, "Task Queue: compliance-risk", 12, C["muted"], 600, mono=True)
    lanes = [("Workflow tasks", True), ("Activity tasks", True), ("Nexus tasks", False)]
    for i, (lbl, on) in enumerate(lanes):
        y = 100 + i * 36
        color = C["comp"] if on else C["muted"]
        b += f"<rect x='60' y='{y}' width='400' height='26' rx='6' fill='{C['surface']}' stroke='{C['line']}'/>"
        b += text(72, y + 17.5, lbl, 12, color, 600)
        if not on:
            if reveal:
                b += (f"<rect x='60' y='{y}' width='400' height='26' rx='6' fill='none' stroke='{C['accent']}' stroke-width='2' opacity='0'>"
                      f"{anim('opacity', [0, 0, 1, 1], [0, 2.2, 2.6, T])}</rect>")
    b += worker(520, 132, "Compliance Worker", None, 180)
    for i in range(2):
        y = 113 + i * 36
        b += f"<path d='M460 {y} C490 {y} 490 147 520 147' stroke='{C['comp']}' stroke-width='1.6' fill='none'/>"
    if reveal:
        b += (f"<path d='M460 185 C490 185 490 147 520 147' stroke='{C['accent']}' stroke-width='2' fill='none' opacity='0'>"
              f"{anim('opacity', [0, 0, 1, 1], [0, 2.2, 2.6, T])}</path>")
        b += dot("A", [(300, 185), (300, 185), (440, 185), (440, 185), (610, 147), (610, 147)],
                 [0, .4, 1.4, 2.8, 4, T], C["pay"], fade=([1, 1, 1, 0, 0], [0, 4, 4.6, 5, T]))
        b += check(712, 147, 4.4)
        b += caption([("registerNexusServiceImplementation: the Worker starts polling Nexus tasks too.", 2.2, T)])
    else:
        b += dot("A", [(300, 185), (300, 185), (440, 185), (440, 185)], [0, .4, 1.4, T], C["pay"],
                 fade=([1, 1, .4, 1, .4, 1], [0, 1.4, 2.6, 3.8, 5, T]))
        b += caption([("A Nexus task waits on compliance-risk. Will this Worker pick it up?", None, None)])
    return b


svg("04-predict", register(False), "A Nexus task waits on the compliance-risk Task Queue, whose Worker polls only Workflow and Activity tasks", key="the Nexus call that payment TXN-A sends to checkCompliance")
svg("04-reveal", register(True), "Once registered, the Compliance Worker polls Nexus tasks and picks the task up", key="the Nexus call that payment TXN-A sends to checkCompliance")

# --------------------------------------------------------------------------- 5: the endpoint
def endpoint(reveal):
    b = namespace(30, 40, 230, 190, "payments-namespace", C["pay"])
    b += namespace(500, 40, 230, 190, "compliance-namespace", C["comp"])
    b += box(55, 100, 180, 56, "Payments", "workflowOptions()", C["pay"])
    b += box(525, 100, 180, 56, "compliance-risk", "Task Queue", C["comp"])
    desk = (f"<rect x='300' y='96' width='160' height='64' rx='12' fill='{C['soft']}' stroke='{C['accent']}' stroke-width='2'/>"
            + text(380, 122, "compliance-endpoint", 11.5, C["accent"], 700, "middle", True)
            + text(380, 142, "Nexus Endpoint", 11, C["muted"], 600, "middle"))
    b += desk
    if not reveal:
        b += f"<g>{anim('opacity', [1, .3, 1], [0, T / 2, T])}" + text(380, 196, "where does it lead?", 12, C["muted"], 600, "middle") + "</g>"
        b += caption([("Payments knows one name. What does the name point to?", None, None)])
    else:
        b += (f"<g opacity='0'>{anim('opacity', [0, 0, 1, 1], [0, .4, 1, T])}"
              + text(380, 182, "→ compliance-namespace", 11, C["accent"], 600, "middle", True)
              + text(380, 198, "  compliance-risk", 11, C["accent"], 600, "middle", True) + "</g>")
        b += dot("A", [(235, 128), (235, 128), (380, 128), (380, 128), (521, 128), (521, 128)],
                 [0, 1.6, 2.8, 3.8, 5, T], C["pay"])
        b += caption([("The front desk: a name in the cluster that routes to Compliance's Namespace and Task Queue.", 1.2, T)])
    return b


svg("05-predict", endpoint(False), "Payments names compliance-endpoint, a Nexus Endpoint between the two Namespaces")
svg("05-reveal", endpoint(True), "compliance-endpoint routes calls to compliance-namespace and the compliance-risk Task Queue")

# --------------------------------------------------------------------------- 6: the call
def call(reveal):
    b = namespace(30, 40, 260, 190, "payments-namespace", C["pay"])
    b += namespace(470, 40, 260, 190, "compliance-namespace", C["comp"])
    b += f"<rect x='50' y='82' width='220' height='88' rx='10' fill='{C['code']}'/>"
    b += text(62, 104, "PaymentProcessingWorkflowImpl", 10.5, "#8b90ff", 600, mono=True)
    b += text(62, 128, "compliance.checkCompliance(", 11, "#dcdce4", 500, mono=True)
    b += text(80, 146, "request);", 11, "#dcdce4", 500, mono=True)
    b += text(62, 162, "// the same line as before", 10, "#6a6a78", 500, mono=True)
    b += box(330, 106, 100, 44, "Endpoint", None, C["accent"], C["soft"])
    b += box(500, 100, 200, 56, "ComplianceWorkflow", "its own Worker", C["comp"])
    if not reveal:
        b += f"<g>{anim('opacity', [1, .35, 1], [0, T / 2, T])}" + text(380, 180, "where does", 12, C["muted"], 600, "middle") + text(380, 196, "it run now?", 12, C["muted"], 600, "middle") + "</g>"
        b += caption([("Only the stub behind compliance changes. Where does the check run?", None, None)])
    else:
        b += dot("A", [(270, 128), (270, 128), (380, 128), (496, 128), (496, 128), (380, 128), (270, 128), (270, 128)],
                 [0, .5, 1.5, 2.5, 5, 6, 7, T], C["pay"])
        b += (f"<g opacity='0'>{anim('opacity', [0, 0, 1, 1], [0, .6, .9, T])}" + text(150, 198, "NexusOperationScheduled", 10.5, C["pay"], 600, "middle", True) + "</g>")
        b += (f"<g opacity='0'>{anim('opacity', [0, 0, 1, 1], [0, 2.6, 2.9, T])}" + text(150, 214, "NexusOperationStarted", 10.5, C["pay"], 600, "middle", True) + "</g>")
        b += (f"<g opacity='0'>{anim('opacity', [0, 0, 1, 1], [0, 6.6, 6.9, T])}" + text(600, 198, "result returned ✓", 11, C["ok"], 700, "middle") + "</g>")
        b += caption([("The same call line now crosses into Compliance's Namespace, durably.", .5, T)])
    return b


svg("07-predict", call(False), "The Payments Workflow calls compliance.checkCompliance, with an Endpoint and ComplianceWorkflow on the other side")
svg("07-reveal", call(True), "The call goes through the Endpoint to ComplianceWorkflow and the result comes back")

# --------------------------------------------------------------------------- 7: cut the cord
def cord(reveal):
    b = namespace(30, 40, 330, 190, "payments-namespace", C["pay"])
    b += namespace(470, 40, 260, 190, "compliance-namespace", C["comp"])
    b += worker(60, 190, "Payments Worker", None, 150)
    b += box(385, 106, 80, 44, "Endpoint", None, C["accent"], C["soft"])
    b += box(500, 96, 200, 56, "ComplianceWorkflow", None, C["comp"])
    alive = [(0, False), (5.6, True), (T, True)] if reveal else [(0, False), (T, False)]
    b += worker(505, 190, "Compliance Worker", alive, 170)
    b += text(80, 80, "A ($250)   C ($75k)   D (invalid)", 11, C["muted"], 600, mono=True)
    if not reveal:
        for i, lbl in enumerate("ACD"):
            b += dot(lbl, [(90 + i * 60, 128), (90 + i * 60, 128)], [0, T], C["pay"],
                     fade=([1, .5, 1], [0, T / 2, T]))
        b += caption([("Compliance is down. Which of the three payments can still finish?", None, None)])
    else:
        b += dot("D", [(210, 128), (210, 128), (300, 60), (300, 60)], [0, .6, 1.6, T], C["pay"])
        b += check(326, 60, 1.6)
        for i, lbl in enumerate("AC"):
            y = 118 + i * 20
            b += dot(lbl, [(90 + i * 60, 128), (90 + i * 60, 128), (360 - i * 26, y), (360 - i * 26, y), (496, 124), (496, 124)],
                     [0, .4, 1.6, 6, 7, T], C["pay"],
                     fade=([1, 1, .45, 1, .45, 1, 1], [0, 1.6, 2.6, 3.6, 4.6, 5.6, T]))
        b += hourglass(380, 186, 1.8, 6.4)
        b += check(712, 124, 7.6)
        b += caption([("TXN-D finishes: it fails validation and never needs Compliance.", .4, 3.4),
                      ("TXN-A and TXN-C wait as pending Nexus Operations. Payments keeps working.", 3.4, 6.2),
                      ("Compliance comes back: they finish where they left off.", 6.2, T)])
    return b


svg("09-predict", cord(False), "Compliance's Worker is down while three payments are sent")
svg("09-reveal", cord(True), "TXN-D finishes at once; TXN-A and TXN-C wait for Compliance and finish when it comes back")

# --------------------------------------------------------------------------- 6: map the Service to the Endpoint
def mapped(reveal):
    b = namespace(30, 40, 380, 190, "payments-namespace", C["pay"])
    b += namespace(520, 40, 210, 190, "compliance-namespace", C["comp"])
    b += box(50, 66, 340, 112, "", None, C["muted"])
    b += text(64, 86, "Payments Worker", 12, C["muted"], 600)
    b += box(64, 98, 150, 56, "PaymentProcessing", "Workflow", C["pay"])
    b += box(228, 98, 148, 56, "Compliance", "local Activity", C["comp"])
    ep = (f"<path d='M390 126 H426' stroke='{C['accent']}' stroke-width='1.6' stroke-dasharray='4 4'/>"
          + box(430, 104, 80, 44, "Endpoint", None, C["accent"], C["soft"])
          + text(450, 96, "mapped", 10.5, C["accent"], 600, "middle"))
    b += box(535, 100, 180, 56, "ComplianceWorkflow", None, C["comp"])
    if not reveal:
        b += f"<g>{anim('opacity', [1, .35, 1], [0, T / 2, T])}{ep}</g>"
        for i, lbl in enumerate("ACD"):
            b += dot(lbl, [(110 + i * 40, 205), (110 + i * 40, 205)], [0, T], C["pay"], fade=([1, .5, 1], [0, T / 2, T]))
        b += caption([("The Service is mapped to the Endpoint. What happens to three new payments?", None, None)])
    else:
        b += f"<g opacity='.4'>{ep}</g>"
        for i, lbl in enumerate("ACD"):
            t0 = .4 + i * .9
            end = (110 + i * 40, 205)
            if lbl == "D":
                pts, ts = [(139, 126), (139, 126), end, end], [0, t0, t0 + 1, T]
            else:
                pts, ts = [(139, 126), (139, 126), (302, 126), (302, 126), (139, 126), end, end], \
                          [0, t0, t0 + 1, t0 + 1.6, t0 + 2.4, t0 + 3, T]
            b += dot(lbl, pts, ts, C["pay"], fade=([0, 0, 1, 1, 0, 0], [0, t0 - .01, t0 + .2, ts[-2] + .2, ts[-2] + .5, T]))
            b += check(end[0], end[1], ts[-2] + .3)
        b += caption([("The Workflow still calls the local Activity, so every payment completes…", .2, 5),
                      ("…and the Endpoint is mapped, but unused for now.", 5.2, T)])
    return b


svg("06-predict", mapped(False), "Payments maps ComplianceNexusService to compliance-endpoint while its Workflow still calls the local Activity")
svg("06-reveal", mapped(True), "Payments still complete through the local Activity; the Endpoint is mapped but unused")

# --------------------------------------------------------------------------- 8: cut the cord
def cutcord(reveal):
    b = namespace(30, 40, 330, 190, "payments-namespace", C["pay"])
    b += namespace(470, 40, 260, 190, "compliance-namespace", C["comp"])
    b += box(50, 66, 290, 112, "", None, C["muted"])
    b += text(64, 86, "Payments Worker", 12, C["muted"], 600)
    b += box(62, 98, 146, 56, "PaymentProcessing", "Workflow", C["pay"])
    act = box(216, 98, 112, 56, "Compliance", "Activity", C["comp"])
    b += box(375, 106, 80, 44, "Endpoint", None, C["accent"], C["soft"])
    b += box(490, 100, 220, 56, "ComplianceWorkflow", "its own Worker", C["comp"])
    b += worker(505, 190, "Compliance Worker", None, 170)
    if not reveal:
        strike = (f"<g opacity='0'>{anim('opacity', [0, 0, 1, 1], [0, 1.2, 1.5, T])}"
                  f"<line x1='222' y1='104' x2='322' y2='148' stroke='{C['bad']}' stroke-width='3' stroke-linecap='round'/></g>")
        b += f"<g>{anim('opacity', [1, 1, .3, .3], [0, 1.6, 2.4, T])}{act}</g>" + strike
        for i, lbl in enumerate("ACD"):
            b += dot(lbl, [(110 + i * 40, 205), (110 + i * 40, 205)], [0, T], C["pay"], fade=([1, .5, 1], [0, T / 2, T]))
        b += caption([("Compliance's Activity leaves the Payments Worker. Do payments still complete?", None, None)])
    else:
        ends = {"A": (110, 205), "C": (150, 205), "D": (190, 205)}
        b += dot("D", [(135, 126), (135, 126), ends["D"], ends["D"]], [0, .4, 1.4, T], C["pay"],
                 fade=([0, 0, 1, 1, 0, 0], [0, .39, .6, 1.6, 1.9, T]))
        b += check(190, 205, 1.7)
        for i, lbl in enumerate("AC"):
            t0 = 1 + i * .6
            ts = [0, t0, t0 + 1, t0 + 2, t0 + 3, t0 + 3.8, t0 + 4.6, t0 + 5.2, T]
            pts = [(135, 126), (135, 126), (415, 128), (600, 128), (600, 128), (415, 128), (135, 126), ends[lbl], ends[lbl]]
            b += dot(lbl, pts, ts, C["pay"], fade=([0, 0, 1, 1, 0, 0], [0, t0 - .01, t0 + .2, t0 + 5.4, t0 + 5.7, T]))
            b += check(ends[lbl][0], ends[lbl][1], t0 + 5.5)
        b += caption([("TXN-D never needed Compliance, so it completes on Payments alone…", .2, 3),
                      ("…and TXN-A and TXN-C go through Nexus to Compliance and back.", 3.2, T)])
    return b


svg("08-predict", cutcord(False), "Compliance's Activity is removed from the Payments Worker before three payments are sent")
svg("08-reveal", cutcord(True), "TXN-D completes on Payments; TXN-A and TXN-C complete through Nexus in Compliance's Namespace")

# --------------------------------------------------------------------------- 10: Compliance is failing
def failing(reveal):
    b = namespace(30, 40, 330, 190, "payments-namespace", C["pay"])
    b += namespace(470, 40, 260, 190, "compliance-namespace", C["comp"])
    b += worker(60, 190, "Payments Worker", None, 150)
    b += box(375, 106, 80, 44, "Endpoint", None, C["accent"], C["soft"])
    b += box(490, 64, 220, 44, "ComplianceWorkflow", None, C["comp"])
    b += box(490, 118, 130, 40, "check", "Activity", C["comp"])
    b += worker(505, 190, "Compliance Worker", None, 170)
    badge = (f"<rect x='630' y='124' width='80' height='28' rx='14' fill='{C['badsoft']}' stroke='{C['bad']}' stroke-width='1.5'/>"
             + text(670, 142.5, "80% fail", 12, C["bad"], 700, "middle"))
    if not reveal:
        b += f"<g>{anim('opacity', [1, .3, 1, .3, 1], [0, 2.2, 4.5, 6.7, T])}{badge}</g>"
        for i, lbl in enumerate("AC"):
            b += dot(lbl, [(340, 116 + i * 24), (340, 116 + i * 24)], [0, T], C["pay"], fade=([1, .5, 1], [0, T / 2, T]))
        b += caption([("Compliance's check fails 80% of the time. Where do the retries happen?", None, None)])
    else:
        b += badge
        for i, (t_on, t_off, label, color) in enumerate(((.8, 2.4, "attempt 1", C["bad"]), (2.4, 4.0, "attempt 2", C["bad"]),
                                                          (4.0, T, "attempt 3 ✓", C["ok"]))):
            b += (f"<g opacity='0'>{anim('opacity', [0, 0, 1, 1, 0, 0], [0, t_on, t_on + .15, t_off - .15, t_off, T])}"
                  + text(555, 177, label, 12, color, 700, "middle", True) + "</g>")
        for t in (1.8, 3.4):
            b += (f"<rect x='490' y='118' width='130' height='40' rx='10' fill='{C['bad']}' opacity='0'>"
                  f"{anim('opacity', [0, 0, .35, 0, 0], [0, t, t + .2, t + .6, T])}</rect>")
        b += check(604, 138, 5.0)
        b += (f"<g opacity='0'>{anim('opacity', [0, 0, 1, 1, 0, 0], [0, .8, 1.1, 5.6, 5.9, T])}"
              f"<circle cx='300' cy='128' r='11' fill='{C['now']}'/>" + text(300, 132, "…", 13, "#fff", 700, "middle")
              + text(195, 176, "1 Nexus Operation, running", 11, C["now"], 600, "middle") + "</g>")
        b += dot("D", [(90, 128), (90, 128), (200, 75), (200, 75)], [0, .3, 1.3, T], C["pay"])
        b += check(226, 75, 1.4)
        for i, lbl in enumerate("AC"):
            b += dot(lbl, [(340, 116 + i * 24), (340, 116 + i * 24)], [0, T], C["pay"],
                     fade=([1, 1, .45, 1, .45, 1, 1], [0, .8, 1.8, 2.8, 3.8, 5.6, T]))
        b += check(340, 92, 6.2)
        b += caption([("Compliance retries its own Activity: attempt 1, 2, 3…", .3, 5.4),
                      ("…Payments only sees one Nexus Operation, then its result.", 5.6, T)])
    return b


svg("10-predict", failing(False), "Compliance's check fails 80% of the time while TXN-A and TXN-C wait at the Endpoint")
svg("10-reveal", failing(True), "Retries happen inside Compliance's Namespace; Payments sees one running Nexus Operation that then completes")

# --------------------------------------------------------------------------- 11: Compliance moves to Python
LOGOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logos")


def logo(name, x, y, size=24, extra=""):
    """A language logo (Devicon, MIT), drawn inline so the scene still works inside an <img>."""
    with open(os.path.join(LOGOS, name + ".svg")) as f:
        inner = re.sub(r"^<svg[^>]*>|</svg>\s*$", "", f.read().strip())
    return f"<svg x='{x}' y='{y}' width='{size}' height='{size}' viewBox='0 0 128 128' {extra}>{inner}</svg>"


def lang_badge(ns_right, ns_top, name, color):
    """A language logo on a Namespace's top-right border, mirroring the name pill on its top-left."""
    cx = ns_right - 34
    return (f"<circle cx='{cx}' cy='{ns_top}' r='19' fill='{C['surface']}' stroke='{color}' stroke-width='1.5'/>"
            + logo(name, cx - 13, ns_top - 13, 26))


def polyglot(reveal):
    b = namespace(30, 40, 330, 190, "payments-namespace", C["pay"])
    b += namespace(470, 40, 260, 190, "compliance-namespace", C["comp"])
    b += box(50, 70, 200, 56, "PaymentProcessing", "Workflow", C["pay"])
    # Each Namespace shows its team's language in its top-right corner.
    b += lang_badge(360, 40, "java", C["pay"])
    b += worker(60, 190, "Payments Worker", None, 150)
    b += box(375, 106, 80, 44, "Endpoint", None, C["accent"], C["soft"])
    b += box(490, 70, 220, 56, "ComplianceNexusService", "checkCompliance", C["comp"])
    # The Java Compliance Worker goes away and a Python one takes its place.
    java = f"<g>{anim('opacity', [1, 1, 0, 0], [0, 1.2, 1.8, T])}" + worker(505, 140, "Compliance · Java", None, 170) + "</g>"
    py = (f"<g opacity='0'>{anim('opacity', [0, 0, 1, 1], [0, 1.8, 2.4, T])}"
          + worker(505, 140, "Compliance · Python", None, 170) + "</g>")
    b += java + py
    b += (f"<g>{anim('opacity', [1, 1, 0, 0], [0, 1.2, 1.8, T])}" + lang_badge(730, 40, "java", C["comp"]) + "</g>"
          f"<g opacity='0'>{anim('opacity', [0, 0, 1, 1], [0, 1.8, 2.4, T])}" + lang_badge(730, 40, "python", C["comp"]) + "</g>")
    if not reveal:
        for i, lbl in enumerate("AC"):
            b += dot(lbl, [(90 + i * 40, 160), (90 + i * 40, 160)], [0, T], C["pay"], fade=([1, .5, 1], [0, T / 2, T]))
        b += caption([("Compliance's Worker is now Python. What must the Java Payments team change?", None, None)])
    else:
        for i, lbl in enumerate("AC"):
            t0 = 2.6 + i * .6
            ts = [0, t0, t0 + .9, t0 + 1.8, t0 + 2.6, t0 + 3.4, t0 + 4.2, T]
            home = (90 + i * 40, 160)
            pts = [home, home, (415, 128), (600, 98), (600, 98), (415, 128), home, home]
            b += dot(lbl, pts, ts, C["pay"])
            b += check(home[0], home[1] - 24, t0 + 4.3)
        b += (f"<g opacity='0'>{anim('opacity', [0, 0, 1, 1], [0, 2.4, 2.7, T])}"
              f"<rect x='222' y='192' width='126' height='26' rx='13' fill='{C['oksoft']}' stroke='{C['ok']}' stroke-width='1.5'/>"
              + text(285, 209.5, "0 lines changed", 12, C["ok"], 700, "middle") + "</g>")
        b += caption([("The Python Worker serves the same Service and Operation names…", .2, 3.6),
                      ("…so the Java Payments code, and the Endpoint, stay exactly as they are.", 3.8, T)])
    return b


svg("11-predict", polyglot(False), "The Java Compliance Worker is replaced by a Python one serving the same Nexus Service")
svg("11-reveal", polyglot(True), "Payments, in Java, changes nothing: its calls go through the same Endpoint to the Python Worker and complete")

# --------------------------------------------------------------------------- 0: Challenge 1's intro, three steps
def shared(broken):
    b = namespace(30, 40, 700, 190, "payments-namespace", C["pay"])
    b += box(60, 95, 120, 56, "Send payments", None, C["accent"], C["soft"])
    b += box(360, 62, 330, 145, "", None, C["muted"])
    b += text(375, 84, "One Worker runs both teams' code", 12, C["muted"], 600)
    b += box(375, 97, 145, 56, "Payments", "moves money", C["pay"])
    b += box(530, 97, 145, 56, "Compliance", "approves payments", C["comp"])
    if broken:
        b += (f"<g opacity='0'>{anim('opacity', [0, 0, 1, 1], [0, 1.1, 1.4, T])}"
              f"<rect x='530' y='97' width='145' height='56' rx='10' fill='{C['badsoft']}' stroke='{C['bad']}' stroke-width='2'/>"
              + text(602, 121, "Compliance", 13, C["bad"], 700, "middle")
              + text(602, 140, "\u2715 bug", 12, C["bad"], 700, "middle", mono=True) + "</g>")
        b += worker(445, 166, "Monolith Worker", [(0, True), (2.2, False), (T, False)], 160)
        q = [(230, 123), (270, 123), (310, 123)]
        for i, lbl in enumerate("ACD"):
            t0 = 2.8 + i * .4
            b += dot(lbl, [(196, 123), (196, 123), q[i], q[i]], [0, t0, t0 + 1.2, T],
                     fade=([0, 0, 1, 1, .45, 1, .45, 1], [0, t0 - .01, t0 + .2, t0 + 1.8, t0 + 2.4, t0 + 3, t0 + 3.6, T]))
        b += caption([("Compliance ships a bug, and the shared Worker goes down…", .2, 3.0),
                      ("…so every payment stops. Even TXN-D, which never needed Compliance.", 3.2, T)])
    else:
        b += worker(445, 166, "Monolith Worker", None, 160)
        for i, (lbl, y) in enumerate((("A", 100), ("C", 123), ("D", 146))):
            t0 = .6 + i * .6
            b += dot(lbl, [(196, 123), (196, 123), (447, 125), (602, 125), (712, y), (712, y)],
                     [0, t0, t0 + 1.2, t0 + 2.2, t0 + 3, T], fade=([0, 0, 1, 1, 0, 0], [0, t0 - .01, t0 + .2, t0 + 3, t0 + 3.3, T]))
            b += check(712, y, t0 + 3.1)
        b += caption([("Two teams. One Worker. One Namespace.", None, None)])
    return b


def split():
    b = namespace(30, 40, 330, 190, "payments-namespace", C["pay"])
    b += namespace(470, 40, 260, 190, "compliance-namespace", C["comp"])
    b += worker(60, 190, "Payments Worker", None, 150)
    b += box(385, 104, 70, 44, "Nexus", None, C["accent"], C["soft"])
    b += box(500, 96, 200, 56, "Compliance", None, C["bad"], C["badsoft"])
    b += worker(505, 190, "Compliance Worker", [(0, False), (T, False)], 170)
    b += dot("D", [(90, 128), (90, 128), (300, 70), (300, 70)], [0, .8, 2, T], C["pay"])
    b += check(326, 70, 2)
    for i, lbl in enumerate("AC"):
        b += dot(lbl, [(150 + i * 60, 128), (150 + i * 60, 128), (335 - i * 30, 116 + i * 22), (335 - i * 30, 116 + i * 22)],
                 [0, .6, 1.8, T], C["pay"], fade=([1, 1, .45, 1, .45, 1, .45, 1], [0, 1.8, 2.8, 3.8, 4.8, 5.8, 6.8, T]))
    b += hourglass(420, 172, 2, T)
    b += caption([("Split with Nexus. Compliance goes down…", .2, 3.2),
                  ("…TXN-D still finishes. A and C wait safely at the boundary.", 3.2, 6.2),
                  ("Their outage stays theirs. You build this in the lab.", 6.2, T)])
    return b


svg("00-intro-1", shared(False), "Payments and Compliance code run in one Monolith Worker in one Namespace; three payments finish")
svg("00-intro-2", shared(True), "A bug in Compliance takes the shared Worker down and all three payments stop, TXN-D included")
svg("00-intro-3", split(), "Split with Nexus: Compliance is down, TXN-D still finishes, TXN-A and TXN-C wait at the boundary")
print("wrote", sorted(os.listdir(OUT)))
