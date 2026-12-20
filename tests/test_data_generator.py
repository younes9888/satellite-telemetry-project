import importlib.util
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import pytest


# Load data-generator.py (its filename contains a hyphen)
PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = PROJECT_ROOT / "data-generator.py"

spec = importlib.util.spec_from_file_location("data_generator", MODULE_PATH)
generator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(generator)


def make_record(satellite_id="SAT-001", sequence=1):
    timestamp = datetime(2026, 12, 17, 12, 0, tzinfo=timezone.utc)
    return generator.generate_record(satellite_id, sequence, timestamp)


def setup_project(tmp_path, monkeypatch, initial_rows):
    initial_file = tmp_path / "initial.csv"
    pd.DataFrame(initial_rows, columns=generator.COLUMNS).to_csv(
        initial_file, index=False
    )

    monkeypatch.setattr(generator, "PROJECT_DIR", tmp_path)
    monkeypatch.setattr(generator, "INITIAL_FILE", initial_file)

    return initial_file


def test_generate_record_has_expected_columns():
    record = make_record()

    assert list(record.keys()) == generator.COLUMNS
    assert record["satellite_id"] == "SAT-001"
    assert record["telemetry_id"].startswith("TEL-SAT-001-")


def test_generate_record_values_are_in_valid_ranges():
    record = make_record()

    assert 40 <= record["battery_percentage"] <= 100
    assert 24 <= record["battery_voltage"] <= 30
    assert 0 <= record["cpu_usage"] <= 100
    assert 0 <= record["memory_usage"] <= 100
    assert record["status"] in {"NOMINAL", "WARNING", "CRITICAL"}


def test_load_existing_data_combines_csv_files(tmp_path, monkeypatch):
    initial_record = make_record("SAT-001", 1)
    setup_project(tmp_path, monkeypatch, [initial_record])

    incremental_record = make_record("SAT-002", 1)
    incremental_file = tmp_path / "telemetry_incremental_test.csv"
    pd.DataFrame([incremental_record]).to_csv(incremental_file, index=False)

    result = generator.load_existing_data()

    assert len(result) == 2
    assert set(result["satellite_id"]) == {"SAT-001", "SAT-002"}
    assert pd.api.types.is_datetime64_any_dtype(result["timestamp"])


def test_load_existing_data_fails_when_initial_file_is_missing(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(generator, "PROJECT_DIR", tmp_path)
    monkeypatch.setattr(generator, "INITIAL_FILE", tmp_path / "missing.csv")

    with pytest.raises(FileNotFoundError):
        generator.load_existing_data()


def test_load_existing_data_detects_missing_columns(tmp_path, monkeypatch):
    record = make_record()
    setup_project(tmp_path, monkeypatch, [record])

    incomplete = pd.DataFrame([record]).drop(columns=["status"])
    incomplete.to_csv(tmp_path / "telemetry_incremental_bad.csv", index=False)

    with pytest.raises(ValueError, match="missing columns"):
        generator.load_existing_data()


def test_load_existing_data_detects_null_telemetry_ids(tmp_path, monkeypatch):
    record = make_record()
    record["telemetry_id"] = None
    setup_project(tmp_path, monkeypatch, [record])

    with pytest.raises(ValueError, match="Null telemetry IDs"):
        generator.load_existing_data()


def test_load_existing_data_detects_duplicate_ids(tmp_path, monkeypatch):
    record = make_record()
    setup_project(tmp_path, monkeypatch, [record])

    duplicate_file = tmp_path / "telemetry_incremental_duplicate.csv"
    pd.DataFrame([record]).to_csv(duplicate_file, index=False)

    with pytest.raises(ValueError, match="Duplicate IDs"):
        generator.load_existing_data()


def test_load_existing_data_detects_unknown_satellite(tmp_path, monkeypatch):
    record = make_record()
    record["satellite_id"] = "SAT-999"
    setup_project(tmp_path, monkeypatch, [record])

    with pytest.raises(ValueError, match="Unknown satellite ID"):
        generator.load_existing_data()


def test_load_existing_data_detects_invalid_timestamp(tmp_path, monkeypatch):
    record = make_record()
    record["timestamp"] = "not-a-valid-date"
    setup_project(tmp_path, monkeypatch, [record])

    with pytest.raises(ValueError):
        generator.load_existing_data()
