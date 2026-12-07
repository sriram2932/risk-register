"""Tests for the CLI: every command, happy path and error cases."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from risk_register.cli import main

SAMPLE = "data/sample_register.json"


def run_cli(*args):
    return main(list(args))


def test_cli_list_worst_first(register_path, capsys):
    assert run_cli("list", str(register_path)) == 0
    out = capsys.readouterr().out
    lines = out.splitlines()
    assert lines[0].startswith("R-01  20 Extreme")
    assert "R-05" not in out  # closed risks are left out by default


def test_cli_list_all_includes_closed(register_path, capsys):
    assert run_cli("list", str(register_path), "--all") == 0
    assert "R-05" in capsys.readouterr().out


def test_cli_list_filter_by_band(register_path, capsys):
    assert run_cli("list", str(register_path), "--band", "Extreme") == 0
    out = capsys.readouterr().out
    assert "R-01" in out
    assert "R-02" not in out


def test_cli_list_filter_by_category(register_path, capsys):
    assert run_cli("list", str(register_path), "--category", "Environment") == 0
    out = capsys.readouterr().out
    assert "R-01" in out and "R-03" in out
    assert "R-02" not in out


def test_cli_list_no_match(register_path, capsys):
    assert run_cli("list", str(register_path), "--band", "Low",
                   "--category", "Safety") == 0
    assert "no risks match" in capsys.readouterr().out


def test_cli_add_assigns_next_id(tmp_path, register_path):
    target = tmp_path / "copy.json"
    target.write_text(register_path.read_text(), encoding="utf-8")
    assert run_cli("add", str(target), "--title", "New risk",
                   "--category", "Cost", "--likelihood", "2",
                   "--impact", "2", "--owner", "QS") == 0
    data = json.loads(target.read_text())
    assert data["risks"][-1]["id"] == "R-06"
    assert data["risks"][-1]["score"] == 4


def test_cli_add_rejects_bad_rating(tmp_path, register_path, capsys):
    target = tmp_path / "copy.json"
    target.write_text(register_path.read_text(), encoding="utf-8")
    assert run_cli("add", str(target), "--title", "Bad",
                   "--category", "Cost", "--likelihood", "6",
                   "--impact", "2") == 2
    assert "error" in capsys.readouterr().err


def test_cli_add_rejects_bad_category(tmp_path, register_path):
    target = tmp_path / "copy.json"
    target.write_text(register_path.read_text(), encoding="utf-8")
    with pytest.raises(SystemExit):
        run_cli("add", str(target), "--title", "Bad", "--category", "Legal",
                "--likelihood", "2", "--impact", "2")


def test_cli_update_changes_score_and_status(tmp_path, register_path):
    target = tmp_path / "copy.json"
    target.write_text(register_path.read_text(), encoding="utf-8")
    assert run_cli("update", str(target), "R-03", "--likelihood", "5",
                   "--impact", "5", "--status", "mitigating") == 0
    data = json.loads(target.read_text())
    risk = [r for r in data["risks"] if r["id"] == "R-03"][0]
    assert risk["score"] == 25
    assert risk["band"] == "Extreme"
    assert risk["status"] == "mitigating"


def test_cli_update_unknown_id(tmp_path, register_path, capsys):
    target = tmp_path / "copy.json"
    target.write_text(register_path.read_text(), encoding="utf-8")
    assert run_cli("update", str(target), "R-99", "--status", "closed") == 2
    assert "no risk with id R-99" in capsys.readouterr().err


def test_cli_update_nothing_to_change(tmp_path, register_path, capsys):
    target = tmp_path / "copy.json"
    target.write_text(register_path.read_text(), encoding="utf-8")
    assert run_cli("update", str(target), "R-01") == 2
    assert "nothing to change" in capsys.readouterr().out


def test_cli_close(tmp_path, register_path, capsys):
    target = tmp_path / "copy.json"
    target.write_text(register_path.read_text(), encoding="utf-8")
    assert run_cli("close", str(target), "R-02") == 0
    assert "closed R-02" in capsys.readouterr().out
    data = json.loads(target.read_text())
    risk = [r for r in data["risks"] if r["id"] == "R-02"][0]
    assert risk["status"] == "closed"


def test_cli_matrix(register_path, capsys):
    assert run_cli("matrix", str(register_path)) == 0
    out = capsys.readouterr().out
    assert "Risk matrix" in out
    assert "E1" in out


def test_cli_top(tmp_path, register_path, capsys):
    assert run_cli("top", str(register_path), "--n", "2") == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 2
    assert lines[0].startswith("R-01")


def test_cli_top_rejects_zero(tmp_path, register_path, capsys):
    assert run_cli("top", str(register_path), "--n", "0") == 2
    assert "error" in capsys.readouterr().err


def test_cli_report_text(register_path, capsys):
    assert run_cli("report", str(register_path)) == 0
    out = capsys.readouterr().out
    assert "Risk report: Test project" in out


def test_cli_report_markdown(tmp_path, register_path, capsys):
    out_file = tmp_path / "report.md"
    assert run_cli("report", str(register_path), "--markdown", str(out_file)) == 0
    assert "# Risk report: Test project" in out_file.read_text()
    assert "wrote Markdown report" in capsys.readouterr().out


def test_cli_report_json(tmp_path, register_path):
    out_file = tmp_path / "report.json"
    assert run_cli("report", str(register_path), "--json", str(out_file)) == 0
    data = json.loads(out_file.read_text())
    assert data["risks"][0]["id"] == "R-01"


def test_cli_missing_register(capsys):
    with pytest.raises(SystemExit) as excinfo:
        run_cli("list", "does-not-exist.json")
    assert excinfo.value.code == 2
    assert "not found" in capsys.readouterr().err


def test_cli_init_empty(tmp_path):
    target = tmp_path / "new.json"
    assert run_cli("init", str(target), "--project", "My job") == 0
    data = json.loads(target.read_text())
    assert data["project"] == "My job"
    assert data["risks"] == []


def test_cli_init_refuses_existing(tmp_path, register_path, capsys):
    assert run_cli("init", str(register_path)) == 2
    assert "already exists" in capsys.readouterr().err


def test_cli_init_from_sample(tmp_path):
    target = tmp_path / "from-sample.json"
    assert run_cli("init", str(target), "--sample") == 0
    data = json.loads(target.read_text())
    assert len(data["risks"]) == 18
    assert data["risks"][0]["id"] == "R-01"


def test_module_runs_as_script(register_path):
    repo_root = Path(__file__).resolve().parent.parent
    result = subprocess.run(
        [sys.executable, "-m", "risk_register", "top", str(register_path), "--n", "1"],
        capture_output=True, text=True, cwd=str(repo_root),
    )
    assert result.returncode == 0
    assert result.stdout.startswith("R-01  20 Extreme")
