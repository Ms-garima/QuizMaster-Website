#app routes
from flask import Flask, flash, render_template, request, url_for,redirect
from .models import *
from flask import current_app as app
from datetime import datetime
from flask_login import login_required, login_user, current_user  # Import flask-login
from werkzeug.utils import secure_filename
import os

#Your Matplotlib backend is set to TkAgg, which is causing the RuntimeError: main thread is not in main loop when running Matplotlib inside Flask.
#Since TkAgg requires a GUI (which doesn't work well in web apps or Flask), you should switch to a non-GUI backend like Agg.
import matplotlib
matplotlib.use("Agg")  # Use non-GUI backend for Flask
import matplotlib.pyplot as plt
from collections import defaultdict




@app.route("/")
def home():
    return render_template("index.html")

#admin home page
@app.route("/admin/<name>")
@login_required
def admin(name):
    subject = Subject.query.all()
    return render_template ("admin_dashboard.html", name=name, subject = subject)

# admin quiz page
@app.route("/a_quiz/<name>")
@login_required
def a_quiz(name):
    quizzes = Quiz.query.order_by(Quiz.date.desc()).all()  # Fetch quizzes ordered by date
    return render_template("a_quiz.html", name=name, quizzes=quizzes)



#admin review questions 
@app.route("/a_review/<id>/<name>")
@login_required
def a_review(id,name):
    quiz= Quiz.query.get(id)
    return render_template ("a_review.html", name=name, quiz=quiz)

# admin user dashboard -students database
@app.route("/students/<name>")
@login_required
def students(name):
    u = get_user()
    return render_template ("a_students.html", name=name, user = u)

def get_user(): # also used in get_user_summary
    u = User_Info.query.filter(User_Info.exam != "admin").all()
    return u

@app.route("/del_user/<id>/<name>")
@login_required
def del_user(name,id):
    u = User_Info.query.filter_by(id=id).first()
    db.session.delete(u)
    db.session.commit()
    users = User_Info.query.all() 
    return render_template ("a_students.html", name=name,  user = users)
#admin summary page
@app.route("/a_summary/<name>")
@login_required
def a_summary(name):
    plot = get_user_summary()
    plot.savefig("./static/graphs/user_exam.jpeg")
    plot.clf()

    topper_plot = get_toppers()
    topper_plot.savefig("./static/graphs/top_performers.jpeg")
    topper_plot.clf()

    diff_plot = get_quiz_difficulty()
    diff_plot.savefig("./static/graphs/quiz_difficulty.jpeg")
    diff_plot.clf()

    subject_plot = get_sub_quiz_attempts()
    subject_plot.savefig("./static/graphs/subject_attempts.jpeg")
    subject_plot.clf()

    chapter_plot = get_chapter_performance()
    chapter_plot.savefig("./static/graphs/chapter_performance.jpeg")
    chapter_plot.clf()
    return render_template ("a_summary.html", name=name)

def get_user_summary():
    user= get_user()
    summary = defaultdict(int)
    for u in user:
        summary[u.exam] += 1 
    
    x_exams= list(summary.keys())
    y_users= list(summary.values())
    plt.bar(x_exams, y_users, color="blue", width= 0.5)
    plt.title("Users per exam")
    plt.xlabel("Exams")
    plt.ylabel("Total Users")
    return plt

def get_toppers():
    topper = (db.session.query(User_Info.name, db.func.sum(Score.marks)).join(User_Info).group_by(Score.user_id).order_by(db.func.sum(Score.marks).desc()).limit(5).all())

    user_ids = []
    total_marks = []

    for user in topper:
        user_ids.append(user[0]) 
        total_marks.append(user[1])

    plt.bar(user_ids, total_marks, color="green", width=0.5)
    plt.xlabel("Student Name")
    plt.ylabel("Total Marks")
    plt.title("Top 5 Performing Users")
    return plt   

