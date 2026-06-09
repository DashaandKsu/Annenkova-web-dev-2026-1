from functools import wraps

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import LoginManager, current_user, login_required, login_user, logout_user

from models import User, db

bp = Blueprint('auth', __name__, url_prefix='/auth')

UNAUTHENTICATED_MESSAGE = 'Для выполнения данного действия необходимо пройти процедуру аутентификации.'
FORBIDDEN_MESSAGE = 'У вас недостаточно прав для выполнения данного действия.'


def init_login_manager(app):
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.login_message = UNAUTHENTICATED_MESSAGE
    login_manager.login_message_category = 'warning'
    login_manager.user_loader(load_user)
    login_manager.init_app(app)


def load_user(user_id):
    return db.session.execute(db.select(User).filter_by(id=user_id)).scalar()


def roles_required(*role_names):
    """Декоратор для роутов: пускает только пользователей с одной из указанных ролей."""
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if not current_user.is_authenticated:
                flash(UNAUTHENTICATED_MESSAGE, 'warning')
                return redirect(url_for('auth.login', next=request.path))
            if current_user.role.name not in role_names:
                flash(FORBIDDEN_MESSAGE, 'danger')
                return redirect(url_for('books.index'))
            return view(*args, **kwargs)
        return wrapped_view
    return decorator


@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        login_value = request.form.get('login')
        password = request.form.get('password')
        remember = request.form.get('remember') == 'on'

        if login_value and password:
            user = db.session.execute(db.select(User).filter_by(login=login_value)).scalar()
            if user and user.check_password(password):
                login_user(user, remember=remember)
                flash('Вы успешно аутентифицированы.', 'success')
                next_page = request.args.get('next')
                return redirect(next_page or url_for('books.index'))

        flash('Невозможно аутентифицироваться с указанными логином и паролем', 'danger')

    return render_template('auth/login.html')


@bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(request.referrer or url_for('books.index'))
