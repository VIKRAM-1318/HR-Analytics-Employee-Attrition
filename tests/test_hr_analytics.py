"""Unit tests for HR Analytics pipeline, canvas generator, and SQL queries."""

import os
import sys

import pandas as pd
import pytest
from PIL import Image

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

import generate_hr_bg
import process_hr_data


def test_age_bracket_and_salary_band_boundaries():
    assert process_hr_data.get_age_bracket(19) == "18-20"
    assert process_hr_data.get_age_bracket(25) == "21-30"
    assert process_hr_data.get_age_bracket(35) == "31-40"
    assert process_hr_data.get_age_bracket(45) == "41-50"
    assert process_hr_data.get_age_bracket(55) == "51-60"

    assert process_hr_data.get_salary_band(5000) == "Low"
    assert process_hr_data.get_salary_band(7500) == "Medium"
    assert process_hr_data.get_salary_band(12000) == "High"


def test_clean_hr_data_drops_constants_and_adds_brackets(tmp_path):
    raw_csv = tmp_path / "raw_hr.csv"
    out_csv = tmp_path / "cleaned_hr.csv"
    pd.DataFrame(
        [
            {
                "Age": 29,
                "MonthlyIncome": 4200,
                "Attrition": "Yes",
                "Department": "Sales",
                "JobRole": "Sales Representative",
                "EmployeeCount": 1,
                "Over18": "Y",
                "StandardHours": 80,
                "EmployeeNumber": 101,
            },
            {
                "Age": 44,
                "MonthlyIncome": 11500,
                "Attrition": "No",
                "Department": "Research & Development",
                "JobRole": "Research Director",
                "EmployeeCount": 1,
                "Over18": "Y",
                "StandardHours": 80,
                "EmployeeNumber": 102,
            },
        ]
    ).to_csv(raw_csv, index=False)

    df = process_hr_data.clean_hr_data(source_csv=raw_csv, dest_csv=out_csv)
    assert out_csv.is_file()
    assert "EmployeeCount" not in df.columns
    assert "Over18" not in df.columns
    assert list(df["Age Bracket"]) == ["21-30", "41-50"]
    assert list(df["Salary Band"]) == ["Low", "High"]


def test_transform_hr_raises_on_missing_columns():
    bad = pd.DataFrame([{"Age": 30}])
    with pytest.raises(ValueError, match="Missing required HR columns"):
        process_hr_data.transform_hr_dataframe(bad)


def test_generate_background_creates_png_and_validates_dimensions(tmp_path):
    out_png = tmp_path / "bg.png"
    result = generate_hr_bg.generate_background(output_path=out_png, width=320, height=180)
    assert result.is_file()
    with Image.open(result) as img:
        assert img.size == (320, 180)
        assert img.format == "PNG"

    with pytest.raises(ValueError, match="must be positive"):
        generate_hr_bg.generate_background(output_path=out_png, width=0, height=180)


def test_sql_contains_nullif_guards_and_indexes():
    sql_path = os.path.join(REPO_ROOT, "SQL", "hr_analytics_queries.sql")
    with open(sql_path, encoding="utf-8") as f:
        sql = f.read()

    assert sql.count("NULLIF(COUNT(*), 0)") == 9
    assert "CREATE INDEX idx_hr_department" in sql
    assert "CREATE INDEX idx_hr_attrition" in sql
