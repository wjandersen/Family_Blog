from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
import json
import os
import uuid
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
from PIL import Image

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 1024 * 1024 * 1024  # 1GB limit
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'avi', 'mov'}

@app.context_processor
def inject_posts():
    return {'posts': load_posts()}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def load_posts():
    if os.path.exists('data/posts.json'):
        with open('data/posts.json') as f:
            return json.load(f)
    return []

def save_posts(posts):
    with open('data/posts.json', 'w') as f:
        json.dump(posts, f, indent=4)

# Password hashes - Use environment variables in production
viewer_hash = generate_password_hash(os.getenv('VIEWER_PASSWORD', 'viewpass'))
admin_hash = generate_password_hash(os.getenv('ADMIN_PASSWORD', 'adminpass'))
admin_user = os.getenv('ADMIN_USER', 'admin')

@app.route('/')
def index():
    if not session.get('viewer'):
        return redirect(url_for('viewer_login'))
    posts = load_posts()
    # Sort posts by date descending (newest first)
    posts.sort(key=lambda x: datetime.strptime(x['date'], '%Y-%m-%d %H:%M:%S'), reverse=True)
    page = request.args.get('page', 1, type=int)
    posts_per_page = 10
    total_posts = len(posts)
    total_pages = (total_posts + posts_per_page - 1) // posts_per_page
    if page < 1:
        page = 1
    if page > total_pages:
        page = total_pages
    start = (page - 1) * posts_per_page
    end = start + posts_per_page
    paginated_posts = posts[start:end]
    return render_template('index.html', posts=paginated_posts, page=page, total_pages=total_pages)

@app.route('/viewer_login', methods=['GET', 'POST'])
def viewer_login():
    if request.method == 'POST':
        password = request.form['password']
        if check_password_hash(viewer_hash, password):
            session['viewer'] = True
            return redirect(url_for('index'))
        flash('Invalid password')
    return render_template('viewer_login.html')

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == admin_user and check_password_hash(admin_hash, password):
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
        flash('Invalid credentials')
    return render_template('admin_login.html')

@app.route('/logout')
def logout():
    session.pop('admin', None)
    session.pop('viewer', None)
    return redirect(url_for('index'))

@app.route('/admin')
def admin_dashboard():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    posts = load_posts()
    return render_template('admin_dashboard.html', posts=posts)

@app.route('/admin/add', methods=['GET', 'POST'])
def add_post():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    if request.method == 'POST':
        title = request.form['title']
        body = request.form['body']
        files = request.files.getlist('files')
        media = []
        for file in files:
            if file and allowed_file(file.filename):
                filename = str(uuid.uuid4()) + "_" + secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                media.append(filename)
        posts = load_posts()
        new_id = max([p['id'] for p in posts] + [0]) + 1
        
        # Determine post date from first media file if available
        if media:
            first_file = media[0]
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], first_file)
            if first_file.lower().endswith(('.png', '.jpg', '.jpeg')):
                try:
                    img = Image.open(filepath)
                    exif = img._getexif()
                    if exif and 36867 in exif:  # DateTimeOriginal
                        date_str = exif[36867]
                        date_obj = datetime.strptime(date_str, '%Y:%m:%d %H:%M:%S')
                    else:
                        date_obj = datetime.fromtimestamp(os.path.getctime(filepath))
                except Exception:
                    date_obj = datetime.fromtimestamp(os.path.getctime(filepath))
            else:
                date_obj = datetime.fromtimestamp(os.path.getctime(filepath))
        else:
            date_obj = datetime.now()
        
        post = {'id': new_id, 'title': title, 'body': body, 'media': media, 'date': str(date_obj)}
        posts.append(post)
        save_posts(posts)
        return redirect(url_for('admin_dashboard'))
    return render_template('add_post.html')

@app.route('/admin/edit/<int:post_id>', methods=['GET', 'POST'])
def edit_post(post_id):
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    posts = load_posts()
    post = next((p for p in posts if p['id'] == post_id), None)
    if not post:
        return 'Post not found', 404
    if request.method == 'POST':
        title = request.form['title']
        body = request.form['body']
        date_str = request.form['date']
        date_obj = datetime.fromisoformat(date_str)
        files = request.files.getlist('files')
        media = post['media']  # keep old
        for file in files:
            if file and allowed_file(file.filename):
                filename = str(uuid.uuid4()) + "_" + secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                media.append(filename)
        post['title'] = title
        post['body'] = body
        post['date'] = str(date_obj)
        post['media'] = media
        save_posts(posts)
        return redirect(url_for('admin_dashboard'))
    return render_template('edit_post.html', post=post)

@app.route('/admin/delete/<int:post_id>')
def delete_post(post_id):
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    posts = load_posts()
    post = next((p for p in posts if p['id'] == post_id), None)
    if post:
        for m in post['media']:
            try:
                os.remove(os.path.join(UPLOAD_FOLDER, m))
            except FileNotFoundError:
                pass
        posts = [p for p in posts if p['id'] != post_id]
        save_posts(posts)
    return redirect(url_for('admin_dashboard'))

@app.route('/post/<int:post_id>')
def view_post(post_id):
    if not session.get('viewer'):
        return redirect(url_for('viewer_login'))
    posts = load_posts()
    post = next((p for p in posts if p['id'] == post_id), None)
    if not post:
        return 'Post not found', 404
    page = request.args.get('page', 1, type=int)
    return render_template('post.html', post=post, page=page)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=os.getenv('FLASK_DEBUG', 'False').lower() == 'true')