import pandas as pd
import pytest

from etl import extract, transform, load, main

SAMPLE = "tests/data/sample.csv"
EXPECTED = "tests/data/expected_monthly.csv"


def test_extract_sample_has_6_rows_and_correct_columns():
    df = extract(SAMPLE)
    assert len(df) == 6
    for col in ["instant", "dteday", "casual", "registered", "cnt"]:
        assert col in df.columns


def test_extract_missing_column_raises_error(tmp_path):
    bad_file = tmp_path / "bad.csv"
    bad_file.write_text("instant,dteday\n1,2011-01-01\n")
    with pytest.raises(ValueError):
        extract(bad_file)


def test_transform_counts_duplicate_day_once():
    monthly, _ = transform(extract(SAMPLE))
    jan = monthly[monthly["year_month"] == "2011-01"].iloc[0]
    assert jan["total_rentals"] == 3135
    assert jan["casual"] == 582
    assert jan["registered"] == 2553


def test_row_with_missing_count_is_rejected():
    monthly, num_rejected = transform(extract(SAMPLE))
    assert num_rejected == 1
    feb = monthly[monthly["year_month"] == "2011-02"].iloc[0]
    assert feb["total_rentals"] == 1600


def test_load_writes_correct_columns_and_values(tmp_path):
    df = pd.DataFrame({
        "year_month": ["2011-01"],
        "casual": [331],
        "registered": [654],
        "total_rentals": [985],
    })
    out_file = tmp_path / "out.csv"
    load(df, out_file)
    saved = pd.read_csv(out_file)
    assert list(saved.columns) == ["year_month", "casual", "registered", "total_rentals"]
    assert saved.loc[0, "total_rentals"] == 985


def test_full_pipeline_matches_expected_output(tmp_path, monkeypatch):
    monkeypatch.delenv("MONGO_URI", raising=False)
    out_file = tmp_path / "monthly.csv"
    main(SAMPLE, out_file)
    actual = pd.read_csv(out_file)
    expected = pd.read_csv(EXPECTED)
    pd.testing.assert_frame_equal(actual, expected)