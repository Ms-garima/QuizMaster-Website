# data models

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

#user table
class User_Info(db.Model, UserMixin):
    __tablename__ = "user"
    id = db.Column(db.Integer, primary_key = True)
    email = db.Column(db.String, unique= True, nullable = False)
    password = db.Column(db.String, nullable = False)
    role = db.Column(db.Integer, default = 1)
    name = db.Column(db.String, nullable = False)
    phone = db.Column(db.Integer, unique= True, nullable = False)
    exam = db.Column(db.String, nullable = False)
    # back refrence
    quiz_marks = db.relationship("Score",cascade ="all,delete", backref = "user",lazy = True)


# subject table
class Subject(db.Model):
    __tablename__ = "subject"
    id = db.Column(db.Integer, primary_key = True)
    name = db.Column(db.String, unique= True, nullable = False)
    description = db.Column(db.String, nullable = False)
    exam = db.Column(db.String, nullable = False)
    # back refrence
    chapters = db.relationship("Chapter",cascade ="all,delete", backref = "subject",lazy = True)

# chapter table 
class Chapter(db.Model):
    __tablename__ = "chapter"
    id = db.Column(db.Integer, primary_key = True)
    name = db.Column(db.String, unique= True, nullable = False)
    description = db.Column(db.String, nullable = False)
    sub_id = db.Column(db.Integer, db.ForeignKey("subject.id"), nullable = False)
    # back refrence
    quizzes = db.relationship("Quiz",cascade ="all,delete", backref = "chapter",lazy = True)

# quiz table 
class Quiz(db.Model):
    __tablename__ = "quiz"
    id = db.Column(db.Integer, primary_key = True)
    name = db.Column(db.String, unique= True, nullable = False)
    date = db.Column(db.Date, nullable = False)
    duration = db.Column(db.Integer, nullable = False) # duration in mins
    n_ques = db.Column(db.Integer, nullable = False) # no. of ques
    t_marks = db.Column(db.Integer, nullable = False) #total marks
    sub_id = db.Column(db.Integer, db.ForeignKey("subject.id"), nullable = False)
    ch_id = db.Column(db.Integer, db.ForeignKey("chapter.id"), nullable = False)
    # back refrence
    questions = db.relationship("Question",cascade ="all,delete", backref = "quiz",lazy = True)
    scores = db.relationship("Score",cascade="all, delete",backref="quiz", lazy= True)

# question table
class Question(db.Model):
    __tablename__ = "question"
    id = db.Column(db.Integer, primary_key = True)
    statment = db.Column(db.String, nullable = False)
    pic_url = db.Column(db.String, nullable = True, default = None)
    opt_1 = db.Column(db.String, nullable = False)
    opt_2 = db.Column(db.String, nullable = False)
    opt_3 = db.Column(db.String, nullable = False)
    opt_4 = db.Column(db.String, nullable = False)
    answer = db.Column(db.String, nullable = False)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quiz.id"), nullable = False)
    

# score table
class Score(db.Model):
    __tablename__ = "score"
    id = db.Column(db.Integer, primary_key = True)
    marks = db.Column(db.Integer, nullable = False)
    sub_id = db.Column(db.Integer, db.ForeignKey("subject.id"), nullable = False)
    ch_id = db.Column(db.Integer, db.ForeignKey("chapter.id"), nullable = False)
    quiz_id = db.Column(db.Integer, db.ForeignKey("quiz.id"), nullable = False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable = False)
    # # back refrence
    # quiz = db.relationship("Quiz", backref="scores")