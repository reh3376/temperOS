"""The CI workflow's job that runs the test machine, held as text.

The job must not be able to pass without the machine having run with hardware virtualisation,
so the line that calls the script is held whole, and so is everything that could let its failure
pass. The reader's own test (`agents/c14n/src/tests/model.rs`) holds the rest of the workflow.
"""

import unittest

from tm import context

CALL = "run: tests/machine/run --require-kvm"
RUNS_AS = "if: github.event_name == 'push' || github.event.pull_request.head.repo.full_name != github.repository"
LET_PASS = ("continue-on-error", "|| true", "||true", "|| :", "|| exit 0", "set +e", "; true", "&& true")


def plain(text):
    """The workflow's lines without comments, with their indentation."""
    lines = [line.split(" #")[0].rstrip() for line in text.split("\n")]
    return [line for line in lines if line.strip() and not line.lstrip().startswith("#")]


def job(lines, name):
    """The lines of one job, without their indentation and without the dash of a list item."""
    found, inside = [], False
    for line in lines:
        if line.startswith("  ") and not line.startswith("   "):
            inside = line == f"  {name}:"
        elif inside and line.startswith("   "):
            found.append(line.strip().removeprefix("- ").strip())
        else:
            inside = False
    return found


def problems(text):
    lines = plain(text)
    machine, agents = job(lines, "machine"), job(lines, "agents")
    found = []
    if machine.count(CALL) != 1:
        found.append(f"the machine job does not hold the line `{CALL}` once")
    for line in lines:
        if "tests/machine" in line and line.strip().removeprefix("- ").strip() != CALL:
            found.append(f"the test machine is named in another line: {line.strip()}")
    for line in lines:
        for word in LET_PASS:
            if word in line:
                found.append(f"a failure is let pass: {line.strip()}")
    if [line for line in machine if line.startswith("if:")] != [RUNS_AS] or RUNS_AS not in agents:
        found.append("the machine job does not run exactly when the agents job runs")
    for key in ("shell:", "env:", "working-directory:", "defaults:", "needs:", "strategy:", "container:", "services:"):
        if any(line.startswith(key) for line in machine):
            found.append(f"the machine job sets {key}")
    if "runs-on: ubuntu-24.04" not in machine:
        found.append("the machine job does not run on the pinned runner label")
    if len([line for line in machine if line.startswith("timeout-minutes: ")]) != 1:
        found.append("the machine job has no time limit")
    if machine and machine[-1] != CALL:
        found.append("the call of the script is not the job's last line")
    return found


class Ci(unittest.TestCase):
    def test_the_ci_job_calls_the_script_as_the_model_says(self):
        self.assertEqual(problems(context.workflow()), [])

    def test_a_workflow_broken_in_one_way_is_caught(self):
        workflow = context.workflow()
        changes = (
            ("hardware virtualisation is no longer required", "tests/machine/run --require-kvm\n", "tests/machine/run\n"),
            ("the script's failure is let pass", "tests/machine/run --require-kvm\n", "tests/machine/run --require-kvm || true\n"),
            ("the step's failure is let pass", f"        {CALL}\n", f"        {CALL}\n        continue-on-error: true\n"),
            ("the step is given a condition", f"        {CALL}\n", f"        {CALL}\n        if: false\n"),
            ("the step is given a shell of its own", f"        {CALL}\n", f"        {CALL}\n        shell: bash -c true {{0}}\n"),
            ("the step is gone", f"        {CALL}\n", "        run: echo no machine today\n"),
            ("the job is turned off", f"  machine:\n    name: machine\n    {RUNS_AS}\n", "  machine:\n    name: machine\n    if: false\n"),
            ("the job runs for pushes only", f"  machine:\n    name: machine\n    {RUNS_AS}\n", "  machine:\n    name: machine\n    if: github.event_name == 'push'\n"),
            ("the runner is whatever is newest", "    runs-on: ubuntu-24.04\n    timeout-minutes", "    runs-on: ubuntu-latest\n    timeout-minutes"),
            ("the job has no time limit", "    timeout-minutes: 45\n", ""),
            ("the script is called a second time, without the flag", f"        {CALL}\n", f"        {CALL}\n      - run: tests/machine/run\n"),
            ("the job is renamed, and no job is the machine", "  machine:\n", "  machine-off:\n"),
            ("a step after the script hides its result", f"        {CALL}\n", f"        {CALL}\n      - run: echo done\n"),
        )
        for shows, old, new in changes:
            self.assertEqual(workflow.count(old), 1, f"{shows}: the workflow holds {old!r} {workflow.count(old)} times")
            self.assertNotEqual(problems(workflow.replace(old, new)), [], shows)
