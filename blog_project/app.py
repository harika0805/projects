from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
import functools

app = Flask(__name__)

# SECURITY CONFIGURATION
app.secret_key = 'super_secret_key_change_this_in_production' 
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'database.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# --- MODELS ---
class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)
    image_url = db.Column(db.String(500), nullable=True)
    views = db.Column(db.Integer, default=0)
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)
    likes = db.Column(db.Integer, default=0)
    comments = db.relationship('Comment', backref='post', lazy=True, cascade="all, delete-orphan")

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.String(200), nullable=False)
    likes = db.Column(db.Integer, default=0)
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey('comment.id'), nullable=True)
    replies = db.relationship('Comment', backref=db.backref('parent', remote_side=[id]), lazy=True)

class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    job_type = db.Column(db.String(50), nullable=False) # Full-time, Contract, etc.
    description = db.Column(db.Text, nullable=False)
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

# Initialize database
with app.app_context():
    db.create_all()
    print("Database ready!")

# --- SECURITY DECORATOR ---
def admin_required(f):
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        # AUTH CHECK REMOVED: Dashboard is now open to everyone
        return f(*args, **kwargs)
    return decorated_function

# --- AUTH ROUTES ---
# Kept for compatibility, but effectively unused in navigation
@app.route('/admin-login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        session['is_admin'] = True
        return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('is_admin', None)
    return redirect(url_for('index'))

# --- MAIN ROUTES ---

@app.route('/')
def index():
    search_query = request.args.get('search')
    if search_query:
        posts = Post.query.filter(Post.title.contains(search_query)).order_by(Post.date_posted.desc()).all()
    else:
        posts = Post.query.order_by(Post.date_posted.desc()).all()
    
    for post in posts:
        post.comments = Comment.query.filter_by(post_id=post.id).all()
    
    return render_template('index.html', posts=posts)

# --- DASHBOARD ROUTE ---
@app.route('/dashboard')
@admin_required
def dashboard():
    post_count = Post.query.count()
    comment_count = Comment.query.count()
    job_count = Job.query.count()
    recent_posts = Post.query.order_by(Post.date_posted.desc()).limit(5).all()
    return render_template('dashboard.html', post_count=post_count, comment_count=comment_count, job_count=job_count, recent_posts=recent_posts)

# --- BLOG POST ROUTES ---

@app.route('/create', methods=['GET', 'POST'])
@admin_required
def create_post():
    if request.method == 'POST':
        title = request.form.get('title')
        content = request.form.get('content')
        image_url = request.form.get('image_url')
        
        new_post = Post(title=title, content=content, image_url=image_url)
        db.session.add(new_post)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('create_post.html')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def edit_post(id):
    post = Post.query.get_or_404(id)
    if request.method == 'POST':
        post.title = request.form.get('title')
        post.content = request.form.get('content')
        post.image_url = request.form.get('image_url')
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('create_post.html', post=post)

@app.route('/like/<type>/<int:id>', methods=['POST'])
def like(type, id):
    if type == 'post':
        target = Post.query.get_or_404(id)
    else:
        target = Comment.query.get_or_404(id)
    
    target.likes += 1
    db.session.commit()
    return jsonify(likes=target.likes)

@app.route('/comment/<int:post_id>', methods=['POST'])
def add_comment(post_id):
    text = request.form.get('comment_text')
    parent_id = request.form.get('parent_id')
    if text:
        p_id = int(parent_id) if parent_id else None
        new_comment = Comment(text=text, post_id=post_id, parent_id=p_id)
        db.session.add(new_comment)
        db.session.commit()
    return redirect(url_for('index'))

# --- CAREER / JOB ROUTES ---

@app.route('/careers')
def careers():
    jobs = Job.query.order_by(Job.date_posted.desc()).all()
    return render_template('careers.html', jobs=jobs)

@app.route('/careers/create', methods=['GET', 'POST'])
@admin_required
def create_job():
    if request.method == 'POST':
        title = request.form.get('title')
        location = request.form.get('location')
        job_type = request.form.get('job_type')
        description = request.form.get('description')
        
        new_job = Job(title=title, location=location, job_type=job_type, description=description)
        db.session.add(new_job)
        db.session.commit()
        flash('Job posted successfully!')
        return redirect(url_for('careers'))
    return render_template('create_job.html')

@app.route('/careers/edit/<int:id>', methods=['GET', 'POST'])
@admin_required
def edit_job(id):
    job = Job.query.get_or_404(id)
    if request.method == 'POST':
        job.title = request.form.get('title')
        job.location = request.form.get('location')
        job.job_type = request.form.get('job_type')
        job.description = request.form.get('description')
        db.session.commit()
        return redirect(url_for('careers'))
    return render_template('create_job.html', job=job)

@app.route('/careers/delete/<int:id>')
@admin_required
def delete_job(id):
    job = Job.query.get_or_404(id)
    db.session.delete(job)
    db.session.commit()
    flash('Job deleted.')
    return redirect(url_for('careers'))

if __name__ == '__main__':
    app.run(debug=True)