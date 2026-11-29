from flask import Flask, render_template, request, redirect, session, flash
from database import init_db, get_db
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "examops-secret-key"

init_db()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])

        conn = get_db()
        try:
            conn.execute(
                "INSERT INTO students (name, email, password) VALUES (?, ?, ?)",
                (name, email, password)
            )
            conn.commit()
            flash("Registration successful! Please login.")
            return redirect('/student')
        except:
            flash("Email already registered!")
        finally:
            conn.close()

    return render_template('register.html')

@app.route('/student', methods=['GET', 'POST'])
def student():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = get_db()
        student = conn.execute(
            "SELECT * FROM students WHERE email = ?", (email,)
        ).fetchone()
        conn.close()

        if student and check_password_hash(student['password'], password):
            session['student_id'] = student['id']
            session['student_name'] = student['name']
            return redirect('/dashboard')

        flash("Invalid email or password!")

    return render_template('student_login.html')


@app.route('/dashboard')
def dashboard():
    if 'student_id' not in session:
        return redirect('/student')

    conn = get_db()
    exams = conn.execute("SELECT * FROM exams").fetchall()
    conn.close()

    return render_template(
        'student_dashboard.html',
        exams=exams,
        student_name=session['student_name']
    )

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out successfully!")
    return redirect('/')

@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == 'admin' and password == 'admin123':
            session['admin'] = True
            return redirect('/admin/dashboard')

        flash("Invalid admin credentials!")

    return render_template('admin_login.html')


@app.route('/admin/dashboard')
@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin'):
        return redirect('/admin')

    conn = get_db()
    total_students = conn.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    total_exams = conn.execute(
        "SELECT COUNT(*) FROM exams"
    ).fetchone()[0]
    conn.close()

    return render_template(
        'admin_dashboard.html',
        total_students=total_students,
        total_exams=total_exams
    )

@app.route('/admin/create-exam', methods=['GET', 'POST'])
def create_exam():
    if not session.get('admin'):
        return redirect('/admin')

    if request.method == 'POST':
        title = request.form['title']
        duration = request.form['duration']

        conn = get_db()
        conn.execute(
            "INSERT INTO exams (title, duration) VALUES (?, ?)",
            (title, duration)
        )
        conn.commit()
        conn.close()

        flash("Exam created successfully!")
        return redirect('/admin/dashboard')

    return render_template('create_exam.html')

