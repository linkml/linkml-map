"""Integration tests for CLI with tabular (TSV/CSV) input."""

import csv
import json
import os
from pathlib import Path

import pytest
import yaml
from click.testing import CliRunner

from linkml_map.cli.cli import main

# Test data directory
TABULAR_TEST_DIR = Path(__file__).parent.parent / "input" / "examples" / "tabular"
TABULAR_DATA_DIR = TABULAR_TEST_DIR / "data"
TABULAR_SOURCE_SCHEMA = TABULAR_TEST_DIR / "source" / "person_flat.yaml"
TABULAR_TRANSFORM = TABULAR_TEST_DIR / "transform" / "person_to_agent.transform.yaml"


@pytest.fixture
def runner() -> CliRunner:
    """Command line interface test runner."""
    return CliRunner()


@pytest.fixture
def sample_tsv_data(tmp_path: Path) -> Path:
    """Create sample TSV data file."""
    tsv_path = tmp_path / "Person.tsv"
    content = "id\tname\tprimary_email\tage_in_years\tgender\n"
    content += "P:001\tAlice\talice@example.com\t30\tcisgender woman\n"
    content += "P:002\tBob\tbob@example.com\t25\tcisgender man\n"
    tsv_path.write_text(content)
    return tsv_path


@pytest.fixture
def sample_csv_data(tmp_path: Path) -> Path:
    """Create sample CSV data file."""
    csv_path = tmp_path / "Person.csv"
    content = "id,name,primary_email,age_in_years,gender\n"
    content += "P:003,Charlie,charlie@example.com,35,cisgender man\n"
    csv_path.write_text(content)
    return csv_path


@pytest.fixture
def sample_schema(tmp_path: Path) -> Path:
    """Create sample schema file."""
    schema_path = tmp_path / "schema.yaml"
    schema = {
        "id": "https://example.org/test",
        "name": "test",
        "prefixes": {"linkml": "https://w3id.org/linkml/"},
        "imports": ["linkml:types"],
        "default_range": "string",
        "classes": {
            "Person": {
                "attributes": {
                    "id": {"identifier": True},
                    "name": {},
                    "primary_email": {},
                    "age_in_years": {"range": "integer"},
                    "gender": {},
                }
            }
        },
    }
    schema_path.write_text(yaml.dump(schema))
    return schema_path


@pytest.fixture
def sample_transform(tmp_path: Path) -> Path:
    """Create sample transformation spec."""
    transform_path = tmp_path / "transform.yaml"
    transform = {
        "id": "test-transform",
        "class_derivations": {
            "Agent": {
                "populated_from": "Person",
                "slot_derivations": {
                    "id": {},
                    "label": {"populated_from": "name"},
                    "email": {"populated_from": "primary_email"},
                    "age": {"expr": "str({age_in_years}) + ' years'"},
                },
            }
        },
    }
    transform_path.write_text(yaml.dump(transform))
    return transform_path


