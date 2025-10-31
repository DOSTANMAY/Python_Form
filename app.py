from flask import Flask, render_template, request, redirect, flash, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

app.secret_key = "supersecretkey"
app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///dos.db"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

db = SQLAlchemy(app)

class DosDB(db.Model):
    sno = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    phn = db.Column(db.String(15), nullable=False)
    msg = db.Column(db.Text, nullable=False)
    image = db.Column(db.String(300))
    date_created = db.Column(db.DateTime, default=datetime.utcnow)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        name = request.form['name']
        phn = request.form['phn']
        msg = request.form['msg']
        image_file = request.files['image']

        image_filename = None
        if image_file and allowed_file(image_file.filename):
            filename = secure_filename(image_file.filename)
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            image_file.save(save_path)
            image_filename = filename
        elif image_file and image_file.filename != '':
            flash('Invalid file type! Only JPG, JPEG, PNG allowed.')
            return redirect(request.url)

        entry = DosDB(name=name, phn=phn, msg=msg, image=image_filename)
        db.session.add(entry)
        db.session.commit()
        flash('Form submitted successfully!')
        return redirect('/')

    return render_template('index.html')

@app.route('/admin')
def admin():
    all_entries = DosDB.query.order_by(DosDB.date_created.desc()).all()
    return render_template('admin.html', entries=all_entries)

# ✅ UPDATE route
@app.route('/update/<int:sno>', methods=['GET', 'POST'])
def update(sno):
    entry = DosDB.query.get_or_404(sno)
    if request.method == 'POST':
        entry.name = request.form['name']
        entry.phn = request.form['phn']
        entry.msg = request.form['msg']

        image_file = request.files['image']
        if image_file and allowed_file(image_file.filename):
            filename = secure_filename(image_file.filename)
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            image_file.save(save_path)
            entry.image = filename  # update image

        db.session.commit()
        flash('Data updated successfully!')
        return redirect(url_for('admin'))

    return render_template('update.html', entry=entry)

# ✅ DELETE route
@app.route('/delete/<int:sno>')
def delete(sno):
    entry = DosDB.query.get_or_404(sno)
    db.session.delete(entry)
    db.session.commit()
    flash('Entry deleted successfully!')
    return redirect(url_for('admin'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=8080)
