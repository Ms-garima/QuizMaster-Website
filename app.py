
from flask import Flask
from backend.models import db, User_Info
from flask_login import LoginManager

#Create Flask app
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///onespot.sqlite3"
app.config['SECRET_KEY'] = 'qwerty01091997'
app.debug = True

#Initialize database
db.init_app(app)

#Initialize LoginManager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "signin"

#Define user_loader
@login_manager.user_loader
def load_user(user_id):
    return User_Info.query.get(int(user_id))

#Push app context before controllers import
app.app_context().push()  # Ensures app context exists globally

#Import controllers AFTER setting up app
import backend.controllers

#Run the Flask app
if __name__ == "__main__":
    app.run(debug=True)
