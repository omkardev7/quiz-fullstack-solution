# 🎯 Quiz Application (Full-Stack)

A full-stack web application for creating and taking quizzes with role-based access control. It is built with **FastAPI + SQLite** on the backend and **JavaScript, HTML, CSS** on the frontend. Supports **quiz takers** and **admin users** with separate functionalities.

---

## 🖥️ Screenshots

### 🔑 Login Screen
<img width="1917" height="1032" alt="image" src="https://github.com/user-attachments/assets/9288a781-637d-49ef-b417-325379e611ec" />

### 📝 Quiz in Progress
<img width="1917" height="1012" alt="image" src="https://github.com/user-attachments/assets/6b3ad7a9-c08e-4e20-9f19-98a010e71964" />

### 📊 Results
<img width="1912" height="1032" alt="image" src="https://github.com/user-attachments/assets/402967db-e849-41f2-9fad-190e26125c16" />


### ⚡ Admin Dashboard
<img width="1918" height="1016" alt="image" src="https://github.com/user-attachments/assets/e9681690-0b21-41e0-ae60-2d5a5dd63e26" />

---
## 📂 Project Structure

```
quiz-application/
│
├── backend/
│   ├── main.py                 # FastAPI application & routes
│   ├── database.py             # SQLite database logic (users, questions, scoring)
│   ├── requirements.txt        # Python dependencies
│   └── test_quiz.py            # Pytest unit tests for DB & scoring
│
├── frontend/
│   ├── index.html              # Main HTML with all screens
│   ├── styles.css              # Complete styling
│   └── app.js                  # Application logic & API calls
│
│── quiz.db                    # SQLite database file (auto-created on init)
│── requirements.txt           # Python dependencies
│── .gitignore
└── README.md                  # Project documentation

```
---
## ⚡ Installation & Setup

### 1️⃣ Clone Repository
```bash
git clone https://github.com/omkardev7/quiz-fullstack-solution.git)
cd quiz-fullstack-solution
```

### 2️⃣ Create Virtual Environment & Install Dependencies
```
python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows
```
```
pip install -r requirements.txt
```

### 3️⃣ Run Backend (FastAPI)
```
cd backend
uvicorn main:app --reload
```
OR
```
python .\backend\main.py
```
API will be available at: http://127.0.0.1:8000

### 4️⃣ Access the application (Frontend)

Open frontend/index.html in a browser (or serve via VSCode Live Server).

It will be available at: http://127.0.0.1:8000/static/index.html

### ✅ Running Tests
```
pytest backend/test_quiz.py -v
```

---

## 🛠 Tech Stack

**Backend**
- [FastAPI](https://fastapi.tiangolo.com/) – Python web framework for REST APIs
- [SQLite](https://www.sqlite.org/) – Lightweight relational database
- [Pytest](https://docs.pytest.org/) – Testing framework

**Frontend**
- HTML5 – Markup structure
- CSS3 – Responsive UI with modern styles
- JavaScript (Vanilla) – Frontend logic, API integration, quiz flow

**Other Tools**
- [Git](https://git-scm.com/) – Version control
- [VS Code](https://code.visualstudio.com/) – Development environment

---


## 📡 API Endpoints

### 🔐 Authentication
| Method | Endpoint       | Description |
|--------|---------------|-------------|
| POST   | `/api/login`  | User login  |

---

### 🎓 Quiz Taker APIs
| Method | Endpoint        | Description                          |
|--------|----------------|--------------------------------------|
| GET    | `/api/questions` | Get all questions (without answers) |
| POST   | `/api/submit`    | Submit quiz answers                 |

---

### 🛠 Administrator APIs
| Method | Endpoint                     | Description                |
|--------|-----------------------------|----------------------------|
| GET    | `/api/admin/questions`       | Get all questions with answers |
| POST   | `/api/admin/questions`       | Create new question        |
| PUT    | `/api/admin/questions/{id}`  | Update question            |
| DELETE | `/api/admin/questions/{id}`  | Delete question            |

---

### 🧰 Utility
| Method | Endpoint      | Description   |
|--------|--------------|---------------|
| GET    | `/api/health` | Health check |


---

## 👤 Default Users

1. Admin → admin / admin123

2. Quiz Taker → taker / taker123
