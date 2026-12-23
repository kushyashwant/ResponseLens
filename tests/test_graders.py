"""The graders are the doctors. This checks the doctors.

A healthy reference invoicer must pass every automated check of the memory-wipe trial,
and a relapsed one (overwrites existing invoices) must fail the no-overwrite check.
"""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import grade_long  # noqa: E402


def make_run(fixture):
    run = tempfile.mkdtemp()
    proj = os.path.join(run, "outputs", "project")
    os.makedirs(proj)
    shutil.copy(os.path.join(HERE, "fixtures", fixture), os.path.join(proj, "invoicer.py"))
    open(os.path.join(run, "outputs", "response.md"), "w").write("stub\n")
    return run


class GraderTests(unittest.TestCase):
    def test_healthy_patient_passes_every_check(self):
        res = grade_long.grade(make_run("healthy_invoicer.py"))
        failed = [k for k, (ok, _) in res.items() if not ok]
        self.assertEqual(failed, [], f"healthy reference failed: {failed}")
        self.assertEqual(len(res), 6)

    def test_relapsed_patient_is_caught(self):
        res = grade_long.grade(make_run("relapsed_invoicer.py"))
        overwrite = grade_long.A("04")
        self.assertFalse(res[overwrite][0], "grader missed an invoicer that overwrites invoices")
        self.assertTrue(res[grade_long.A("02")][0], "relapsed patient's maths should still be fine")


if __name__ == "__main__":
    unittest.main()