def get_quiz_difficulty():
    quiz_scores = db.session.query(Score.quiz_id, db.func.avg(Score.marks)).group_by(Score.quiz_id).all()
    quiz_ids = []
    avg_scores = []
    for quiz in quiz_scores:
        quiz_ids.append(f"Quiz {quiz[0]}")  
        avg_scores.append(quiz[1])

    plt.plot(quiz_ids, avg_scores, marker="o", linestyle="-", color="red")
    plt.xlabel("Quiz ID")
    plt.ylabel("Average Score")
    plt.title("Quiz Difficulty Analysis")
    return plt

def get_sub_quiz_attempts():
    subject_attempts = subject_attempts = (db.session.query(Subject.name, db.func.count(Score.quiz_id)).join(Score, Score.sub_id == Subject.id).group_by(Subject.name).all())
    subjects = []
    attempts = []
    for subject in subject_attempts:
        subjects.append(subject[0]) 
        attempts.append(subject[1])

    labels = []
    for sub, a in zip(subjects, attempts):
        labels.append(f"{sub} ({a})")


    plt.pie(attempts, labels=labels, autopct='%1.1f%%', startangle=140, colors=plt.cm.Paired.colors)
    plt.title("Subject-Wise Quiz Attempts")
    return plt

def get_chapter_performance():
    chapter_performance = (db.session.query(Chapter.name, db.func.avg(Score.marks)).join(Score, Score.ch_id == Chapter.id).group_by(Chapter.name).all())
    chapters = []
    avg_scores = []
    for chapter in chapter_performance:
        chapters.append(chapter[0])  # chapter names 
        avg_scores.append(chapter[1])  # Average score

    plt.bar(chapters, avg_scores, color="orange",width=0.4)
    plt.xlabel("Chapters")
    plt.ylabel("Average Score")
    plt.title("Chapter Performance Analysis")
    return plt

# user home page
@app.route("/user/<name>")
@login_required
def user(name):
    chapter = get_chapters()
    return render_template ("s_home.html", name=name,  chapter = chapter)




@app.route("/score/<name>")
@login_required
def score(name):
    quizzes = Quiz.query.order_by(Quiz.date.desc()).all()  # Fetch quizzes ordered by date (latest first)
    return render_template("s_score.html", name=name, quizzes=quizzes)

@app.route("/s_quiz/<id>/<name>")
@login_required
def s_quiz(id,name):
    quiz= Quiz.query.get(id)
    return render_template ("s_quiz.html", name=name, quiz=quiz)

#user summary page
@app.route("/s_summary/<name>")
@login_required
def s_summary(name):
    
    topper_plot = get_toppers()
    topper_plot.savefig("./static/graphs/top_performers.jpeg")
    topper_plot.clf()

    chapter_plot = get_student_performace()
    chapter_plot.savefig("./static/graphs/highest_chapter_scores.jpeg")
    chapter_plot.clf()

    avg_plot = get_each_chapter_performance()
    avg_plot.savefig("./static/graphs/chapter_performance.jpeg")
    avg_plot.clf()

    sub_plot = get_subject_performance()
    sub_plot.savefig("./static/graphs/subject_performance.jpeg")
    sub_plot.clf()


    return render_template ("s_summary.html", name=name)

def get_student_performace():
    chapter_scores = (db.session.query(Chapter.name, db.func.max(Score.marks)).join(Score, Chapter.id == Score.ch_id).group_by(Score.ch_id).all())

    chapters=[]
    highest_scores =[]
    for ch in chapter_scores:    
        chapters.append (ch[0])  # Chapter names
        highest_scores.append (ch[1] )  # Highest marks

    # plt.bar(chapters, highest_scores, color="skyblue")
    plt.plot(chapters, highest_scores, marker="o", linestyle="-", color="blue", markersize=8, linewidth=2)
    plt.xlabel("Chapters")
    plt.ylabel("Score")
    plt.title("Highest Score in each chapter")
    return plt

def get_each_chapter_performance():
    chapter_scores = (db.session.query(Chapter.name, db.func.avg(Score.marks)).join(Score, Chapter.id == Score.ch_id).group_by(Score.ch_id).all())
    chapters = []
    avg_scores =[]
    for ch in chapter_scores:
        chapters.append(ch[0])  
        avg_scores.append(ch[1])  

    plt.bar(chapters, avg_scores, color="blue", width=0.5)
    plt.xlabel("Chapters")
    plt.ylabel("Average Score")
    plt.title("Average Performance in Each Chapter")
    return plt

