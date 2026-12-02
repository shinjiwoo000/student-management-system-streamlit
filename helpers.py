"""Pure helper functions (no Streamlit), so they can be tested without running the app."""

REQUIRED_COLUMNS = ["name", "roll", "course", "year"]
YEARS = ["1st", "2nd", "3rd", "4th"]


def validate_students_csv(df, existing_rolls):
    """Split an uploaded students CSV into importable rows and error messages.

    Returns (valid_df, errors). If a required column is missing, nothing is importable.
    """
    df = df.rename(columns=lambda col: str(col).strip().lower())
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        return df.iloc[0:0], [f"Missing column(s): {', '.join(missing)}"]

    df = df[REQUIRED_COLUMNS].fillna("").astype(str).apply(lambda s: s.str.strip())
    seen = set(existing_rolls)
    keep, errors = [], []
    for i, row in df.iterrows():
        line = i + 2  # line 1 is the header
        if not row["name"] or not row["roll"]:
            errors.append(f"Line {line}: name and roll are required")
        elif row["roll"] in seen:
            errors.append(f"Line {line}: roll {row['roll']} already exists")
        elif row["year"] not in YEARS:
            errors.append(f"Line {line}: year must be one of {', '.join(YEARS)}")
        else:
            seen.add(row["roll"])
            keep.append(i)
    return df.loc[keep], errors


def attendance_summary(df, threshold):
    """Per-student attendance rate from attendance rows (columns: roll, status).

    Returns one row per roll: present, absent, total, rate (%) and below (rate < threshold),
    sorted from the lowest rate.
    """
    present = df["status"].eq("Present")
    summary = (df.assign(present=present, absent=~present)
                 .groupby("roll", as_index=False)[["present", "absent"]].sum())
    summary["total"] = summary["present"] + summary["absent"]
    summary["rate"] = (summary["present"] / summary["total"] * 100).round(1)
    summary["below"] = summary["rate"] < threshold
    return summary.sort_values(["rate", "roll"]).reset_index(drop=True)