class TestMapDataTsv:
    """Tests for map-data command with TSV input."""

    def test_tsv_input_yaml_output(
        self,
        runner: CliRunner,
        sample_tsv_data: Path,
        sample_schema: Path,
        sample_transform: Path,
    ) -> None:
        """Test TSV input with default YAML output."""
        result = runner.invoke(
            main,
            [
                "map-data",
                "-T",
                str(sample_transform),
                "-s",
                str(sample_schema),
                "--source-type",
                "Person",
                str(sample_tsv_data),
            ],
        )
        assert result.exit_code == 0
        # Output should contain transformed data
        assert "label: Alice" in result.stdout
        assert "label: Bob" in result.stdout

    def test_tsv_input_jsonl_output(
        self,
        runner: CliRunner,
        sample_tsv_data: Path,
        sample_schema: Path,
        sample_transform: Path,
    ) -> None:
        """Test TSV input with JSONL output."""
        result = runner.invoke(
            main,
            [
                "map-data",
                "-T",
                str(sample_transform),
                "-s",
                str(sample_schema),
                "--source-type",
                "Person",
                "-f",
                "jsonl",
                str(sample_tsv_data),
            ],
        )
        assert result.exit_code == 0
        lines = [line for line in result.stdout.strip().split("\n") if line]
        assert len(lines) == 2  # Two rows in TSV
        # Each line should be valid JSON
        for line in lines:
            obj = json.loads(line)
            assert "id" in obj
            assert "label" in obj

    def test_tsv_string_id_not_numerically_coerced(
        self,
        runner: CliRunner,
        tmp_path: Path,
        sample_schema: Path,
        sample_transform: Path,
    ) -> None:
        """A numeric-looking string id keeps its leading zeros end-to-end.

        Without schema-aware loading, pandas-style inference coerces "00123"
        to the int 123, losing the leading zeros and breaking downstream lookups.
        """
        tsv_path = tmp_path / "Person.tsv"
        tsv_path.write_text(
            "id\tname\tprimary_email\tage_in_years\tgender\n00123\tAlice\talice@example.com\t30\tcisgender woman\n"
        )
        result = runner.invoke(
            main,
            [
                "map-data",
                "-T",
                str(sample_transform),
                "-s",
                str(sample_schema),
                "--source-type",
                "Person",
                "-f",
                "jsonl",
                str(tsv_path),
            ],
        )
        assert result.exit_code == 0
        obj = json.loads(result.stdout.strip())
        assert obj["id"] == "00123"

    def test_tsv_input_tsv_output(
        self,
        runner: CliRunner,
        sample_tsv_data: Path,
        sample_schema: Path,
        sample_transform: Path,
    ) -> None:
        """Test TSV input with TSV output."""
        result = runner.invoke(
            main,
            [
                "map-data",
                "-T",
                str(sample_transform),
                "-s",
                str(sample_schema),
                "--source-type",
                "Person",
                "-f",
                "tsv",
                str(sample_tsv_data),
            ],
        )
        assert result.exit_code == 0
        lines = result.stdout.strip().split("\n")
        assert len(lines) == 3  # Header + 2 data rows
        # Check header
        assert "id" in lines[0]
        assert "label" in lines[0]
        # Check tab separation
        assert "\t" in lines[0]


class TestMapDataCsv:
    """Tests for map-data command with CSV input."""

    def test_csv_input_json_output(
        self,
        runner: CliRunner,
        sample_csv_data: Path,
        sample_schema: Path,
        sample_transform: Path,
    ) -> None:
        """Test CSV input with JSON output."""
        result = runner.invoke(
            main,
            [
                "map-data",
                "-T",
                str(sample_transform),
                "-s",
                str(sample_schema),
                "--source-type",
                "Person",
                "-f",
                "json",
                str(sample_csv_data),
            ],
        )
        assert result.exit_code == 0
        data = json.loads(result.stdout)
        assert len(data) == 1
        assert data[0]["label"] == "Charlie"

    def test_csv_input_csv_output(
        self,
        runner: CliRunner,
        sample_csv_data: Path,
        sample_schema: Path,
        sample_transform: Path,
    ) -> None:
        """Test CSV input with CSV output."""
        result = runner.invoke(
            main,
            [
                "map-data",
                "-T",
                str(sample_transform),
                "-s",
                str(sample_schema),
                "--source-type",
                "Person",
                "-f",
                "csv",
                str(sample_csv_data),
            ],
        )
        assert result.exit_code == 0
        lines = result.stdout.strip().split("\n")
        assert len(lines) == 2  # Header + 1 data row
        # Check comma separation
        assert "," in lines[0]


