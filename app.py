import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

from helpers import YEARS, attendance_summary, validate_students_csv

# ---------------- DATABASE CONFIG ----------------
conn = sqlite3.connect("database.db", check_same_thread=False)
c = conn.cursor()

def init_db():
    c.execute("""CREATE TABLE IF NOT EXISTS students 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, roll TEXT UNIQUE, course TEXT, year TEXT)""")
    c.execute("""CREATE TABLE IF NOT EXISTS attendance 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, roll TEXT, date TEXT, status TEXT, UNIQUE(roll, date))""")
    c.execute("""CREATE TABLE IF NOT EXISTS marks 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, roll TEXT, subject TEXT, marks INTEGER)""")
    conn.commit()

init_db()

# ---------------- UI CONFIG ----------------
st.set_page_config(page_title="Pro Student Manager", page_icon="🎓", layout="wide")

st.title("🎓 Student Management System")

# Sidebar Navigation
menu = st.sidebar.selectbox("Main Menu", ["Dashboard", "Take Attendance", "Manage Marks", "Bulk Import (CSV)", "Student Registry", "Attendance Analytics"])

# Helper: Load Students safely
def get_all_students():
    df = pd.read_sql("SELECT name, roll, course, year FROM students", conn)
    return df.drop_duplicates(subset=['roll'])

# ---------------- 1. DASHBOARD (WITH GRAPHS) ----------------
if menu == "Dashboard":
    st.subheader("📊 Attendance & Enrollment Overview")
    today = str(date.today())
    
    # Fetch Data
    df_students = get_all_students()
    df_attendance = pd.read_sql(f"SELECT * FROM attendance WHERE date = '{today}'", conn)
    
    # Calculations
    total_students = len(df_students)
    present_count = len(df_attendance[df_attendance['status'] == 'Present'])
    absent_count = len(df_attendance[df_attendance['status'] == 'Absent'])
    unmarked_count = total_students - (present_count + absent_count)

    # Metric Cards
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Students", total_students)
    m2.metric("Present Today ✅", present_count)
    m3.metric("Absent Today ❌", absent_count)
    m4.metric("Unmarked ⏳", unmarked_count)

    st.divider()

    col1, col2 = st.columns([1, 1])

    with col1:
        st.write(f"### Attendance Split for {today}")
        if not df_attendance.empty:
            # Create a chart dataframe
            chart_data = pd.DataFrame({
                'Status': ['Present', 'Absent'],
                'Count': [present_count, absent_count]
            })
            st.bar_chart(data=chart_data, x='Status', y='Count', color="#29b5e8")
        else:
            st.info("No attendance marked for today yet.")

    with col2:
        st.write("### Today's Attendance List")
        if not df_attendance.empty:
            # Merge with student names for a better display
            display_df = pd.merge(df_attendance, df_students, on='roll', how='left')
            st.dataframe(display_df[['roll', 'name', 'status']], use_container_width=True)
        else:
            st.warning("Take attendance to see data here.")

# ---------------- 2. ATTENDANCE ----------------
elif menu == "Take Attendance":
    st.subheader("📅 Daily Attendance Marker")
    today = str(date.today())
    df_students = get_all_students()

    if df_students.empty:
        st.warning("No students in database.")
    else:
        # Start each radio from today's saved status, so re-submitting keeps earlier "Absent" marks
        saved = dict(c.execute("SELECT roll, status FROM attendance WHERE date = ?", (today,)).fetchall())
        with st.form(key="daily_attendance_form"):
            attendance_updates = []
            cols = st.columns([1, 2, 3])
            cols[0].write("**Roll**")
            cols[1].write("**Name**")
            cols[2].write("**Status**")
            st.divider()

            for index, row in df_students.iterrows():
                r1, r2, r3 = st.columns([1, 2, 3])
                r1.text(row['roll'])
                r2.text(row['name'])
                
                # Dynamic key to prevent duplicates
                user_choice = r3.radio(
                    label=f"Status_{row['roll']}",
                    options=["Present", "Absent"],
                    index=1 if saved.get(row['roll']) == "Absent" else 0,
                    key=f"att_radio_{index}_{row['roll']}",
                    horizontal=True,
                    label_visibility="collapsed"
                )
                attendance_updates.append((row['roll'], today, user_choice))

            if st.form_submit_button("Submit Attendance"):
                for record in attendance_updates:
                    c.execute("INSERT OR REPLACE INTO attendance (roll, date, status) VALUES (?,?,?)", record)
                conn.commit()
                st.success("Attendance synced!")
                st.balloons()

# ---------------- 3. MARKS ----------------
elif menu == "Manage Marks":
    st.subheader("📝 Student Marks")
    df_students = get_all_students()
    
    if not df_students.empty:
        with st.form("marks_form"):
            roll = st.selectbox("Select Roll No", df_students['roll'])
            sub = st.text_input("Subject")
            val = st.number_input("Marks", 0, 100)
            if st.form_submit_button("Add Marks"):
                c.execute("INSERT INTO marks (roll, subject, marks) VALUES (?,?,?)", (roll, sub, val))
                conn.commit()
                st.success("Marks added!")

