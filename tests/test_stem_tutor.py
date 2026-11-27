"""Tests for the SciSnap STEM tutor engine (stdlib unittest, no dependencies)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from stem_tutor import (  # noqa: E402
    CONCEPTS,
    QUESTION_BANK,
    build_quiz,
    convert_units,
    explain,
    solve_kinematics,
    solve_ohms_law,
    solve_quadratic,
    study_plan,
)


class TestExplainer(unittest.TestCase):
    def test_explain_ohm(self):
        c = explain("how does ohm's law work?")
        self.assertIsNotNone(c)
        self.assertEqual(c["title"], "Ohm's Law")
        self.assertEqual(len(c["steps"]), 4)

    def test_explain_quadratic(self):
        self.assertEqual(explain("quadratic roots")[ "title"], "Quadratic Equations")

    def test_explain_unknown_returns_none(self):
        self.assertIsNone(explain("zzzzqqq unknown topic"))

    def test_all_concepts_have_steps_and_example(self):
        for key, c in CONCEPTS.items():
            self.assertGreaterEqual(len(c["steps"]), 3, key)
            self.assertIn("example", c, key)
            self.assertIn("summary", c, key)


class TestOhmsLaw(unittest.TestCase):
    def test_solve_resistance(self):
        self.assertEqual(solve_ohms_law(v=12, i=2)["R"], 6)

    def test_solve_voltage(self):
        self.assertEqual(solve_ohms_law(i=3, r=4)["V"], 12)

    def test_solve_current(self):
        self.assertEqual(solve_ohms_law(v=9, r=3)["I"], 3)

    def test_requires_exactly_two(self):
        with self.assertRaises(ValueError):
            solve_ohms_law(v=12)
        with self.assertRaises(ValueError):
            solve_ohms_law(v=12, i=2, r=6)

    def test_zero_resistance_rejected(self):
        with self.assertRaises(ValueError):
            solve_ohms_law(v=12, r=0)


class TestQuadratic(unittest.TestCase):
    def test_two_roots(self):
        r = solve_quadratic(1, -5, 6)
        self.assertEqual(r["roots"], [2, 3])
        self.assertEqual(r["discriminant"], 1)

    def test_repeated_root(self):
        r = solve_quadratic(1, 4, 4)
        self.assertEqual(r["roots"], [-2])

    def test_no_real_roots(self):
        r = solve_quadratic(2, 3, 5)
        self.assertEqual(r["roots"], [])
        self.assertLess(r["discriminant"], 0)

    def test_a_zero_rejected(self):
        with self.assertRaises(ValueError):
            solve_quadratic(0, 1, 1)


class TestKinematics(unittest.TestCase):
    def test_final_velocity(self):
        out = solve_kinematics(u=0, a=2, t=5)
        self.assertEqual(out["v"], 10)

    def test_distance(self):
        out = solve_kinematics(u=0, a=2, t=5)
        self.assertEqual(out["s"], 25)

    def test_needs_three_inputs(self):
        with self.assertRaises(ValueError):
            solve_kinematics(u=0, a=2)


class TestUnits(unittest.TestCase):
    def test_km_to_m(self):
        self.assertEqual(convert_units(2, "km", "m"), 2000)

    def test_celsius_to_fahrenheit(self):
        self.assertEqual(convert_units(100, "C", "F"), 212)

    def test_unsupported_rejected(self):
        with self.assertRaises(ValueError):
            convert_units(1, "m", "kg")


class TestQuiz(unittest.TestCase):
    def test_bank_covers_four_subjects(self):
        subjects = {q.subject for q in QUESTION_BANK}
        self.assertEqual(subjects, {"Physics", "Mathematics", "Biology", "Chemistry"})

    def test_bank_answers_valid(self):
        for q in QUESTION_BANK:
            self.assertIn(q.answer, range(len(q.options)))
            self.assertIn(q.difficulty, (1, 2, 3))

    def test_build_quiz_size_and_mix(self):
        quiz = build_quiz(n=6)
        self.assertEqual(quiz.total, 6)
        self.assertEqual(len({q.difficulty for q in quiz.questions}), 3)

    def test_build_quiz_by_subject(self):
        quiz = build_quiz(subject="Physics", n=3)
        self.assertTrue(all(q.subject == "Physics" for q in quiz.questions))

    def test_scoring_and_hints(self):
        quiz = build_quiz(n=6, seed=1)
        q = quiz.questions[0]
        self.assertTrue(quiz.answer_question(q.qid, q.answer))
        self.assertEqual(quiz.score, 1)
        hint = quiz.use_hint(q.qid)
        self.assertIsInstance(hint, str)
        self.assertTrue(len(hint) > 5)
        self.assertEqual(len(quiz.hints_used), 1)

    def test_study_plan_detects_weak_subject(self):
        quiz = build_quiz(n=6, seed=7)
        for q in quiz.questions:
            quiz.answer_question(q.qid, (q.answer + 1) % len(q.options))
        plan = study_plan(quiz)
        self.assertEqual(plan["score"], 0)
        self.assertEqual(plan["level"], "Keep practising")
        self.assertTrue(plan["weak_subjects"])
        self.assertTrue(plan["next_steps"])

    def test_study_plan_perfect_score(self):
        quiz = build_quiz(n=6, seed=7)
        for q in quiz.questions:
            quiz.answer_question(q.qid, q.answer)
        plan = study_plan(quiz)
        self.assertEqual(plan["percent"], 100.0)
        self.assertEqual(plan["level"], "Excellent")
        self.assertEqual(plan["weak_subjects"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
