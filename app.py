import sqlite3  # modul bawaan untuk mengakses database SQLite
from flask import Flask, render_template, request, redirect, url_for  # komponen Flask yang dipakai

app = Flask(__name__)  # membuat aplikasi Flask
DB_NAME = "books.db"  # nama file database SQLite


def connectdb():  # fungsi untuk membuka koneksi database
    conn = sqlite3.connect(DB_NAME)  # membuka file database
    conn.row_factory = sqlite3.Row  # mengatur hasil query agar bisa diakses lewat nama kolom
    return conn  # mengembalikan koneksi


def init_db():  # fungsi untuk menyiapkan tabel
    conn = connectdb()  # membuka koneksi database
    conn.execute(  # menjalankan perintah pembuatan tabel
        "CREATE TABLE IF NOT EXISTS books ("  # membuat tabel books jika belum ada
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "  # kolom id sebagai primary key otomatis
        "judul VARCHAR(100) NOT NULL, "  # kolom judul wajib diisi
        "penulis VARCHAR(100) NOT NULL"  # kolom penulis wajib diisi
        ")"  # menutup daftar kolom tabel
    )  # mengakhiri pemanggilan execute
    conn.commit()  # menyimpan perubahan ke database
    conn.close()  # menutup koneksi database


# menjalankan persiapan database saat aplikasi dijalankan
init_db()  # menyiapkan tabel saat aplikasi pertama kali dijalankan


@app.route('/')  # route untuk halaman utama
def index():  # fungsi menampilkan daftar buku
    q = request.args.get('q', '').strip()  # mengambil kata kunci pencarian dari URL

    conn = connectdb()  # membuka koneksi database
    if q:  # jika ada kata kunci pencarian
        kata = f"%{q}%"  # membungkus kata kunci dengan tanda persen untuk LIKE
        books = conn.execute(  # mengambil buku yang cocok dengan pencarian
            "SELECT * FROM books WHERE judul LIKE ? OR penulis LIKE ? ORDER BY id",  # query pencarian judul atau penulis
            (kata, kata)  # mengisi parameter query dengan aman
        ).fetchall()  # mengambil semua baris hasil pencarian
    else:  # jika tidak ada kata kunci pencarian
        books = conn.execute("SELECT * FROM books ORDER BY id").fetchall()  # mengambil semua buku
    conn.close()  # menutup koneksi database

    return render_template('index.html', books=books, q=q)  # menampilkan daftar buku dan kata kunci


@app.route('/add', methods=['GET', 'POST'])  # route untuk menambah buku
def add():  # fungsi untuk menampilkan dan memproses form tambah
    judul = ''  # menyiapkan nilai awal judul
    penulis = ''  # menyiapkan nilai awal penulis
    pesan = ''  # menyiapkan pesan kesalahan

    if request.method == 'POST':  # jika form dikirim dengan metode POST
        judul = request.form.get('judul', '').strip()  # mengambil dan merapikan input judul
        penulis = request.form.get('penulis', '').strip()  # mengambil dan merapikan input penulis

        if not judul or not penulis:  # jika judul atau penulis kosong
            pesan = "Judul dan penulis wajib diisi."  # menyiapkan pesan validasi
        else:  # jika semua input valid
            conn = connectdb()  # membuka koneksi database
            conn.execute("INSERT INTO books (judul, penulis) VALUES (?, ?)", (judul, penulis))  # menyimpan data buku baru
            conn.commit()  # menyimpan perubahan ke database
            conn.close()  # menutup koneksi database
            return redirect(url_for('index'))  # kembali ke halaman utama setelah berhasil

    return render_template('add.html', judul=judul, penulis=penulis, pesan=pesan)  # menampilkan form tambah buku


@app.route('/edit/<int:id>', methods=['GET', 'POST'])  # route untuk mengubah buku berdasarkan id
def edit(id):  # fungsi untuk menampilkan dan memproses form edit
    conn = connectdb()  # membuka koneksi database
    book = conn.execute("SELECT * FROM books WHERE id = ?", (id,)).fetchone()  # mengambil data buku yang akan diubah

    if book is None:  # jika data buku tidak ditemukan
        conn.close()  # menutup koneksi database
        return "Data buku tidak ditemukan.", 404  # menampilkan pesan data tidak ditemukan

    judul = book['judul']  # mengambil judul dari data buku
    penulis = book['penulis']  # mengambil penulis dari data buku
    pesan = ''  # menyiapkan pesan kesalahan

    if request.method == 'POST':  # jika form dikirim dengan metode POST
        judul = request.form.get('judul', '').strip()  # mengambil dan merapikan input judul
        penulis = request.form.get('penulis', '').strip()  # mengambil dan merapikan input penulis

        if not judul or not penulis:  # jika judul atau penulis kosong
            pesan = "Judul dan penulis wajib diisi."  # menyiapkan pesan validasi
        else:  # jika semua input valid
            conn.execute("UPDATE books SET judul = ?, penulis = ? WHERE id = ?", (judul, penulis, id))  # memperbarui data buku
            conn.commit()  # menyimpan perubahan ke database
            conn.close()  # menutup koneksi database
            return redirect(url_for('index'))  # kembali ke halaman utama setelah berhasil

    conn.close()  # menutup koneksi database
    return render_template('edit.html', id=id, judul=judul, penulis=penulis, pesan=pesan)  # menampilkan form edit buku


@app.route('/delete/<int:id>', methods=['POST'])  # route untuk menghapus buku berdasarkan id
def delete(id):  # fungsi untuk menghapus data buku
    conn = connectdb()  # membuka koneksi database
    conn.execute("DELETE FROM books WHERE id = ?", (id,))  # menghapus data buku sesuai id
    conn.commit()  # menyimpan perubahan ke database
    conn.close()  # menutup koneksi database
    return redirect(url_for('index'))  # kembali ke halaman utama setelah berhasil


if __name__ == '__main__':  # jika file dijalankan langsung
    app.run(host='0.0.0.0', port=6001, debug=True)  # menjalankan server di port 6001