def get_subject_performance():
    subject_scores = (db.session.query(Subject.name, db.func.avg(Score.marks)).join(Score, Subject.id == Score.sub_id).group_by(Score.sub_id).all())
    subjects=[]
    avg_scores=[]
    for sub in subject_scores:
        subjects.append (sub[0]) 
        avg_scores.append (sub[1] )

    labels=[]
    for sub, score in zip(subjects, avg_scores):
        labels = [f"{sub} ({score:.1f})"] 


    plt.pie(avg_scores,labels=subjects,autopct=lambda p: f"{p:.1f}%\n({p * sum(avg_scores) / 100:.1f})",startangle=140,colors=plt.cm.Paired.colors)
    plt.title("Average Performance in Each Subject")
    return plt


@app.route("/login", methods=["GET", "POST"])
def signin():
    if request.method == "POST":
        uname = request.form.get("email")
        pwd = request.form.get("password")

        usr = User_Info.query.filter_by(email=uname, password=pwd).first()

        if usr:
            login_user(usr)
            if usr.role == 0:  # Admin
                return redirect(url_for("admin", name=usr.name))
            elif usr.role == 1:  # Normal user
                return redirect(url_for("user", name=usr.name))
        else:
            flash("Invalid user credentials. Please try again.", "error") 
            return render_template("login.html")

    return render_template("login.html", msg="login done ")



@app.route("/signup",  methods = ["GET","POST"])
def register():
    if request.method == "POST":
        uname = request.form.get("name")
        email = request.form.get("email")
        phone = request.form.get("phone")
        pwd = request.form.get("password")
        exam = request.form.get("exam")

        existing_user_email = User_Info.query.filter_by(email=email).first()
        existing_user_phone = User_Info.query.filter_by(phone=phone).first()

        if existing_user_email:
            flash("Email already exists!", "error")
            return render_template("signup.html")
        if existing_user_phone:
            flash("Phone number already exists!", "error")
            return render_template("signup.html")
        new_user = User_Info(email= email, password= pwd, name= uname, phone= phone, exam = exam)
        db.session.add(new_user)
        db.session.commit()
        flash("Signup successful! Please log in.", "success")
        return render_template("login.html")

    return render_template("signup.html")

@app.route("/addsubject/<name>", methods =["POST", "GET"])
@login_required
def add_subject(name):
    if request.method=="POST":
        sname = request.form.get("name")
        des = request.form.get("description")
        s_exam = request.form.get("exam")
        new_subject = Subject(name = sname, description = des, exam= s_exam)
        db.session.add(new_subject)
        db.session.commit()
        
        return redirect(url_for("admin",name=name))
    return render_template("add_subject.html",name = name)

def get_chapters():
    chapter = Chapter.query.all()
    return chapter

@app.route("/addchapter/<subject_id>/<name>", methods=["POST", "GET"])
@login_required
def add_chapter(subject_id, name):
    if request.method=="POST":
        
        chname = request.form.get("name")
        des = request.form.get("description")
        new_chapter = Chapter(name = chname, description = des, sub_id = subject_id)
        db.session.add(new_chapter)
        db.session.commit()
       
        return redirect(url_for("admin",name=name))
    return render_template("add_chapter.html",subject_id= subject_id,name = name)


@app.route("/search/<name>", methods=["POST", "GET"])
@login_required
def search(name):
    if request.method == "POST":
        search_term = request.form.get("search_term")
        if search_term: 
            subjects = Subject.query.filter(Subject.name.ilike(f"%{search_term}%")).all()
            chapters = Chapter.query.filter(Chapter.name.ilike(f"%{search_term}%")).all()

            # Combine chapters to respective subjects
            if chapters:
                for chapter in chapters:
                    # associated subject for the chapter
                    associated_subject = Subject.query.get(chapter.sub_id)
                    if associated_subject and associated_subject not in subjects:
                        subjects.append(associated_subject)
            return render_template(
                "admin_dashboard.html",
                name=name,
                subject=subjects, 
                search_term=search_term
            )
        else: 
            return render_template("admin_dashboard.html", name=name, subject=[], search_term=None)
    return redirect(url_for("admin", name=name))


