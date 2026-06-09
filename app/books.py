import os

from flask import (Blueprint, current_app, flash, redirect, render_template,
                   request, send_from_directory, url_for)
from flask_login import current_user, login_required
from sqlalchemy.exc import IntegrityError

from auth import roles_required
from models import Book, Cover, Genre, Review, ReviewStatus, Role, db
from tools import CoverSaver, sanitize

bp = Blueprint('books', __name__)

PER_PAGE = 10
SAVE_ERROR_MESSAGE = 'При сохранении данных возникла ошибка. Проверьте корректность введённых данных.'

BOOK_FIELDS = ['title', 'description', 'year', 'publisher', 'author', 'pages']
INT_FIELDS = ['year', 'pages']


def book_params():
    params = {}
    for field in BOOK_FIELDS:
        value = request.form.get(field, '').strip()
        if field in INT_FIELDS:
            params[field] = int(value) if value.isdigit() else None
        else:
            params[field] = value
    params['description'] = sanitize(params['description'])
    return params


def selected_genre_ids():
    return [int(value) for value in request.form.getlist('genre_ids') if value.isdigit()]


def selected_genres():
    ids = selected_genre_ids()
    if not ids:
        return []
    return db.session.execute(db.select(Genre).filter(Genre.id.in_(ids))).scalars().all()


def all_genres():
    return db.session.execute(db.select(Genre).order_by(Genre.name)).scalars()


@bp.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    query = db.select(Book).order_by(Book.year.desc(), Book.id.desc())
    pagination = db.paginate(query, page=page, per_page=PER_PAGE)
    return render_template('books/index.html', books=pagination.items, pagination=pagination)


@bp.route('/books/<int:book_id>')
def show(book_id):
    book = db.get_or_404(Book, book_id)
    user_review = None
    if current_user.is_authenticated:
        user_review = db.session.execute(
            db.select(Review).filter_by(book_id=book_id, user_id=current_user.id)
        ).scalar()
    return render_template('books/show.html', book=book, user_review=user_review)


@bp.route('/covers/<int:cover_id>')
def cover(cover_id):
    cover_obj = db.get_or_404(Cover, cover_id)
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], cover_obj.storage_filename)


@bp.route('/books/new')
@roles_required(Role.ADMIN)
def new():
    return render_template('books/new.html', book=Book(), genres=all_genres(), checked_genre_ids=[])


@bp.route('/books', methods=['POST'])
@roles_required(Role.ADMIN)
def create():
    file = request.files.get('cover')
    book = Book(**book_params())

    try:
        if file is None or not file.filename:
            raise ValueError('Не выбран файл с обложкой')

        book.genres = selected_genres()
        db.session.add(book)
        db.session.flush()

        CoverSaver(file).save(book.id)
        db.session.commit()
    except (IntegrityError, ValueError):
        db.session.rollback()
        flash(SAVE_ERROR_MESSAGE, 'danger')
        return render_template('books/new.html', book=book, genres=all_genres(),
                               checked_genre_ids=selected_genre_ids())

    flash(f'Книга «{book.title}» успешно добавлена.', 'success')
    return redirect(url_for('books.show', book_id=book.id))


@bp.route('/books/<int:book_id>/edit')
@roles_required(Role.ADMIN, Role.MODERATOR)
def edit(book_id):
    book = db.get_or_404(Book, book_id)
    checked_genre_ids = [genre.id for genre in book.genres]
    return render_template('books/edit.html', book=book, genres=all_genres(), checked_genre_ids=checked_genre_ids)


@bp.route('/books/<int:book_id>/edit', methods=['POST'])
@roles_required(Role.ADMIN, Role.MODERATOR)
def update(book_id):
    book = db.get_or_404(Book, book_id)
    params = book_params()

    try:
        for field, value in params.items():
            setattr(book, field, value)
        book.genres = selected_genres()
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash(SAVE_ERROR_MESSAGE, 'danger')
        return render_template('books/edit.html', book=book, genres=all_genres(),
                               checked_genre_ids=selected_genre_ids())

    flash(f'Книга «{book.title}» успешно обновлена.', 'success')
    return redirect(url_for('books.show', book_id=book.id))


@bp.route('/books/<int:book_id>/delete', methods=['POST'])
@roles_required(Role.ADMIN)
def delete(book_id):
    book = db.get_or_404(Book, book_id)
    title = book.title
    cover_obj = book.cover

    try:
        db.session.delete(book)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash('При удалении книги возникла ошибка.', 'danger')
        return redirect(url_for('books.index'))

    if cover_obj is not None:
        remove_cover_file_if_unused(cover_obj)

    flash(f'Книга «{title}» была успешно удалена.', 'success')
    return redirect(url_for('books.index'))


def remove_cover_file_if_unused(cover_obj):
    """Удаляет файл обложки из файловой системы, если на него больше никто не ссылается
    (несколько записей Cover могут указывать на один и тот же файл по md5-хэшу)."""
    still_used = db.session.execute(
        db.select(Cover).filter_by(md5_hash=cover_obj.md5_hash)
    ).scalar()
    if still_used is not None:
        return
    file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], cover_obj.storage_filename)
    if os.path.exists(file_path):
        os.remove(file_path)


@bp.route('/books/<int:book_id>/reviews/new')
@login_required
def new_review(book_id):
    book = db.get_or_404(Book, book_id)
    existing_review = db.session.execute(
        db.select(Review).filter_by(book_id=book_id, user_id=current_user.id)
    ).scalar()
    if existing_review is not None:
        return redirect(url_for('books.show', book_id=book_id))
    return render_template('reviews/new.html', book=book)


@bp.route('/books/<int:book_id>/reviews', methods=['POST'])
@login_required
def create_review(book_id):
    book = db.get_or_404(Book, book_id)

    existing_review = db.session.execute(
        db.select(Review).filter_by(book_id=book_id, user_id=current_user.id)
    ).scalar()
    if existing_review is not None:
        return redirect(url_for('books.show', book_id=book_id))

    rating = request.form.get('rating', type=int)
    text = sanitize(request.form.get('text'))

    if rating is None or not (0 <= rating <= 5) or not text:
        flash('При сохранении рецензии возникла ошибка. Проверьте корректность введённых данных.', 'danger')
        return render_template('reviews/new.html', book=book, rating=rating, text=text)

    pending_status = db.session.execute(
        db.select(ReviewStatus).filter_by(name=ReviewStatus.PENDING)
    ).scalar()
    review = Review(book_id=book.id, user_id=current_user.id, status=pending_status, rating=rating, text=text)

    try:
        db.session.add(review)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        flash('При сохранении рецензии возникла ошибка. Проверьте корректность введённых данных.', 'danger')
        return render_template('reviews/new.html', book=book, rating=rating, text=text)

    flash('Рецензия успешно сохранена.', 'success')
    return redirect(url_for('books.show', book_id=book.id))
