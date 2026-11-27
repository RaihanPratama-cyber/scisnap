"""SciSnap — AI STEM Tutor core engine.

Offline, dependency-free "AI" tutor: a rule-based tutor that
- explains STEM concepts step by step,
- solves textbook-style problems (Ohm's law, quadratics, kinematics),
- runs an adaptive quiz with hints and explanations,
- builds a short study plan from quiz results.

No API keys, no network, no personal data collected.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

__version__ = "1.0.0"


# ---------------------------------------------------------------------------
# Concept explainer
# ---------------------------------------------------------------------------

CONCEPTS = {
    "ohm": {
        "title": "Ohm's Law",
        "subject": "Physics",
        "summary": "Voltage equals current times resistance: V = I x R.",
        "steps": [
            "Identify what you know: voltage V (volts), current I (amps), resistance R (ohms).",
            "Pick the rearranged form you need: V = I x R, I = V / R, or R = V / I.",
            "Substitute the numbers, keeping the units consistent.",
            "Check the answer: doubling the resistance halves the current at fixed voltage.",
        ],
        "example": "A 12 V battery drives 2 A through a resistor. R = V / I = 12 / 2 = 6 ohms.",
        "keywords": ["ohm", "voltage", "current", "resistance", "circuit", "volt", "ampere"],
    },
    "quadratic": {
        "title": "Quadratic Equations",
        "subject": "Mathematics",
        "summary": "A quadratic ax^2 + bx + c = 0 is solved with the quadratic formula.",
        "steps": [
            "Write the equation in standard form ax^2 + bx + c = 0 and read off a, b, c.",
            "Compute the discriminant D = b^2 - 4ac.",
            "If D > 0 there are two real roots, D = 0 one repeated root, D < 0 no real roots.",
            "Apply x = (-b +/- sqrt(D)) / (2a) and simplify.",
        ],
        "example": "x^2 - 5x + 6 = 0: D = 25 - 24 = 1, so x = (5 +/- 1) / 2 = 3 or 2.",
        "keywords": ["quadratic", "parabola", "roots", "discriminant", "equation", "polynomial"],
    },
    "photosynthesis": {
        "title": "Photosynthesis",
        "subject": "Biology",
        "summary": "Plants turn light, water and carbon dioxide into glucose and oxygen.",
        "steps": [
            "Light energy is captured by chlorophyll in the leaves.",
            "Water is split, releasing oxygen as a by-product.",
            "Carbon dioxide from the air is fixed into glucose.",
            "Overall: 6CO2 + 6H2O + light -> C6H12O6 + 6O2.",
        ],
        "example": "A plant in bright light produces more oxygen bubbles per minute than one in shade.",
        "keywords": ["photosynthesis", "plant", "chlorophyll", "glucose", "oxygen", "leaf"],
    },
    "kinematics": {
        "title": "Motion (Kinematics)",
        "subject": "Physics",
        "summary": "Constant-acceleration motion is described by v = u + at and s = ut + 1/2 at^2.",
        "steps": [
            "List u (initial velocity), v (final velocity), a (acceleration), t (time), s (distance).",
            "Choose the equation that contains the unknown and the knowns.",
            "Substitute with consistent units (m, s, m/s, m/s^2).",
            "Sanity-check: distance must grow when time or speed grows.",
        ],
        "example": "A car accelerates from rest at 2 m/s^2 for 5 s: v = 0 + 2 x 5 = 10 m/s.",
        "keywords": ["velocity", "acceleration", "motion", "speed", "distance", "kinematics"],
    },
    "atom": {
        "title": "Atomic Structure",
        "subject": "Chemistry",
        "summary": "An atom has a nucleus of protons and neutrons, with electrons in shells around it.",
        "steps": [
            "The atomic number Z is the number of protons; it defines the element.",
            "The mass number A = protons + neutrons.",
            "Electrons fill shells: 2 in the first, 8 in the second, 8 in the third.",
            "Ions form when atoms gain or lose electrons; isotopes differ in neutrons.",
        ],
        "example": "Oxygen (Z = 8, A = 16) has 8 protons, 8 neutrons and 8 electrons (2, 6).",
        "keywords": ["atom", "proton", "neutron", "electron", "element", "periodic", "nucleus"],
    },
}


def explain(query: str) -> dict | None:
    """Return the best-matching concept explanation for a free-text query."""
    words = query.lower().split()
    best, best_score = None, 0
    for key, concept in CONCEPTS.items():
        score = sum(1 for w in words if w in concept["keywords"])
        if key in query.lower():
            score += 2
        if score > best_score:
            best, best_score = concept, score
    return best


# ---------------------------------------------------------------------------
# Problem solvers
# ---------------------------------------------------------------------------

def solve_ohms_law(v=None, i=None, r=None):
    """Solve V = I*R given any two values. Returns dict with the missing one."""
    known = [x is not None for x in (v, i, r)]
    if sum(known) != 2:
        raise ValueError("Provide exactly two of V, I, R.")
    if v is None:
        return {"V": round(i * r, 4), "unit": "volts", "formula": "V = I x R"}
    if i is None:
        if r == 0:
            raise ValueError("Resistance cannot be zero when solving for current.")
        return {"I": round(v / r, 4), "unit": "amps", "formula": "I = V / R"}
    if i == 0:
        raise ValueError("Current cannot be zero when solving for resistance.")
    return {"R": round(v / i, 4), "unit": "ohms", "formula": "R = V / I"}


def solve_quadratic(a, b, c):
    """Solve ax^2 + bx + c = 0. Returns roots and discriminant."""
    if a == 0:
        raise ValueError("a must not be zero for a quadratic equation.")
    d = b * b - 4 * a * c
    if d < 0:
        return {"discriminant": d, "roots": [], "note": "No real roots (discriminant < 0)."}
    if d == 0:
        return {"discriminant": d, "roots": [round(-b / (2 * a), 4)],
                "note": "One repeated real root."}
    s = math.sqrt(d)
    return {"discriminant": d,
            "roots": sorted([round((-b - s) / (2 * a), 4), round((-b + s) / (2 * a), 4)]),
            "note": "Two distinct real roots."}


def solve_kinematics(u=None, v=None, a=None, t=None, s=None):
    """Solve constant-acceleration motion given any three of u, v, a, t, s."""
    vals = {"u": u, "v": v, "a": a, "t": t, "s": s}
    if sum(x is not None for x in vals.values()) < 3:
        raise ValueError("Provide at least three of u, v, a, t, s.")
    if v is None and u is not None and a is not None and t is not None:
        vals["v"] = u + a * t
    if s is None and u is not None and t is not None and a is not None:
        vals["s"] = u * t + 0.5 * a * t * t
    if a is None and u is not None and v is not None and t is not None and t != 0:
        vals["a"] = (v - u) / t
    if t is None and u is not None and v is not None and a is not None and a != 0:
        vals["t"] = (v - u) / a
    if s is None and u is not None and v is not None and t is not None:
        vals["s"] = 0.5 * (u + v) * t
    return {k: (round(x, 4) if isinstance(x, float) else x) for k, x in vals.items()}


def convert_units(value: float, from_unit: str, to_unit: str) -> float:
    """Convert between common STEM units (length, mass, temperature)."""
    length = {"m": 1.0, "km": 1000.0, "cm": 0.01, "mm": 0.001, "mi": 1609.34, "ft": 0.3048}
    mass = {"kg": 1.0, "g": 0.001, "mg": 1e-6, "lb": 0.453592}
    if from_unit in length and to_unit in length:
        return round(value * length[from_unit] / length[to_unit], 4)
    if from_unit in mass and to_unit in mass:
        return round(value * mass[from_unit] / mass[to_unit], 4)
    if {from_unit, to_unit} == {"C", "F"}:
        return round(value * 9 / 5 + 32, 2) if from_unit == "C" else round((value - 32) * 5 / 9, 2)
    if {from_unit, to_unit} == {"C", "K"}:
        return round(value + 273.15, 2) if from_unit == "C" else round(value - 273.15, 2)
    raise ValueError(f"Unsupported conversion: {from_unit} -> {to_unit}")


# ---------------------------------------------------------------------------
# Adaptive quiz
# ---------------------------------------------------------------------------

@dataclass
class Question:
    qid: int
    subject: str
    difficulty: int  # 1 easy, 2 medium, 3 hard
    question: str
    options: list
    answer: int  # index of correct option
    hint: str
    explanation: str


QUESTION_BANK = [
    Question(1, "Physics", 1, "What is the unit of electric current?",
             ["Volt", "Ampere", "Ohm", "Watt"], 1,
             "It is named after Andre-Marie Ampere.",
             "Current is measured in amperes (A)."),
    Question(2, "Physics", 1, "A 12 V battery drives 3 A through a resistor. What is the resistance?",
             ["4 ohms", "36 ohms", "9 ohms", "0.25 ohms"], 0,
             "Use R = V / I.",
             "R = 12 / 3 = 4 ohms."),
    Question(3, "Physics", 2, "A car accelerates from rest at 2 m/s^2 for 5 s. What is its final speed?",
             ["7 m/s", "10 m/s", "2.5 m/s", "25 m/s"], 1,
             "Use v = u + at with u = 0.",
             "v = 0 + 2 x 5 = 10 m/s."),
    Question(4, "Physics", 3, "If the resistance in a circuit doubles while voltage stays the same, current...",
             ["doubles", "halves", "stays the same", "becomes zero"], 1,
             "I = V / R: current is inversely proportional to R.",
             "Halving the denominator halves the current."),
    Question(5, "Mathematics", 1, "Solve: x^2 - 5x + 6 = 0. One root is 2. What is the other?",
             ["1", "3", "6", "-3"], 1,
             "The roots multiply to 6.",
             "Roots are 2 and 3, since (x-2)(x-3) = x^2 - 5x + 6."),
    Question(6, "Mathematics", 2, "What is the discriminant of x^2 + 4x + 4 = 0?",
             ["0", "4", "16", "32"], 0,
             "D = b^2 - 4ac = 16 - 16.",
             "D = 0, so there is one repeated root, x = -2."),
    Question(7, "Mathematics", 3, "How many real roots does 2x^2 + 3x + 5 = 0 have?",
             ["Two", "One", "None", "Infinitely many"], 2,
             "Check the sign of b^2 - 4ac.",
             "D = 9 - 40 = -31 < 0, so there are no real roots."),
    Question(8, "Biology", 1, "Which pigment captures light energy in photosynthesis?",
             ["Melanin", "Chlorophyll", "Haemoglobin", "Carotene"], 1,
             "It is what makes leaves green.",
             "Chlorophyll in chloroplasts absorbs sunlight."),
    Question(9, "Biology", 2, "What gas is released as a by-product of photosynthesis?",
             ["Carbon dioxide", "Nitrogen", "Oxygen", "Hydrogen"], 2,
             "It comes from splitting water molecules.",
             "Oxygen (O2) is released when water is split."),
    Question(10, "Chemistry", 1, "How many protons does oxygen (atomic number 8) have?",
             ["6", "8", "16", "10"], 1,
             "Atomic number = number of protons.",
             "Oxygen has 8 protons."),
    Question(11, "Chemistry", 2, "How many electrons are in the outer shell of oxygen (2, 6)?",
             ["2", "6", "8", "4"], 1,
             "The second number in the shell notation is the outer shell.",
             "Oxygen has 6 outer-shell electrons, so it needs 2 more for a full shell."),
    Question(12, "Chemistry", 3, "Which pair are isotopes of each other?",
             ["C-12 and C-14", "O-16 and N-14", "H-1 and He-2", "Na-23 and Mg-24"], 0,
             "Isotopes share the same element but differ in neutrons.",
             "C-12 and C-14 are both carbon with different neutron counts."),
]


@dataclass
class QuizSession:
    questions: list = field(default_factory=list)
    answers: dict = field(default_factory=dict)  # qid -> chosen index
    hints_used: set = field(default_factory=set)

    def answer_question(self, qid: int, choice: int) -> bool:
        self.answers[qid] = choice
        q = next(x for x in self.questions if x.qid == qid)
        return choice == q.answer

    def use_hint(self, qid: int) -> str:
        self.hints_used.add(qid)
        return next(x for x in self.questions if x.qid == qid).hint

    @property
    def score(self) -> int:
        return sum(1 for q in self.questions if self.answers.get(q.qid) == q.answer)

    @property
    def total(self) -> int:
        return len(self.questions)

    def weak_subjects(self) -> list:
        weak = []
        for subject in sorted({q.subject for q in self.questions}):
            qs = [q for q in self.questions if q.subject == subject]
            got = sum(1 for q in qs if self.answers.get(q.qid) == q.answer)
            if got < len(qs):
                weak.append(subject)
        return weak


def build_quiz(subject: str | None = None, n: int = 6, seed: int = 42) -> QuizSession:
    """Build an adaptive quiz: 2 easy, 2 medium, 2 hard (or fewer if the bank runs out)."""
    rng = random.Random(seed)
    pool = [q for q in QUESTION_BANK if subject is None or q.subject == subject]
    picked = []
    for level in (1, 2, 3):
        level_qs = [q for q in pool if q.difficulty == level]
        rng.shuffle(level_qs)
        picked.extend(level_qs[: max(1, n // 3)])
    rng.shuffle(picked)
    return QuizSession(questions=picked[:n])


def study_plan(session: QuizSession) -> dict:
    """A short, personalised study plan from quiz results."""
    pct = (session.score / session.total * 100) if session.total else 0
    level = "Excellent" if pct >= 80 else "Good" if pct >= 60 else "Keep practising"
    steps = []
    for subject in session.weak_subjects():
        topic = next((k for k, c in CONCEPTS.items() if c["subject"] == subject), None)
        if topic:
            steps.append(f"Review {CONCEPTS[topic]['title']}: {CONCEPTS[topic]['summary']}")
        else:
            steps.append(f"Review {subject} fundamentals and retry the quiz.")
    if not steps:
        steps.append("Try the hard questions in every subject to stretch further.")
    if session.hints_used:
        steps.append(f"You used {len(session.hints_used)} hint(s) — retry those questions without hints.")
    return {"score": session.score, "total": session.total, "percent": round(pct, 1),
            "level": level, "weak_subjects": session.weak_subjects(), "next_steps": steps}


if __name__ == "__main__":
    print("SciSnap core", __version__)
    print(explain("how does ohm law work")["title"])
    print(solve_ohms_law(v=12, i=2))
    print(solve_quadratic(1, -5, 6))
    quiz = build_quiz(n=6)
    for q in quiz.questions:
        quiz.answer_question(q.qid, q.answer)
    print(study_plan(quiz))
