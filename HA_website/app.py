from flask import Flask, render_template, redirect, request, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from models import db, User, Homework

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secretkey123'
import os

basedir = os.path.abspath(os.path.dirname(__file__))

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'app.db')

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


@app.route('/')
def home():
    return redirect(url_for('dashboard'))

@app.route('/admin')
@login_required
def admin():
    if not is_admin():
        return redirect(url_for('dashboard'))

    users = User.query.all()
    return render_template('admin.html', users=users)

@app.route('/delete_user/<int:id>', methods=['POST'])
@login_required
def delete_user(id):
    if not is_admin():
        return redirect(url_for('dashboard'))

    user = User.query.get(id)
    db.session.delete(user)
    db.session.commit()
    return redirect(url_for('admin'))

@app.route('/reset_password/<int:id>', methods=['POST'])
@login_required
def reset_password(id):
    if not is_admin():
        return redirect(url_for('dashboard'))

    user = User.query.get(id)
    user.set_password("1234")
    db.session.commit()
    return redirect(url_for('admin'))

@app.route('/set_password/<int:id>', methods=['POST'])
@login_required
def set_password(id):
    if not is_admin():
        return redirect(url_for('dashboard'))

    user = User.query.get(id)
    user.set_password(request.form['new_password'])
    db.session.commit()
    return redirect(url_for('admin'))

@app.route('/change_name/<int:id>', methods=['POST'])
@login_required
def change_name(id):
    if not is_admin():
        return redirect(url_for('dashboard'))

    user = User.query.get(id)
    user.username = request.form['new_name']
    db.session.commit()
    return redirect(url_for('admin'))

@app.route('/clear_tasks/<int:id>', methods=['POST'])
@login_required
def clear_tasks(id):
    if not is_admin():
        return redirect(url_for('dashboard'))

    Homework.query.filter_by(user_id=id).delete()
    db.session.commit()
    return redirect(url_for('admin'))

@app.route('/view_tasks/<int:id>')
@login_required
def view_tasks(id):
    if not is_admin():
        return redirect(url_for('dashboard'))

    tasks = Homework.query.filter_by(user_id=id).all()
    return render_template('dashboard.html', tasks=tasks)

@app.route('/ban/<int:id>')
@login_required
def ban(id):
    if not is_admin():
        return redirect(url_for('dashboard'))

    user = User.query.get(id)
    user.is_banned = True
    db.session.commit()
    return redirect(url_for('admin'))

def is_admin():
    return current_user.is_authenticated and current_user.username.lower().strip() == "kikosmib"
# ---------------- AUTH ---------------- #

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    error = None

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # 👉 CHECK ob User existiert
        existing_user = User.query.filter_by(username=username).first()

        if existing_user:
            error = "Username existiert bereits!"
        else:
            user = User(username=username)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            return redirect(url_for('login'))

    return render_template('signup.html', error=error)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and user.check_password(request.form['password']):
            login_user(user)
            return redirect(url_for('dashboard'))
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


# ---------------- DASHBOARD ---------------- #

@app.route('/dashboard')
@login_required
def dashboard():
    tasks = Homework.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', tasks=tasks)


@app.route('/add', methods=['GET', 'POST'])
@login_required
def add_homework():
    if request.method == 'POST':
        hw = Homework(
            subject=request.form['subject'],
            task=request.form['task'],
            deadline=request.form['deadline'],  # 👈 HIER
            user_id=current_user.id
        )
        db.session.add(hw)
        db.session.commit()
        return redirect(url_for('dashboard'))

    return render_template('add_homework.html')


@app.route('/delete/<int:id>')
@login_required
def delete(id):
    task = Homework.query.get(id)
    if task and task.user_id == current_user.id:
        db.session.delete(task)
        db.session.commit()
    return redirect(url_for('dashboard'))

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    task = Homework.query.get(id)

    if request.method == 'POST':
        task.subject = request.form['subject']
        task.task = request.form['task']
        task.deadline = request.form['deadline']
        db.session.commit()
        return redirect(url_for('dashboard'))

    return render_template('edit.html', task=task)



@app.route('/settings')
@login_required
def settings():
    return render_template('settings.html')


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)

    