class TestMapDataDirectory:
    """Tests for map-data command with directory input."""

    def test_directory_input(
        self,
        runner: CliRunner,
        sample_schema: Path,
        sample_transform: Path,
        tmp_path: Path,
    ) -> None:
        """Test directory input with multiple files."""
        # Create data directory
        data_dir = tmp_path / "data"
        data_dir.mkdir()

        # Create Person.tsv
        person_tsv = data_dir / "Person.tsv"
        person_tsv.write_text("id\tname\tprimary_email\tage_in_years\tgender\n")
        person_tsv.write_text(person_tsv.read_text() + "P:001\tAlice\talice@example.com\t30\tcisgender woman\n")

        result = runner.invoke(
            main,
            [
                "map-data",
                "-T",
                str(sample_transform),
                "-s",
                str(sample_schema),
                "-f",
                "jsonl",
                str(data_dir),
            ],
        )
        assert result.exit_code == 0
        lines = [line for line in result.stdout.strip().split("\n") if line]
        assert len(lines) >= 1


class TestMapDataOutputFile:
    """Tests for map-data command with output file."""

    def test_output_to_file(
        self,
        runner: CliRunner,
        sample_tsv_data: Path,
        sample_schema: Path,
        sample_transform: Path,
        tmp_path: Path,
    ) -> None:
        """Test writing output to a file."""
        output_file = tmp_path / "output.jsonl"
        result = runner.invoke(
            main,
            [
                "map-data",
                "-T",
                str(sample_transform),
                "-s",
                str(sample_schema),
                "--source-type",
                "Person",
                "-o",
                str(output_file),
                str(sample_tsv_data),
            ],
        )
        assert result.exit_code == 0
        assert output_file.exists()
        content = output_file.read_text()
        # Should have JSONL content (inferred from .jsonl extension)
        lines = [line for line in content.strip().split("\n") if line]
        assert len(lines) == 2

    def test_output_format_inferred_from_extension(
        self,
        runner: CliRunner,
        sample_tsv_data: Path,
        sample_schema: Path,
        sample_transform: Path,
        tmp_path: Path,
    ) -> None:
        """Test that output format is inferred from file extension."""
        output_file = tmp_path / "output.json"
        result = runner.invoke(
            main,
            [
                "map-data",
                "-T",
                str(sample_transform),
                "-s",
                str(sample_schema),
                "--source-type",
                "Person",
                "-o",
                str(output_file),
                str(sample_tsv_data),
            ],
        )
        assert result.exit_code == 0
        content = output_file.read_text()
        # Should be valid JSON array
        data = json.loads(content)
        assert len(data) == 2

    def test_tsv_output_pads_heterogeneous_records(
        self,
        runner: CliRunner,
        sample_schema: Path,
        tmp_path: Path,
    ) -> None:
        """Single-output TSV to a file produces a well-formed table when records
        have different keys.

        The first record omits ``email`` (blank source cell) while the second has it,
        so the tabular writer discovers ``email`` late and the file is rewritten with
        the full header and the first row padded. Column order in the output is not
        asserted (it varies by environment and is only cosmetic); the header set,
        row width, and per-column values are what matter.
        """
        transform_path = tmp_path / "transform.yaml"
        transform_path.write_text(
            yaml.dump(
                {
                    "id": "test-transform",
                    "class_derivations": {
                        "Agent": {
                            "populated_from": "Person",
                            "slot_derivations": {
                                "id": {},
                                "label": {"populated_from": "name"},
                                "email": {"populated_from": "primary_email"},
                            },
                        }
                    },
                }
            )
        )
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        # Row 1 leaves primary_email blank -> the derived object omits ``email``.
        (data_dir / "Person.tsv").write_text(
            "id\tname\tprimary_email\tage_in_years\tgender\n"
            "P:001\tAlice\t\t30\tcisgender woman\n"
            "P:002\tBob\tbob@example.com\t25\tcisgender man\n"
        )
        output_file = tmp_path / "output.tsv"
        result = runner.invoke(
            main,
            [
                "map-data",
                "-T",
                str(transform_path),
                "-s",
                str(sample_schema),
                "-f",
                "tsv",
                "-o",
                str(output_file),
                str(data_dir),
            ],
        )
        assert result.exit_code == 0

        reader = csv.DictReader(output_file.read_text().splitlines(), delimiter="\t")
        assert set(reader.fieldnames) == {"id", "label", "email"}  # email discovered late
        rows = {row["id"]: row for row in reader}
        assert rows.keys() == {"P:001", "P:002"}
        # First row was padded for the missing email; every row is full width.
        assert rows["P:001"]["label"] == "Alice"
        assert rows["P:001"]["email"] == ""
        assert rows["P:002"]["label"] == "Bob"
        assert rows["P:002"]["email"] == "bob@example.com"