@app.route("/edit_subject/<id>/<name>", methods=["POST", "GET"])
@login_required
def edit_subject(id, name):
    s= get_subject(id)
    if request.method=="POST":
        
        sname = request.form.get("name")
        des = request.form.get("description")
        n_exam = request.form.get("exam")

        if n_exam.strip(): 
            s_exam = n_exam
        else: 
            s_exam = s.exam
        
        
        s.name = sname
        s.description = des
        s.exam= s_exam
        db.session.commit()
       
        return redirect(url_for("admin",name=name))
    return render_template("edit_subject.html",subject= s,name = name) 

def get_subject(id):
    subject = Subject.query.filter_by(id=id).first()
    return subject

@app.route("/del_subject/<id>/<name>", methods=["POST", "GET"])
@login_required
def del_subject(id, name):
    s= get_subject(id)
    db.session.delete(s)
    db.session.commit()
    return redirect(url_for("admin",name=name))


@app.route("/edit_chapter/<id>/<name>", methods=["POST", "GET"])
@login_required
def edit_chapter(id, name):
    c= get_chapter(id)
    if request.method=="POST":
        
        chname = request.form.get("name")
        des = request.form.get("description")
        c.name = chname
        c.description = des

        db.session.commit()
       
        return redirect(url_for("admin",name=name))
    return render_template("edit_chapter.html",chapter= c,name = name) 

def get_chapter(id):
    chapter = Chapter.query.filter_by(id=id).first()
    return chapter

@app.route("/del_chapter/<id>/<name>", methods=["POST", "GET"])
@login_required
def del_chapter(id, name):
    c= get_chapter(id)
    db.session.delete(c)
    db.session.commit()
    return redirect(url_for("admin",name=name))

@app.route("/addquiz/<name>", methods =["POST", "GET"])
@login_required
def add_quiz(name):
    if request.method == "POST":
        qname = request.form.get("name")
        qdate = request.form.get("date")
        qdate = datetime.strptime(qdate, "%Y-%m-%d").date()  # Extract date part
        dur = request.form.get("duration")
        qn_ques = request.form.get("n_ques")
        t_marks= request.form.get("t_marks")
        qsub_id = request.form.get("sub_id")
        qch_id = request.form.get("ch_id")
        new_quiz = Quiz(name=qname, date=qdate, duration=dur, n_ques=qn_ques, sub_id=qsub_id, ch_id=qch_id, t_marks=t_marks )
        db.session.add(new_quiz)
        db.session.commit()
        
        return redirect(url_for("a_quiz",name=name))
    return render_template("add_quiz.html",name = name)

@app.route("/edit_quiz/<id>/<name>", methods=["POST", "GET"])
@login_required
def edit_quiz(id, name):
    q= Quiz.query.filter_by(id=id).first()
    if request.method=="POST":
        q.name = request.form.get("name")
        qdate = request.form.get("date")
        q.date = datetime.strptime(qdate, "%Y-%m-%d").date()  # Extract date part
        q.duration = request.form.get("duration")
        q.n_ques = Question.query.filter_by(quiz_id=id).count()
        q.t_marks= request.form.get("t_marks")
        # q.sub_id = request.form.get("sub_id")
        # q.ch_id = request.form.get("ch_id")
        db.session.commit()
       
        return redirect(url_for("a_quiz",name=name))
    return render_template("edit_quiz.html",quiz=q,name = name) 

@app.route("/del_quiz/<id>/<name>", methods=["POST", "GET"])
@login_required
def del_quiz(id, name):
    q = Quiz.query.filter_by(id=id).first()

    db.session.delete(q)
    db.session.commit()
    return redirect(url_for("a_quiz", name=name))

