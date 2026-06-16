from flask import Flask, render_template, redirect, request, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, IntegerField
from wtforms.validators import DataRequired
from flask_bcrypt import Bcrypt
from flask import Flask, request, jsonify


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)    


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = "mysql+pymysql://root@localhost/laundry"
app.config['SECRET_KEY'] = 'secret_key_here'

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

class User(db.Model):
    __tablename__ = 'user'  # Pastikan nama tabel sesuai
    id_user = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    password = db.Column(db.String(100), nullable=False)

class Customer(db.Model):
    id_customer = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(80), unique=True, nullable=False)
    phone = db.Column(db.String(255), nullable=False)
    alamat = db.Column(db.String(255), nullable=False)


class Transaksi(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    id_customer = db.Column(db.Integer, db.ForeignKey('customer.id_customer'), nullable=False)
    id_user = db.Column(db.Integer, db.ForeignKey('user.id_user'), nullable=False)
    tgl_masuk = db.Column(db.Date)
    tgl_keluar = db.Column(db.Date)
    pelayanan = db.Column(db.String(50))
    antarJemput = db.Column(db.String(255))
    berat = db.Column(db.Integer)
    harga_per_kg = db.Column(db.Integer)
    total_harga = db.Column(db.Integer)
    status = db.Column(db.String(255))


class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Sign Up')

class CustomerForm(FlaskForm):
    id_customer = IntegerField('id_customer', validators=[DataRequired()])
    nama = StringField('nama', validators=[DataRequired()])
    phone = StringField('phone', validators=[DataRequired()])
    alamat = StringField('alamat', validators=[DataRequired()])
    submit = SubmitField('tambah_user')


class TransaksiForm(FlaskForm):
    id_customer = IntegerField('ID Customer', validators=[DataRequired()])
    id_user = IntegerField('ID User', validators=[DataRequired()])
    tgl_masuk = StringField('Tanggal Masuk', validators=[DataRequired()])
    tgl_keluar = StringField('Tanggal Keluar', validators=[DataRequired()])
    pelayanan = StringField('Pelayanan', validators=[DataRequired()])
    antarJemput = StringField('Antar/Jemput', validators=[DataRequired()])
    berat = IntegerField('Berat', validators=[DataRequired()])
    harga_per_kg = IntegerField('Harga per KG', validators=[DataRequired()])
    total_harga = IntegerField('Total Harga', validators=[DataRequired()])
    status = StringField('Status', validators=[DataRequired()])
    submit = SubmitField('Tambah')


@app.route('/', methods=['GET', 'POST'])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user:
            if bcrypt.check_password_hash(user.password, form.password.data):
                flash('Login berhasil!', 'success')
                session['is_logged_in'] = True
                session['username'] = user.username
                return redirect(url_for('home'))
            else:
                flash('Login gagal. Password salah!!', 'error')
        else:
            flash('Login gagal. Periksa kembali username Anda.', 'error')

    return render_template('login.html', form=form)

@app.route('/home')
def home():
    if 'is_logged_in' in session:
        username = session['username']
        
        # Correct the query here
        transaksi = db.session.query(
            Transaksi.id, Customer.nama, Customer.phone, Customer.alamat,
            Transaksi.tgl_masuk, Transaksi.tgl_keluar, Transaksi.pelayanan,
            Transaksi.antarJemput, Transaksi.berat, Transaksi.harga_per_kg,
            Transaksi.total_harga, Transaksi.status
        ).join(Customer, Transaksi.id_customer == Customer.id_customer) \
         .join(User, Transaksi.id_user == User.id_user).all()

        return render_template('home.html', username=username, transaksi=transaksi)
    else:
        flash('Please log in first.', 'error')
        return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.clear()  # Menghapus semua data sesi
    flash('Anda telah berhasil keluar', 'success')
    return redirect(url_for('login'))

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    form = RegistrationForm()

    if form.validate_on_submit():
        existing_user = User.query.filter_by(username=form.username.data).first()
        if existing_user:
            flash('Username sudah terpakai. Silakan pilih username lain.', 'error')
        else:
            paswd_hash = bcrypt.generate_password_hash(form.password.data)
            new_user = User(username=form.username.data, password=paswd_hash)
            db.session.add(new_user)
            db.session.commit()
            flash('Pendaftaran berhasil. Silakan klik login.', 'success')
            return redirect(url_for('signup'))

    return render_template('signup.html', form=form)

@app.route('/tambah_transaksi', methods=['GET', 'POST'])
def tambah_transaksi():
    form = TransaksiForm()

    if form.validate_on_submit():
        # Mengambil data dari form
        id_customer = form.id_customer.data
        existing_customer = Customer.query.get(id_customer)
        id_user = form.id_user.data
        existing_user = User.query.get(id_user)

        if not existing_customer:
            flash('ID Customer tidak terdaftar. Silakan pilih ID Customer yang valid.', 'error_id_ada')
            return render_template('add.html', form=form)
        if not existing_user:
            flash('ID User tidak terdaftar. Silakan pilih ID User yang valid.', 'error_id_ada')
            return render_template('add.html', form=form)

        # Membuat transaksi baru
        tgl_masuk = form.tgl_masuk.data
        tgl_keluar = form.tgl_keluar.data
        pelayanan = form.pelayanan.data
        antarJemput = form.antarJemput.data
        berat = form.berat.data
        harga_per_kg = form.harga_per_kg.data
        total_harga = form.total_harga.data
        status = form.status.data

        new_transaksi = Transaksi(
            id_customer=id_customer,
            id_user=id_user,
            tgl_masuk=tgl_masuk,
            tgl_keluar=tgl_keluar,
            pelayanan=pelayanan,
            antarJemput=antarJemput,
            berat=berat,
            harga_per_kg=harga_per_kg,
            total_harga=total_harga,
            status=status
        )

        db.session.add(new_transaksi)
        db.session.commit()

        flash('Transaksi berhasil ditambahkan', 'success')
        return redirect(url_for('home'))

    return render_template('add.html', form=form)

@app.route('/update_transaksi/<int:transaksi_id>', methods=['GET', 'POST'])
def update_transaksi(transaksi_id):
    form = TransaksiForm()

    transaksi = Transaksi.query.get(transaksi_id)
    if not transaksi:
        return render_template('error.html', error_message='Transaksi tidak ditemukan')

    if request.method == 'POST':
        # Mengambil data dari form
        new_id_customer = form.id_customer.data

        # Cek apakah id_customer baru ada di database
        existing_customer = Customer.query.get(new_id_customer)
        if not existing_customer:
            flash('ID Customer tidak terdaftar. Silakan pilih ID Customer yang valid.', 'error_id_ada')
            return render_template('update_transaksi.html', transaksi=transaksi, form=form)

        # Melakukan pembaruan data transaksi
        transaksi.id_customer = new_id_customer
        transaksi.tgl_masuk = form.tgl_masuk.data
        transaksi.tgl_keluar = form.tgl_keluar.data
        transaksi.pelayanan = form.pelayanan.data
        transaksi.berat = form.berat.data
        transaksi.harga_per_kg = form.harga_per_kg.data
        transaksi.total_harga = form.total_harga.data
        transaksi.status = form.status.data

        db.session.commit()

        flash('Transaksi berhasil diperbarui', 'success')
        return redirect(url_for('home'))

    # Mengisi nilai-nilai form dengan data transaksi saat ini
    form.id_customer.data = transaksi.id_customer
    form.tgl_masuk.data = transaksi.tgl_masuk
    form.tgl_keluar.data = transaksi.tgl_keluar
    form.pelayanan.data = transaksi.pelayanan
    form.berat.data = transaksi.berat
    form.harga_per_kg.data = transaksi.harga_per_kg
    form.total_harga.data = transaksi.total_harga
    form.status.data = transaksi.status

    return render_template('update_transaksi.html', transaksi=transaksi, form=form)


@app.route('/hapus_transaksi/<int:transaksi_id>', methods=['GET'])
def hapus_transaksi(transaksi_id):
    transaksi = Transaksi.query.get(transaksi_id)
    if not transaksi:
        return render_template('error.html', error_message='Transaksi tidak ditemukan')

    # Menghapus transaksi dari database
    db.session.delete(transaksi)
    db.session.commit()

    return redirect(url_for('home'))


# user


@app.route('/users')
def list_users():
    if 'is_logged_in' in session:
        username = session['username'] 
        cust = Customer.query.all() 
        return render_template('home_cust.html', username=username, cust=cust)  
    else:
        return redirect(url_for('login'))


@app.route('/create_cust', methods=['GET', 'POST'])
def create_cust():
    form = CustomerForm()

    if form.validate_on_submit():
        existing_customer = Customer.query.filter_by(id_customer=form.id_customer.data).first()
        if existing_customer:
            flash('ID Pelanggan sudah terpakai. Silakan pilih ID Pelanggan lain.', 'error')
        else:
            new_customer = Customer(id_customer=form.id_customer.data, nama=form.nama.data, phone=form.phone.data, alamat=form.alamat.data)
            db.session.add(new_customer)
            db.session.commit()
            flash('Pelanggan berhasil ditambahkan.', 'success')
            return redirect(url_for('list_users'))

    return render_template('create_cust.html', form=form)


@app.route('/update_cust/<int:user_id>', methods=['GET', 'POST'])
def update_cust(user_id):
    form = CustomerForm()

    user = Customer.query.get(user_id)
    if not user:
        return render_template('error.html', error_message='Pengguna tidak ditemukan')

    if request.method == 'POST':
        # Mengambil data dari form
        user.nama = form.nama.data
        user.phone = form.phone.data
        user.alamat = form.alamat.data

        db.session.commit()

        flash('Pengguna berhasil diperbarui', 'success')
        return redirect(url_for('list_users'))

    # Mengisi nilai-nilai form dengan data user saat ini
    form.nama.data = user.nama
    form.phone.data = user.phone
    form.alamat.data = user.alamat

    return render_template('update_cust.html', user=user, form=form)


@app.route('/delete_cust/<int:user_id>', methods=['GET'])
def delete_cust(user_id):
    user = Customer.query.get(user_id)
    if not user:
        return render_template('error.html', error_message='Pengguna tidak ditemukan')

    # Menghapus user dari database
    db.session.delete(user)
    db.session.commit()

    flash('Pengguna berhasil dihapus', 'success')

    return redirect(url_for('list_users'))

@app.route('/search_customer', methods=['GET'])
def search_customer():
    # Ambil parameter pencarian dari URL
    search_query = request.args.get('search')

    if search_query:
        # Cari customer yang nama-nya mengandung string pencarian
        customers = Customer.query.filter(Customer.nama.like(f"%{search_query}%")).all()
    else:
        # Jika tidak ada query pencarian, tampilkan semua customer
        customers = Customer.query.all()

    # Ambil username dari session jika pengguna sudah login
    if 'is_logged_in' in session:
        username = session['username']
        return render_template('home_cust.html', username=username, cust=customers)
    else:
        return redirect(url_for('login'))



if __name__ == '__main__':
    with app.app_context(): 
        db.create_all()
    app.run(debug=True)