def test_additional_output_tsv_and_json(
    runner: CliRunner,
    sample_tsv_data: Path,
    sample_schema: Path,
    sample_transform: Path,
    tmp_path: Path,
) -> None:
    """Test writing primary JSONL to file plus additional TSV and JSON outputs."""
    primary = tmp_path / "primary.jsonl"
    extra_tsv = tmp_path / "extra.tsv"
    extra_json = tmp_path / "extra.json"
    result = runner.invoke(
        main,
        [
            "map-data",
            "-T",
            str(sample_transform),
            "-s",
            str(sample_schema),
            "--source-type",
            "Person",
            "-o",
            str(primary),
            "-O",
            str(extra_tsv),
            "-O",
            str(extra_json),
            str(sample_tsv_data),
        ],
    )
    assert result.exit_code == 0, result.stderr

    # Primary JSONL
    jsonl_lines = [line for line in primary.read_text().strip().split("\n") if line]
    assert len(jsonl_lines) == 2
    for line in jsonl_lines:
        obj = json.loads(line)
        assert "id" in obj

    # Additional TSV
    tsv_lines = extra_tsv.read_text().strip().split("\n")
    assert len(tsv_lines) == 3  # header + 2 rows
    assert "\t" in tsv_lines[0]

    # Additional JSON
    json_data = json.loads(extra_json.read_text())
    assert len(json_data) == 2


def test_additional_output_format_inferred(
    runner: CliRunner,
    sample_tsv_data: Path,
    sample_schema: Path,
    sample_transform: Path,
    tmp_path: Path,
) -> None:
    """Test that format is correctly inferred from extension for -O."""
    extra_jsonl = tmp_path / "out.jsonl"
    result = runner.invoke(
        main,
        [
            "map-data",
            "-T",
            str(sample_transform),
            "-s",
            str(sample_schema),
            "--source-type",
            "Person",
            "-f",
            "yaml",
            "-O",
            str(extra_jsonl),
            str(sample_tsv_data),
        ],
    )
    assert result.exit_code == 0, result.stderr

    # stdout should have YAML
    assert "label:" in result.stdout

    # Additional JSONL file
    jsonl_lines = [line for line in extra_jsonl.read_text().strip().split("\n") if line]
    assert len(jsonl_lines) == 2
    for line in jsonl_lines:
        json.loads(line)  # should not raise


def test_additional_output_stdout_primary(
    runner: CliRunner,
    sample_tsv_data: Path,
    sample_schema: Path,
    sample_transform: Path,
    tmp_path: Path,
) -> None:
    """Test -O with primary output going to stdout (no -o)."""
    extra_json = tmp_path / "extra.json"
    result = runner.invoke(
        main,
        [
            "map-data",
            "-T",
            str(sample_transform),
            "-s",
            str(sample_schema),
            "--source-type",
            "Person",
            "-f",
            "jsonl",
            "-O",
            str(extra_json),
            str(sample_tsv_data),
        ],
    )
    assert result.exit_code == 0, result.stderr

    # stdout should have JSONL
    stdout_lines = [line for line in result.stdout.strip().split("\n") if line]
    assert len(stdout_lines) == 2

    # Additional JSON file
    json_data = json.loads(extra_json.read_text())
    assert len(json_data) == 2