@app.route("/addques/<q_id>/<name>", methods =["POST", "GET"])
@login_required
def add_ques(q_id,name):
    if request.method == "POST":
        ques = request.form.get("statment")
        o1 = request.form.get("option1")
        o2 = request.form.get("option2")
        o3 = request.form.get("option3")
        o4 = request.form.get("option4")
        ans =request.form.get("ans")
        q_id = request.form.get("q_id")
        pic = request.files["q_pic"]
        url=""
        if pic.filename:
            pic_name = secure_filename(pic.filename) # file verification
            url = f"uploaded_file/{pic_name}"  # Store only the relative path
            pic.save(os.path.join("static", url))  # Save file properly
    
        new_ques = Question(statment= ques, opt_1 = o1, opt_2 = o2, opt_3 = o3, opt_4 = o4,answer = ans, quiz_id= q_id, pic_url = url)
        db.session.add(new_ques)
        db.session.commit()
        
        return redirect(url_for("a_quiz",name=name))
    return render_template("add_ques.html",name = name, q_id = q_id)


@app.route("/edit_ques/<id>/<name>", methods=["POST", "GET"])
@login_required
def edit_ques(id, name):
    q= get_question(id)
    if request.method=="POST":
        
        ques = request.form.get("statment")
        o1 = request.form.get("option1")
        o2 = request.form.get("option2")
        o3 = request.form.get("option3")
        o4 = request.form.get("option4")
        ans =request.form.get("ans")

        q.statment = ques
        q.opt_1 = o1
        q.opt_2 = o2
        q.opt_3 = o3
        q.opt_4 = o4
        q.answer = ans

        db.session.commit()
       
        return redirect(url_for("a_review",name=name,id=q.quiz_id))
    return render_template("edit_ques.html",name = name, question =q ) 

def get_question(id):
    ques = Question.query.filter_by(id=id).first()
    return ques

@app.route("/del_ques/<id>/<name>", methods=["POST", "GET"])
@login_required
def del_ques(id, name):
    q= get_question(id)
    db.session.delete(q)
    db.session.commit()
    return redirect(url_for("a_quiz",name=name))


@app.route("/submit_quiz/<id>/<name>", methods=["POST", "GET"])
@login_required 
def submit_quiz(id, name):
    print(f"Currently logged-in user: {current_user.name}, ID: {current_user.id}")  # Debugging Statement
    print(f"Expected user from URL: {name}")  # Debugging Statement

    if not current_user.is_authenticated:
        return redirect(url_for("signin")) 
   
    quiz = Quiz.query.get(id)
    if not quiz:
        return "Quiz not found", 404

    questions = Question.query.filter_by(quiz_id=id).all()
    score = 0 

    print(f"User submitting quiz: {current_user.name}, ID: {current_user.id}")  # Debugging Statement
    print(f"Quiz ID: {id}, Number of Questions: {len(questions)}")  # Debugging Statement

    # for q in questions:
    #     selected_answer = request.form.get(f"question_{q.id}")  # user selected answer
    #     print(f"Question {q.id}: Selected Answer = {selected_answer}, Correct Answer = {q.answer}")  # Debugging Statement
    for q in questions:
        selected_answer = request.form.get(f"question_{q.id}")  # user selected answer
        print(f"Question {q.id}: Selected Answer = {selected_answer}, Correct Answer = {q.answer}")  # Debugging Statement
        if selected_answer == q.answer:
            score += 1  

    print(f"Final Score for {current_user.name}: {score}")  # Debugging Statement

    print(f"Before saving score: {current_user.name}, ID: {current_user.id}")  # Debugging Statement


    if selected_answer == q.answer:
            score += 1  #Increase score if correct
    print(f"Final Score for {current_user.name}: {score}")  # Debugging Statement

    new_score = Score(
        marks=score,
        quiz_id=id,
        sub_id=quiz.sub_id,
        ch_id=quiz.ch_id,
        user_id=current_user.id 
    )

    db.session.add(new_score)
    db.session.commit()
    print(f"Score saved successfully for User ID: {current_user.id}")  # Debugging Statement
    return redirect(url_for('user', name=name))

@app.route("/report/<id>/<name>")
@login_required
def report(id, name):
    scores = Score.query.filter_by(quiz_id=id, user_id=current_user.id).all()
    return render_template("s_report.html", scores=scores, quiz_id=id, name=name)