# ---------------- 4. BULK IMPORT ----------------
elif menu == "Bulk Import (CSV)":
    st.subheader("📁 CSV Import")
    uploaded_file = st.file_uploader("Upload CSV (name, roll, course, year)", type="csv")
    if uploaded_file:
        # dtype=str keeps roll numbers like "001" from turning into 1
        df_upload = pd.read_csv(uploaded_file, dtype=str)
        st.dataframe(df_upload)
        valid, errors = validate_students_csv(df_upload, set(get_all_students()['roll']))
        for message in errors:
            st.warning(message)
        if errors and not valid.empty:
            st.caption("Rows with problems will be skipped.")
        if valid.empty:
            st.error("No rows can be imported.")
        elif st.button(f"Import {len(valid)} student(s)"):
            valid.to_sql("students", conn, if_exists="append", index=False)
            st.success(f"Imported {len(valid)} student(s)!")

# ---------------- 5. REGISTRY ----------------
elif menu == "Student Registry":
    st.subheader("⚙️ Student Management")
    # A message saved before st.rerun(), shown once after the page reloads
    if "flash" in st.session_state:
        st.success(st.session_state.pop("flash"))

    with st.form("reg_form"):
        n = st.text_input("Name")
        r = st.text_input("Roll")
        c_name = st.text_input("Course")
        y = st.selectbox("Year", YEARS)
        if st.form_submit_button("Register"):
            if not n.strip() or not r.strip():
                st.error("Name and roll are required.")
            else:
                try:
                    c.execute("INSERT INTO students (name, roll, course, year) VALUES (?,?,?,?)",
                              (n.strip(), r.strip(), c_name.strip(), y))
                    conn.commit()
                    st.success("Student added!")
                except sqlite3.IntegrityError:
                    st.error("Roll number already exists.")

    df_students = get_all_students()
    if not df_students.empty:
        st.divider()
        st.write("### Edit or delete a student")
        by_roll = df_students.set_index('roll')
        # Renaming changes the option label, which resets the selectbox; re-select the edited student
        if "keep_roll" in st.session_state:
            st.session_state["selected_roll"] = st.session_state.pop("keep_roll")
        roll = st.selectbox("Select student", by_roll.index, key="selected_roll",
                            format_func=lambda x: f"{x} - {by_roll.at[x, 'name']}")
        student = by_roll.loc[roll]
        with st.form(f"edit_form_{roll}"):
            new_name = st.text_input("Name", student['name'])
            new_course = st.text_input("Course", student['course'] or "")
            new_year = st.selectbox("Year", YEARS,
                                    index=YEARS.index(student['year']) if student['year'] in YEARS else 0)
            if st.form_submit_button("Save changes"):
                if not new_name.strip():
                    st.error("Name is required.")
                else:
                    c.execute("UPDATE students SET name = ?, course = ?, year = ? WHERE roll = ?",
                              (new_name.strip(), new_course.strip(), new_year, roll))
                    conn.commit()
                    st.session_state["flash"] = f"Updated {roll}."
                    st.session_state["keep_roll"] = roll
                    st.rerun()

        confirm = st.checkbox(f"Yes, delete {roll} and their attendance and marks")
        if st.button("Delete student", disabled=not confirm):
            for table in ("students", "attendance", "marks"):
                c.execute(f"DELETE FROM {table} WHERE roll = ?", (roll,))
            conn.commit()
            st.session_state["flash"] = f"Deleted {roll}."
            st.rerun()

        st.divider()
        st.write("### All students")
        st.dataframe(get_all_students(), use_container_width=True, hide_index=True)
# ---------------- 6. ATTENDANCE ANALYTICS ----------------
elif menu == "Attendance Analytics":
    st.subheader("📈 Attendance Analytics")
    df_att = pd.read_sql("SELECT roll, date, status FROM attendance", conn)
    if df_att.empty:
        st.info("No attendance recorded yet. Use Take Attendance first.")
    else:
        dates = pd.to_datetime(df_att['date']).dt.date
        f1, f2 = st.columns(2)
        picked = f1.date_input("Date range", (dates.min(), dates.max()))
        threshold = f2.slider("Warning threshold (%)", 0, 100, 75, step=5)
        if len(picked) != 2:
            st.info("Pick an end date.")
            st.stop()
        in_range = df_att[(dates >= picked[0]) & (dates <= picked[1])]
        if in_range.empty:
            st.info("No attendance in this date range.")
            st.stop()

        summary = attendance_summary(in_range, threshold).merge(
            get_all_students()[['roll', 'name']], on='roll', how='left')

        m1, m2, m3 = st.columns(3)
        m1.metric("Days recorded", in_range['date'].nunique())
        m2.metric("Average attendance", f"{summary['rate'].mean():.1f}%")
        m3.metric(f"Below {threshold}%", int(summary['below'].sum()))

        st.write("### Attendance rate by student (%)")
        st.bar_chart(summary, x='roll', y='rate', color="#29b5e8")

        low = summary[summary['below']]
        if low.empty:
            st.success(f"Every student is at or above {threshold}%.")
        else:
            st.warning(f"{len(low)} student(s) below {threshold}%: "
                       + ", ".join(f"{r.name} ({r.roll}, {r.rate}%)" for r in low.itertuples()))

        st.dataframe(summary[['roll', 'name', 'present', 'absent', 'total', 'rate']],
                     use_container_width=True, hide_index=True)