class TestMapDataWithExistingTestData:
    """Tests using the existing test fixtures."""

    def test_with_tabular_test_fixtures(self, runner: CliRunner) -> None:
        """Test with the tabular test fixtures in the repo."""
        if not TABULAR_TEST_DIR.exists():
            pytest.skip("Tabular test fixtures not found")

        tsv_file = TABULAR_DATA_DIR / "Person.tsv"
        if not tsv_file.exists():
            pytest.skip("Person.tsv not found")

        result = runner.invoke(
            main,
            [
                "map-data",
                "-T",
                str(TABULAR_TRANSFORM),
                "-s",
                str(TABULAR_SOURCE_SCHEMA),
                "--source-type",
                "Person",
                "-f",
                "jsonl",
                str(tsv_file),
            ],
        )
        assert result.exit_code == 0
        lines = [line for line in result.stdout.strip().split("\n") if line]
        assert len(lines) >= 1
        # Verify content
        first = json.loads(lines[0])
        assert "id" in first
        assert "label" in first


class TestTransformSpecEngine:
    """Tests verifying the CLI uses transform_spec engine correctly.

    These cover the bugs from issue #155: multiple derivations sharing
    the same populated_from, and extra data files with no derivation.
    """

    def test_multiple_derivations_same_populated_from(
        self,
        runner: CliRunner,
        sample_schema: Path,
        tmp_path: Path,
    ) -> None:
        """Two class_derivations with the same populated_from should both produce output."""
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        (data_dir / "Person.tsv").write_text(
            "id\tname\tprimary_email\tage_in_years\tgender\nP:001\tAlice\talice@example.com\t30\tcisgender woman\n"
        )

        transform_path = tmp_path / "transform.yaml"
        transform = {
            "id": "multi-deriv",
            "class_derivations": {
                "NameRecord": {
                    "populated_from": "Person",
                    "slot_derivations": {
                        "id": {},
                        "label": {"populated_from": "name"},
                    },
                },
                "EmailRecord": {
                    "populated_from": "Person",
                    "slot_derivations": {
                        "id": {},
                        "email": {"populated_from": "primary_email"},
                    },
                },
            },
        }
        transform_path.write_text(yaml.dump(transform))

        result = runner.invoke(
            main,
            [
                "map-data",
                "-T",
                str(transform_path),
                "-s",
                str(sample_schema),
                "-f",
                "jsonl",
                str(data_dir),
            ],
        )
        assert result.exit_code == 0, result.stderr
        lines = [line for line in result.stdout.strip().split("\n") if line]
        # One row from each derivation = 2 output lines
        assert len(lines) == 2
        objs = [json.loads(line) for line in lines]
        # Both derivations should produce output (order depends on YAML dict ordering)
        labels = [o.get("label") for o in objs]
        emails = [o.get("email") for o in objs]
        assert "Alice" in labels
        assert "alice@example.com" in emails

    def test_extra_data_files_skipped(
        self,
        runner: CliRunner,
        sample_schema: Path,
        sample_transform: Path,
        tmp_path: Path,
    ) -> None:
        """Data files with no matching derivation should be silently skipped."""
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        (data_dir / "Person.tsv").write_text(
            "id\tname\tprimary_email\tage_in_years\tgender\nP:001\tAlice\talice@example.com\t30\tcisgender woman\n"
        )
        # Extra file with no matching class_derivation
        (data_dir / "Organization.tsv").write_text("id\tname\nO:001\tAcme Corp\n")

        result = runner.invoke(
            main,
            [
                "map-data",
                "-T",
                str(sample_transform),
                "-s",
                str(sample_schema),
                "-f",
                "jsonl",
                str(data_dir),
            ],
        )
        assert result.exit_code == 0, result.stderr
        lines = [line for line in result.stdout.strip().split("\n") if line]
        # Only Person rows should appear (Organization is ignored)
        assert len(lines) == 1
        obj = json.loads(lines[0])
        assert obj["label"] == "Alice"


