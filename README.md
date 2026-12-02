# 🎓 Student Management System (Streamlit)

A web-based Student Management System built using **Python, Streamlit, SQLite, and Pandas**.  
The application allows administrators to manage student records, attendance, and marks through an interactive dashboard.

## 원본 Repository 및 라이선스

- 원본 Repository: https://github.com/nandini78688/student-management-system-streamlit
- 라이선스: **MIT License** (Copyright (c) 2026 Nandini Rayianaboina). 원문은 [LICENSE](LICENSE) 파일에 그대로 유지합니다.
- 이 저장소는 대학 수업 팀 프로젝트로 원본을 Fork하여 분석·수정했습니다.

## 팀 프로젝트 변경 내역

| 구분 | 내용 | 담당 |
|------|------|------|
| 기존 기능 개선 | Student Registry에 전체 학생 목록, 학생 정보 수정(이름·과목·학년), 삭제(확인 체크 후, 출석·성적도 함께 삭제) 추가 | 팀원 A |
| 오류 수정 | CSV 가져오기: 학번 중복 1행 때문에 전체가 실패하던 문제, 필수 컬럼 누락·빈 값이 그대로 저장되던 문제, 학번 `001`이 `1`로 바뀌던 문제 수정 (오류 행은 "Line N: 이유"로 안내하고 건너뜀) | 팀원 A |
| 오류 수정 | 학생 등록: 빈 이름·학번 저장 차단, 모든 오류를 "Roll number already exists"로 표시하던 `except:`를 중복 오류만 잡도록 수정 | 팀원 A |
| 오류 수정 | 출석 체크: 이미 Absent로 저장한 날도 화면 기본값이 Present라 다시 제출하면 덮어쓰던 문제 수정 | 팀원 A |
| 자동 검사 | GitHub Actions(`.github/workflows/python-check.yml`): PR마다 flake8 문법 검사, 컴파일 검사, `test_helpers.py` 실행 | 팀원 A |
| 신규 기능 | 출석률 분석(Attendance Analytics) 메뉴: 기간 선택, 학생별 출석·결석·출석률(%) 표와 차트, 기준(기본 75%) 미만 학생 경고 | 팀원 B |

---

## 🚀 Features

- Add and manage student records  
- Track daily attendance  
- Manage student marks  
- Import student data using CSV (invalid rows are listed and skipped, see `sample_students.csv`)
- Edit and delete students in Student Registry
- Attendance analytics: attendance rate per student for a date range, with a warning for students below a threshold
- Interactive dashboard with statistics  
- SQLite database integration  

---

## 🛠 Tech Stack

- Python  
- Streamlit  
- SQLite  
- Pandas  

---

## 📦 Requirements

All required libraries are listed in `requirements.txt`.

Install them using:

pip install -r requirements.txt

---

## 📂 Project Structure

student-management-system/
│
├── app.py
├── requirements.txt
├── README.md
└── .gitignore

---

## ▶️ How to Run

```bash
git clone https://github.com/shinjiwoo000/student-management-system-streamlit.git
cd student-management-system-streamlit
pip install -r requirements.txt
streamlit run app.py
```

- 브라우저에서 http://localhost:8501 접속. 종료는 터미널에서 `Ctrl+C`.
- Windows: `py -m pip install -r requirements.txt` 후 `py -m streamlit run app.py`
- macOS: `pip3`, `python3 -m streamlit run app.py`
- 데이터는 `database.db`(SQLite)에 저장되며 Git에는 올리지 않습니다. 초기화하려면 앱을 끄고 이 파일을 지우면 됩니다.
- 검사: `python test_helpers.py`

---

## 📊 Future Enhancements

- Admin authentication system  
- Export reports to CSV  
- Cloud deployment  

---

## 👩‍💻 Author

**Nandini**  
B.Tech Computer Science Engineering Student  
Aspiring Python & AI Developer