@app.route('/admin/add-question/<int:exam_id>', methods=['GET', 'POST'])
def add_question(exam_id):
    if not session.get('admin'):
        return redirect('/admin')

    conn = get_db()
    exam = conn.execute(
        "SELECT * FROM exams WHERE id = ?", (exam_id,)
    ).fetchone()

    if not exam:
        conn.close()
        return "Exam not found", 404

    if request.method == 'POST':
        question = request.form['question']
        option_a = request.form['option_a']
        option_b = request.form['option_b']
        option_c = request.form['option_c']
        option_d = request.form['option_d']
        correct_answer = request.form['correct_answer']

        conn.execute("""
            INSERT INTO questions
            (exam_id, question, option_a, option_b, option_c, option_d, correct_answer)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (exam_id, question, option_a, option_b, option_c,
              option_d, correct_answer))

        conn.commit()
        conn.close()
        flash("Question added successfully!")
        return redirect(f'/admin/add-question/{exam_id}')

    conn.close()
    return render_template('add_question.html', exam=exam)

@app.route('/exam/<int:exam_id>')
def start_exam(exam_id):
    if 'student_id' not in session:
        return redirect('/student')

    conn = get_db()
    exam = conn.execute(
        "SELECT * FROM exams WHERE id = ?", (exam_id,)
    ).fetchone()

    questions = conn.execute(
        "SELECT * FROM questions WHERE exam_id = ?", (exam_id,)
    ).fetchall()

    conn.close()

    if not exam:
        return "Exam not found", 404

    if not questions:
        return "No questions have been added to this exam yet."

    return render_template(
        'exam.html',
        exam=exam,
        questions=questions
    )

@app.route('/submit/<int:exam_id>', methods=['POST'])
def submit_exam(exam_id):
    if 'student_id' not in session:
        return redirect('/student')

    conn = get_db()
    questions = conn.execute(
        "SELECT * FROM questions WHERE exam_id = ?", (exam_id,)
    ).fetchall()

    if not questions:
        conn.close()
        return "No questions found", 404

    score = 0
    for q in questions:
        answer = request.form.get(f"question_{q['id']}")
        if answer == q['correct_answer']:
            score += 1

    total = len(questions)

    conn.execute("""
        INSERT INTO results (student_id, exam_id, score, total_questions)
        VALUES (?, ?, ?, ?)
    """, (session['student_id'], exam_id, score, total))

    conn.commit()
    conn.close()

    return render_template(
        'result.html',
        score=score,
        total=total,
        percentage=round((score / total) * 100, 2)
    )

@app.route('/admin/exams')
def manage_exams():
    if not session.get('admin'):
        return redirect('/admin')

    conn = get_db()
    exams = conn.execute("""
        SELECT exams.*,
        COUNT(questions.id) AS question_count
        FROM exams
        LEFT JOIN questions ON exams.id = questions.exam_id
        GROUP BY exams.id
        ORDER BY exams.id DESC
    """).fetchall()
    conn.close()

    return render_template('manage_exams.html', exams=exams)

@app.route('/admin/manage-exam/<int:exam_id>')
def manage_single_exam(exam_id):
    if not session.get('admin'):
        return redirect('/admin')

    conn = get_db()

    exam = conn.execute(
        "SELECT * FROM exams WHERE id = ?", (exam_id,)
    ).fetchone()

    if not exam:
        conn.close()
        return "Exam not found", 404

    questions = conn.execute(
        "SELECT * FROM questions WHERE exam_id = ?", (exam_id,)
    ).fetchall()

    conn.close()

    return render_template(
        'manage_single_exam.html',
        exam=exam,
        questions=questions
    )
@app.route('/admin/edit-question/<int:question_id>', methods=['GET', 'POST'])
def edit_question(question_id):
    if not session.get('admin'):
        return redirect('/admin')

    conn = get_db()
    question = conn.execute(
        "SELECT * FROM questions WHERE id = ?", (question_id,)
    ).fetchone()

    if not question:
        conn.close()
        return "Question not found", 404

    if request.method == 'POST':
        conn.execute("""
            UPDATE questions
            SET question=?, option_a=?, option_b=?,
                option_c=?, option_d=?, correct_answer=?
            WHERE id=?
        """, (
            request.form['question'],
            request.form['option_a'],
            request.form['option_b'],
            request.form['option_c'],
            request.form['option_d'],
            request.form['correct_answer'],
            question_id
        ))

        exam_id = question['exam_id']
        conn.commit()
        conn.close()
        return redirect(f'/admin/manage-exam/{exam_id}')

    conn.close()
    return render_template('edit_question.html', question=question)

@app.route('/admin/delete-question/<int:question_id>', methods=['POST'])
def delete_question(question_id):
    if not session.get('admin'):
        return redirect('/admin')

    conn = get_db()
    question = conn.execute(
        "SELECT exam_id FROM questions WHERE id = ?", (question_id,)
    ).fetchone()

    if not question:
        conn.close()
        return "Question not found", 404

    exam_id = question['exam_id']
    conn.execute("DELETE FROM questions WHERE id = ?", (question_id,))
    conn.commit()
    conn.close()

    return redirect(f'/admin/manage-exam/{exam_id}')


@app.route('/admin/delete-exam/<int:exam_id>', methods=['POST'])
def delete_exam(exam_id):
    if not session.get('admin'):
        return redirect('/admin')

    conn = get_db()
    conn.execute("DELETE FROM questions WHERE exam_id = ?", (exam_id,))
    conn.execute("DELETE FROM results WHERE exam_id = ?", (exam_id,))
    conn.execute("DELETE FROM exams WHERE id = ?", (exam_id,))
    conn.commit()
    conn.close()

    flash("Exam deleted successfully!")
    return redirect('/admin/exams')

@app.route('/admin/results')
def student_results():
    if not session.get('admin'):
        return redirect('/admin')

    conn = get_db()

    exams = conn.execute(
        "SELECT * FROM exams ORDER BY id DESC"
    ).fetchall()

    selected_exam = request.args.get('exam_id', type=int)
    results = []

    if selected_exam:
        results = conn.execute("""
            SELECT
                students.name,
                students.email,
                results.score,
                results.total_questions,
                ROUND(
                    CAST(results.score AS FLOAT) /
                    NULLIF(results.total_questions, 0) * 100, 2
                ) AS percentage
            FROM results
            JOIN students ON students.id = results.student_id
            WHERE results.exam_id = ?
            ORDER BY results.score DESC, percentage DESC, students.name ASC
        """, (selected_exam,)).fetchall()

    conn.close()

    return render_template(
        'student_results.html',
        exams=exams,
        results=results,
        selected_exam=selected_exam
    )

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