class TestContinueOnError:
    """Tests for --continue-on-error flag."""

    def test_error_without_flag_fails(
        self,
        runner: CliRunner,
        sample_schema: Path,
        tmp_path: Path,
    ) -> None:
        """Without --continue-on-error, a bad expr causes non-zero exit."""
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        (data_dir / "Person.tsv").write_text(
            "id\tname\tprimary_email\tage_in_years\tgender\nP:001\tAlice\talice@example.com\t30\tcisgender woman\n"
        )
        transform_path = tmp_path / "bad_transform.yaml"
        transform = {
            "id": "bad-transform",
            "class_derivations": {
                "Agent": {
                    "populated_from": "Person",
                    "slot_derivations": {
                        "id": {},
                        "bad": {"expr": "1 / 0"},
                    },
                }
            },
        }
        transform_path.write_text(yaml.dump(transform))

        result = runner.invoke(
            main,
            [
                "map-data",
                "-T",
                str(transform_path),
                "-s",
                str(sample_schema),
                "-f",
                "jsonl",
                str(data_dir),
            ],
        )
        assert result.exit_code == 2

    def test_continue_on_error_reports_and_exits_1(
        self,
        runner: CliRunner,
        sample_schema: Path,
        tmp_path: Path,
    ) -> None:
        """With --continue-on-error, errors are reported to stderr and exit code is 1."""
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        (data_dir / "Person.tsv").write_text(
            "id\tname\tprimary_email\tage_in_years\tgender\n"
            "P:001\tAlice\talice@example.com\t30\tcisgender woman\n"
            "P:002\tBob\tbob@example.com\t25\tcisgender man\n"
        )
        transform_path = tmp_path / "bad_transform.yaml"
        transform = {
            "id": "bad-transform",
            "class_derivations": {
                "Agent": {
                    "populated_from": "Person",
                    "slot_derivations": {
                        "id": {},
                        "bad": {"expr": "1 / 0"},
                    },
                }
            },
        }
        transform_path.write_text(yaml.dump(transform))

        result = runner.invoke(
            main,
            [
                "map-data",
                "-T",
                str(transform_path),
                "-s",
                str(sample_schema),
                "-f",
                "jsonl",
                "--continue-on-error",
                str(data_dir),
            ],
        )
        assert result.exit_code == 1
        # Error summary should be in stderr
        assert "2 transformation error(s)" in result.stderr
        assert "slot_derivation=bad" in result.stderr

    def test_continue_on_error_no_errors_exits_0(
        self,
        runner: CliRunner,
        sample_schema: Path,
        sample_transform: Path,
        sample_tsv_data: Path,
    ) -> None:
        """With --continue-on-error and no errors, exit code is 0."""
        result = runner.invoke(
            main,
            [
                "map-data",
                "-T",
                str(sample_transform),
                "-s",
                str(sample_schema),
                "-f",
                "jsonl",
                "--continue-on-error",
                str(sample_tsv_data),
            ],
        )
        assert result.exit_code == 0
        lines = [line for line in result.stdout.strip().split("\n") if line]
        assert len(lines) == 2

    @pytest.mark.skipif(not os.path.exists("/dev/full"), reason="requires /dev/full device")
    def test_reported_error_survives_output_crash(
        self,
        runner: CliRunner,
        sample_schema: Path,
        tmp_path: Path,
    ) -> None:
        """A row error reported before a hard mid-stream crash survives, and the crash surfaces.

        Uses /dev/full so the write fails with OSError after a row-level
        TransformationError has already been printed. The error must not be lost
        behind the crash, and the OSError must still propagate.
        """
        data_dir = tmp_path / "data"
        data_dir.mkdir()
        # Row 1 divides by zero (reported error); row 2 transforms, and writing it
        # to /dev/full triggers the OSError (it is not actually persisted).
        (data_dir / "Person.tsv").write_text(
            "id\tname\tprimary_email\tage_in_years\tgender\n"
            "P:001\tAlice\talice@example.com\t0\tcisgender woman\n"
            "P:002\tBob\tbob@example.com\t25\tcisgender man\n"
        )
        transform_path = tmp_path / "ratio_transform.yaml"
        transform = {
            "id": "ratio-transform",
            "class_derivations": {
                "Agent": {
                    "populated_from": "Person",
                    "slot_derivations": {
                        "id": {},
                        "ratio": {"expr": "100 / {age_in_years}"},
                    },
                }
            },
        }
        transform_path.write_text(yaml.dump(transform))

        result = runner.invoke(
            main,
            [
                "map-data",
                "-T",
                str(transform_path),
                "-s",
                str(sample_schema),
                "-f",
                "jsonl",
                "--continue-on-error",
                "-o",
                "/dev/full",
                str(data_dir),
            ],
        )
        # The row error was printed as it occurred, so it survives the crash...
        assert "slot_derivation=ratio" in result.stderr
        # ...and the hard crash still surfaces rather than being masked.
        assert result.exit_code == 2
        assert isinstance(result.exception.__cause__, OSError)


