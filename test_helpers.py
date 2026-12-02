"""Run with: python test_helpers.py (also run by GitHub Actions)."""

import pandas as pd

from helpers import attendance_summary, validate_students_csv


def test_validate_students_csv():
    df = pd.DataFrame({
        " Name ": ["Minji", "Jisoo", "Copy", "", "Late"],
        "ROLL": ["001", "002", "001", "004", "005"],
        "course": ["CS"] * 5,
        "year": ["1st", "2nd", "1st", "1st", "5th"],
    })
    valid, errors = validate_students_csv(df, existing_rolls={"002"})
    assert valid["roll"].tolist() == ["001"], valid
    assert errors == [
        "Line 3: roll 002 already exists",
        "Line 4: roll 001 already exists",
        "Line 5: name and roll are required",
        "Line 6: year must be one of 1st, 2nd, 3rd, 4th",
    ], errors

    valid, errors = validate_students_csv(pd.DataFrame({"name": ["A"]}), set())
    assert valid.empty
    assert errors == ["Missing column(s): roll, course, year"], errors


def test_attendance_summary():
    df = pd.DataFrame({
        "roll": ["001", "001", "001", "001", "002", "002"],
        "status": ["Present", "Present", "Present", "Absent", "Absent", "Present"],
    })
    summary = attendance_summary(df, threshold=75)
    assert summary["roll"].tolist() == ["002", "001"], summary
    assert summary["present"].tolist() == [1, 3]
    assert summary["total"].tolist() == [2, 4]
    assert summary["rate"].tolist() == [50.0, 75.0]
    assert summary["below"].tolist() == [True, False]  # exactly 75% is not below 75%


if __name__ == "__main__":
    test_validate_students_csv()
    test_attendance_summary()
    print("ok")
