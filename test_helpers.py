"""Run with: python test_helpers.py (also run by GitHub Actions)."""

import pandas as pd

from helpers import validate_students_csv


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


if __name__ == "__main__":
    test_validate_students_csv()
    print("ok")
