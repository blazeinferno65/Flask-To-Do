from flask import Flask,Blueprint,render_template,request,url_for,session,flash,redirect
from app.model import User
from app import db
from werkzeug.security import generate_password_hash, check_password_hash
from app.extension import oauth 
auth_bp = Blueprint('auth', __name__, template_folder='templates')


google = oauth.create_client('google')

USER_CREDENTIALS = {
    'username': 'admin',
    'password': '1234'

}
@auth_bp.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Username already exists', 'error')
            return redirect(url_for('auth.register'))

        hashed_password = generate_password_hash(password)
        new_user = User(username=username, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        flash('Registration successful! You can now log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password, password):
            session['user'] = user.username
            flash('Login successful!', 'success')
            return redirect(url_for('tasks.view_tasks'))
        else:
            flash('Invalid username or password', 'error')
            return redirect(url_for('auth.login'))

    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
   session.pop('user',None)
   flash('logged out','info')
   return redirect(url_for('auth.login'))

@auth_bp.route('/login/google')
def google_login():
    redirect_uri = url_for('auth.google_callback', _external=True)
    print("Google OAuth Redirect URI:", redirect_uri)
    return google.authorize_redirect(redirect_uri)

@auth_bp.route('/login/google/callback')
def google_callback():
    token = google.authorize_access_token()
    resp = google.get('userinfo')
    user_info = resp.json()
    email = user_info['email']
    name = user_info['name']
    picture = user_info.get('picture')

  
    user = User.query.filter_by(username=email).first()
    if not user:
        user = User(username=email, password=generate_password_hash('google_oauth_dummy'))
        db.session.add(user)
        db.session.commit()

    session['user'] = {
        'email': email,
        'name': name,
        'picture': picture
    }

    flash('Logged in with Google!', 'success')
    return redirect(url_for('tasks.view_tasks'))


