import hashlib
import os

import bleach
import markdown as md
from flask import current_app
from markupsafe import Markup
from werkzeug.utils import secure_filename

from models import Cover, db

# Дополнительно к стандартному набору bleach разрешаем теги, которые
# может сгенерировать markdown из текста описания/рецензии.
ALLOWED_TAGS = list(bleach.sanitizer.ALLOWED_TAGS) + [
    'p', 'h1', 'h2', 'h3', 'h4', 'br', 'pre', 'span', 'img',
]


def sanitize(text):
    """Экранирует потенциально опасные теги во введённом пользователем тексте."""
    return bleach.clean(text or '', tags=ALLOWED_TAGS, strip=True)


def render_markdown(text):
    """Преобразует текст из Markdown в HTML для вывода на страницу."""
    html = md.markdown(text or '', extensions=['nl2br'])
    return Markup(html)


class CoverSaver:
    def __init__(self, file):
        self.file = file

    def save(self, book_id):
        md5_hash = hashlib.md5(self.file.read()).hexdigest()
        self.file.seek(0)

        cover = Cover(
            file_name=secure_filename(self.file.filename),
            mime_type=self.file.mimetype,
            md5_hash=md5_hash,
            book_id=book_id,
        )
        db.session.add(cover)
        db.session.flush()

        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], cover.storage_filename)
        if not os.path.exists(file_path):
            self.file.save(file_path)

        return cover
