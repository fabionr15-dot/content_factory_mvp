"""Integration tests for content_factory CLI commands."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from content_factory.cli import app


@pytest.fixture
def runner() -> CliRunner:
    """Create a CLI runner for testing."""
    return CliRunner()


@pytest.fixture
def example_profile_path() -> Path:
    """Path to the example profile."""
    repo = Path(__file__).resolve().parents[1]
    return repo / "examples" / "client_profile_landscaper_cyprus.json"


class TestRunCommand:
    """Tests for the 'run' CLI command."""

    def test_run_produces_output(
        self, runner: CliRunner, example_profile_path: Path, tmp_path: Path
    ) -> None:
        """run command produces output directory."""
        result = runner.invoke(
            app,
            [
                "run",
                "--profile",
                str(example_profile_path),
                "--out",
                str(tmp_path),
                "--run-id",
                "20251231_120000Z",
            ],
        )
        assert result.exit_code == 0
        # Output path should be printed
        assert "cy_landscaper_premium_01" in result.stdout
        assert "20251231_120000Z" in result.stdout

    def test_run_creates_expected_files(
        self, runner: CliRunner, example_profile_path: Path, tmp_path: Path
    ) -> None:
        """run command creates expected output files."""
        runner.invoke(
            app,
            [
                "run",
                "--profile",
                str(example_profile_path),
                "--out",
                str(tmp_path),
                "--run-id",
                "20251231_120000Z",
            ],
        )
        out_dir = tmp_path / "cy_landscaper_premium_01" / "20251231_120000Z"

        assert (out_dir / "blog.html").exists()
        assert (out_dir / "meta.json").exists()
        assert (out_dir / "social_pack.json").exists()
        assert (out_dir / "image_prompts.txt").exists()
        assert (out_dir / "sources.md").exists()
        assert (out_dir / "run_metadata.json").exists()

    def test_run_with_fixed_run_id(
        self, runner: CliRunner, example_profile_path: Path, tmp_path: Path
    ) -> None:
        """run command uses fixed run_id when provided."""
        fixed_run_id = "FIXED_RUN_ID_123"
        result = runner.invoke(
            app,
            [
                "run",
                "--profile",
                str(example_profile_path),
                "--out",
                str(tmp_path),
                "--run-id",
                fixed_run_id,
            ],
        )
        assert result.exit_code == 0
        assert fixed_run_id in result.stdout

    def test_run_without_profile_fails(self, runner: CliRunner, tmp_path: Path) -> None:
        """run command fails without --profile option."""
        result = runner.invoke(app, ["run", "--out", str(tmp_path)])
        assert result.exit_code != 0

    def test_run_with_invalid_profile_fails(self, runner: CliRunner, tmp_path: Path) -> None:
        """run command fails with non-existent profile."""
        result = runner.invoke(
            app,
            ["run", "--profile", "/nonexistent/profile.json", "--out", str(tmp_path)],
        )
        assert result.exit_code != 0


class TestBatchCommand:
    """Tests for the 'batch' CLI command."""

    @pytest.fixture
    def profiles_dir(self, tmp_path: Path) -> Path:
        """Create a directory with test profiles."""
        profiles = tmp_path / "profiles"
        profiles.mkdir()

        # Create a valid profile with enough keywords to satisfy schema
        profile_data = {
            "version": "1.0",
            "client_id": "batch_test_client",
            "brand": {"name": "Batch Test", "voice": "professional", "language": "en"},
            "business": {
                "industry": "landscaping",
                "service_area": "Test Area",
                "offers": ["service"],
                "differentiators": [],
            },
            "seo": {
                "primary_topics": ["testing", "landscaping", "gardening"],
                "avoid_claims": True,
            },
            "publishing": {
                "canonical_base_url": "https://example.com",
                "contact_cta": "Contact us!",
            },
        }
        (profiles / "test_profile.json").write_text(json.dumps(profile_data))

        return profiles

    def test_batch_processes_profiles(
        self, runner: CliRunner, profiles_dir: Path, tmp_path: Path
    ) -> None:
        """batch command processes all profiles in directory."""
        out_dir = tmp_path / "output"
        result = runner.invoke(
            app,
            [
                "batch",
                "--profiles-dir",
                str(profiles_dir),
                "--out",
                str(out_dir),
                "--run-id",
                "BATCH_TEST",
            ],
        )
        assert result.exit_code == 0
        assert "Batch completed" in result.stdout

    def test_batch_reports_ok_count(
        self, runner: CliRunner, profiles_dir: Path, tmp_path: Path
    ) -> None:
        """batch command reports number of successful runs."""
        out_dir = tmp_path / "output"
        result = runner.invoke(
            app,
            [
                "batch",
                "--profiles-dir",
                str(profiles_dir),
                "--out",
                str(out_dir),
                "--run-id",
                "BATCH_TEST",
            ],
        )
        assert "ok=1" in result.stdout

    def test_batch_without_profiles_dir_fails(
        self, runner: CliRunner, tmp_path: Path
    ) -> None:
        """batch command fails without --profiles-dir option."""
        result = runner.invoke(app, ["batch", "--out", str(tmp_path)])
        assert result.exit_code != 0


class TestAppHelp:
    """Tests for CLI help and basic functionality."""

    def test_no_args_shows_help(self, runner: CliRunner) -> None:
        """Running without args shows help."""
        result = runner.invoke(app, [])
        # no_args_is_help=True shows help (may have non-zero exit code)
        assert "run" in result.stdout or "batch" in result.stdout

    def test_help_flag(self, runner: CliRunner) -> None:
        """--help flag shows help."""
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        assert "run" in result.stdout
        assert "batch" in result.stdout

    def test_run_help(self, runner: CliRunner) -> None:
        """run --help shows command help."""
        result = runner.invoke(app, ["run", "--help"])
        assert result.exit_code == 0
        assert "--profile" in result.stdout
        assert "--out" in result.stdout

    def test_batch_help(self, runner: CliRunner) -> None:
        """batch --help shows command help."""
        result = runner.invoke(app, ["batch", "--help"])
        assert result.exit_code == 0
        assert "--profiles-dir" in result.stdout
        assert "--out" in result.stdout
