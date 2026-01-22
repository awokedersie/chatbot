# 🎓 AI-Powered University Student Support Chatbot

A professional, machine-learning-based platform designed for university students to access academic data via AI and for administrators to manage campus data.

---

## 🛠️ Project "DNA": Technologies & Tools

1.  **Frontend/Backend Orchestration:** **Streamlit** (Python-based reactive framework).
2.  **Machine Learning:** **Scikit-Learn** (Multinomial Naive Bayes) for Intent Classification.
3.  **Natural Language Processing:** **NLTK** (Tokenization/Lemmatization) + **TF-IDF** (Vectorization).
4.  **Database & Security:** **MySQL (XAMPP)** + **SQLAlchemy (ORM)** + **Werkzeug** (Password Hashing).

---

## ⚙️ How It Works: Step-by-Step Execution

### 1. System Startup (The Initialization)
When you run `streamlit run streamlit_app.py`:
-   **File Executed:** `streamlit_app.py`
-   **Exact Code:**
    -   `init_db()` in `src/database/connection.py` establishes the connection to your MySQL `university_db`.
    -   `load_ml_bot()` uses `@st.cache_resource` to load the trained AI brain from `data/ml_models/model.pkl` into memory so it's ready for instant chat.

### 2. User Authentication (Security Flow)
When a student logs in or resets their password:
-   **File Executed:** `src/views/auth.py`
-   **Exact Code:**
    -   **Login:** `user.check_password(password)` uses `check_password_hash` to compare the input with the encrypted hash in the `user` table.
    -   **Forgot Password:** The system filters the `User` table for a specific `student_id` and `email` matching. If found, it executes `user.set_password(new_p)` and `session.commit()` to update the database.

### 3. The Chat Process (How it Answers)
When a student types a message:
-   **File Executed:** `src/views/student.py` ➔ `src/chatbot/ml_simple.py`
-   **Exact Code Flow:**
    1.  `student_chat_interface` captures the query.
    2.  `ml_bot.get_response(query)` is called.
    3.  Inside `ml_simple.py`, `predict_proba()` calculates the probability for every intent in `ml_intents.json`.
    4.  If the highest probability (Confidence) is **>= 0.60**:
        -   The **Tag** (e.g., `my_gpa`) is sent to `get_student_response()` in `src/views/student.py`.
        -   It executes an **SQL query**: `session.query(StudentData).filter_by(student_id=...).first()`.
    5.  If Confidence is **< 0.60**:
        -   It executes `session.add(UnansweredQuery(question=query))` to save it for the Admin.

### 4. Knowledge Management (How it Learns)
When an Admin adds a new question or uploads a JSON:
-   **File Executed:** `src/views/admin.py` ➔ `src/chatbot/ml_simple.py`
-   **Exact Code Flow:**
    1.  **Merge:** The code uses `json.load()` and Python `list(set(...))` logic to combine new and old knowledge without duplicates.
    2.  **Train:** `ml_bot.train_model()` is triggered.
    3.  Inside `ml_simple.py`:
        -   It loads all pattern-tag pairs.
        -   It splits them into **80% Training / 20% Testing** blocks.
        -   The `MultinomialNB` model is "fitted" (trained) on the 80% block.
        -   The new "Brain" is serialized into `.pkl` files for the next time the app starts.

---

## 🔍 Code Map Summary

| Operation | Code Component | Primary Responsibility |
| :--- | :--- | :--- |
| **User Access** | `src/views/auth.py` | Registration, Login, Forgot Password verification. |
| **Logic Engine** | `src/chatbot/ml_simple.py` | Preprocessing, Vectorization, Training, and Prediction. |
| **Personalized Chat** | `src/views/student.py` | Connecting AI Intent Tags to MySQL Database records. |
| **Data Admin** | `src/views/admin.py` | CRUD operations for students, schedules, and AI training. |
| **Database Models** | `src/database/models.py` | Defining the structure of MySQL tables (User, Student, Query). |

---

## ✨ Why This System is Robust
- **Typo Tolerance:** Uses character-level N-Grams in the AI so "Schedul" still works like "Schedule."
- **Data Integrity:** Updates to a student's profile are synced across the `StudentData` and `User` tables simultaneously.
- **Privacy:** Detailed logs are only visible to the Admin, while students only see their own private information.
