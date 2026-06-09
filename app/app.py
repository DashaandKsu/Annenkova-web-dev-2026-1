from flask import Flask
from flask_migrate import Migrate
from sqlalchemy.exc import SQLAlchemyError

from auth import bp as auth_bp
from auth import init_login_manager
from books import bp as books_bp
from reviews import bp as reviews_bp
from models import db
from tools import render_markdown

app = Flask(__name__)
application = app

app.config.from_pyfile('config.py')

db.init_app(app)
migrate = Migrate(app, db)

init_login_manager(app)

app.jinja_env.filters['markdown'] = render_markdown


@app.errorhandler(SQLAlchemyError)
def handle_db_error(err):
    error_message = ('Возникла ошибка при подключении к базе данных. '
                     'Повторите попытку позже.')
    return f'{error_message} (Подробнее: {err})', 500


app.register_blueprint(auth_bp)
app.register_blueprint(books_bp)
app.register_blueprint(reviews_bp)