@pytest.fixture
def people_tsv(sample_tsv_data: Path) -> Path:
    """The sample Person rows in a file not named after the class."""
    return sample_tsv_data.rename(sample_tsv_data.with_name("people.tsv"))


def test_source_type_names_single_file_rows(
    runner: CliRunner, people_tsv: Path, sample_schema: Path, sample_transform: Path
) -> None:
    """``--source-type`` says which class a single file holds, whatever the file is called."""
    result = runner.invoke(
        main,
        [
            "map-data",
            "-T",
            str(sample_transform),
            "-s",
            str(sample_schema),
            "--source-type",
            "Person",
            "-f",
            "jsonl",
            str(people_tsv),
        ],
    )
    assert result.exit_code == 0, result.output
    rows = [json.loads(line) for line in result.stdout.splitlines()]
    assert [(r["label"], r["age"]) for r in rows] == [("Alice", "30 years"), ("Bob", "25 years")]


def test_no_data_for_any_class_derivation_fails(
    runner: CliRunner, people_tsv: Path, sample_schema: Path, sample_transform: Path
) -> None:
    """A file no class derivation reads from fails the run instead of writing nothing."""
    result = runner.invoke(
        main, ["map-data", "-T", str(sample_transform), "-s", str(sample_schema), "-f", "jsonl", str(people_tsv)]
    )
    assert result.exit_code == 2
    assert "expected one of ['Person'], found ['people']" in result.stderr


def test_error_that_stops_the_run_exits_2_with_continue_on_error(
    runner: CliRunner, people_tsv: Path, sample_schema: Path, sample_transform: Path
) -> None:
    """``--continue-on-error`` tolerates failed rows, so a run that never finished must not exit with their code."""
    result = runner.invoke(
        main,
        [
            "map-data",
            "-T",
            str(sample_transform),
            "-s",
            str(sample_schema),
            "-f",
            "jsonl",
            "--continue-on-error",
            str(people_tsv),
        ],
    )
    assert result.exit_code == 2
    assert "Traceback" in result.stderr


def test_reported_error_exits_2(
    runner: CliRunner, people_tsv: Path, sample_schema: Path, sample_transform: Path
) -> None:
    """An error ``map-data`` reports itself stops the run too, so it gets the same code as a crash."""
    result = runner.invoke(
        main,
        [
            "map-data",
            "-T",
            str(sample_transform),
            "-s",
            str(sample_schema),
            "--entity",
            "NoSuchClass",
            str(people_tsv),
        ],
    )
    assert result.exit_code == 2
    assert "did not match any class_derivation" in result.stderr
    assert "Traceback" not in result.stderr
