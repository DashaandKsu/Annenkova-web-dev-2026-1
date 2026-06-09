import os
from datetime import datetime
from typing import List, Optional

from flask import url_for
from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Column, ForeignKey, Integer, MetaData, String, Table, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention={
        'ix': 'ix_%(column_0_label)s',
        'uq': 'uq_%(table_name)s_%(column_0_name)s',
        'ck': 'ck_%(table_name)s_%(constraint_name)s',
        'fk': 'fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s',
        'pk': 'pk_%(table_name)s',
    })


db = SQLAlchemy(model_class=Base)


# Соединительная таблица «многие ко многим» книги-жанры
book_genres = Table(
    'book_genres',
    db.metadata,
    Column('book_id', ForeignKey('books.id', ondelete='CASCADE'), primary_key=True),
    Column('genre_id', ForeignKey('genres.id', ondelete='CASCADE'), primary_key=True),
)


class Role(Base):
    __tablename__ = 'roles'

    ADMIN = 'Администратор'
    MODERATOR = 'Модератор'
    USER = 'Пользователь'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    description: Mapped[str] = mapped_column(Text)

    def __repr__(self):
        return '<Role %r>' % self.name


class User(Base, UserMixin):
    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    login: Mapped[str] = mapped_column(String(100), unique=True)
    password_hash: Mapped[str] = mapped_column(String(200))
    last_name: Mapped[str] = mapped_column(String(100))
    first_name: Mapped[str] = mapped_column(String(100))
    middle_name: Mapped[Optional[str]] = mapped_column(String(100))
    role_id: Mapped[int] = mapped_column(ForeignKey('roles.id'))

    role: Mapped['Role'] = relationship(lazy=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def full_name(self):
        parts = [self.last_name, self.first_name, self.middle_name]
        return ' '.join(part for part in parts if part)

    @property
    def is_admin(self):
        return self.role.name == Role.ADMIN

    @property
    def is_moderator(self):
        return self.role.name == Role.MODERATOR

    @property
    def is_user(self):
        return self.role.name == Role.USER

    def __repr__(self):
        return '<User %r>' % self.login


class Genre(Base):
    __tablename__ = 'genres'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)

    def __repr__(self):
        return '<Genre %r>' % self.name


class ReviewStatus(Base):
    __tablename__ = 'review_statuses'

    PENDING = 'На рассмотрении'
    APPROVED = 'Одобрена'
    REJECTED = 'Отклонена'

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)

    def __repr__(self):
        return '<ReviewStatus %r>' % self.name


class Cover(Base):
    __tablename__ = 'covers'

    id: Mapped[int] = mapped_column(primary_key=True)
    file_name: Mapped[str] = mapped_column(String(150))
    mime_type: Mapped[str] = mapped_column(String(100))
    md5_hash: Mapped[str] = mapped_column(String(32))
    book_id: Mapped[int] = mapped_column(ForeignKey('books.id', ondelete='CASCADE'))

    @property
    def storage_filename(self):
        # Файл называем по md5-хэшу, а не по id записи: так обложки с одинаковым
        # содержимым (но у разных книг, ведь поле book_id обязательное) хранятся
        # в файловой системе одним файлом, а не дублируются.
        _, ext = os.path.splitext(self.file_name)
        return self.md5_hash + ext

    @property
    def url(self):
        return url_for('books.cover', cover_id=self.id)

    def __repr__(self):
        return '<Cover %r>' % self.file_name


class Book(Base):
    __tablename__ = 'books'

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    year: Mapped[int] = mapped_column(Integer)
    publisher: Mapped[str] = mapped_column(String(200))
    author: Mapped[str] = mapped_column(String(200))
    pages: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)

    genres: Mapped[List['Genre']] = relationship(secondary=book_genres)
    cover: Mapped[Optional['Cover']] = relationship(uselist=False, cascade='all, delete-orphan')
    reviews: Mapped[List['Review']] = relationship(back_populates='book', cascade='all, delete-orphan')

    @property
    def approved_reviews(self):
        # На странице книги и в среднем рейтинге учитываются только
        # рецензии, прошедшие модерацию (статус «Одобрена»).
        return [review for review in self.reviews if review.status.name == ReviewStatus.APPROVED]

    @property
    def rating(self):
        approved = self.approved_reviews
        if not approved:
            return 0
        return sum(review.rating for review in approved) / len(approved)

    @property
    def reviews_count(self):
        return len(self.approved_reviews)

    def __repr__(self):
        return '<Book %r>' % self.title


class Review(Base):
    __tablename__ = 'reviews'

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey('books.id', ondelete='CASCADE'))
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'))
    status_id: Mapped[int] = mapped_column(ForeignKey('review_statuses.id'))
    rating: Mapped[int] = mapped_column(Integer)
    text: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(default=datetime.now)

    book: Mapped['Book'] = relationship(back_populates='reviews')
    user: Mapped['User'] = relationship(lazy=False)
    status: Mapped['ReviewStatus'] = relationship(lazy=False)

    def __repr__(self):
        return '<Review %r>' % self.id
