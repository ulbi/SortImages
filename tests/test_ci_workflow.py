"""Test für die CI-Workflow-Datei (.github/workflows/ci.yml).

Dieser Test beschreibt das Build-Artefakt CI-Workflow und stellt sicher,
dass die Workflow-Datei valides YAML ist und die geforderte Struktur
(Trigger, Job, Python-Version, Install- und Test-Schritte) einhält.
"""

import os

import yaml

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKFLOW_PATH = os.path.join(REPO_ROOT, ".github", "workflows", "ci.yml")


def _load_workflow():
    with open(WORKFLOW_PATH, "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def test_ci_workflow_is_valid_yaml():
    workflow = _load_workflow()
    assert isinstance(workflow, dict)


def _get_trigger(workflow):
    # PyYAML (YAML 1.1) parst den ungequoten Schlüssel `on` als boolean `true`;
    # echte GitHub-Workflow-Dateien verwenden die konventionelle Schreibweise `on:`.
    return workflow.get("on") or workflow.get(True) or {}


def test_ci_workflow_has_push_and_pull_request_triggers():
    workflow = _load_workflow()
    trigger = _get_trigger(workflow)
    branches = trigger.get("push", {}).get("branches", [])
    assert "main" in branches
    assert "pull_request" in trigger


def test_ci_workflow_pytest_job_on_ubuntu_with_python_312():
    workflow = _load_workflow()
    jobs = workflow.get("jobs", {})
    assert "pytest" in jobs
    job = jobs["pytest"]
    assert job.get("runs-on") == "ubuntu-latest"
    setup_steps = [
        step for step in job.get("steps", [])
        if step.get("uses", "").startswith("actions/setup-python")
    ]
    assert setup_steps, "fehlender actions/setup-python-Schritt"
    assert any(
        step.get("with", {}).get("python-version") == "3.12"
        for step in setup_steps
    )


def test_ci_workflow_has_install_and_pytest_steps():
    workflow = _load_workflow()
    steps = workflow["jobs"]["pytest"]["steps"]
    commands = " ".join(step.get("run", "") for step in steps)
    assert "pip install" in commands
    assert "pytest" in commands
    assert "--collect-only" in commands
