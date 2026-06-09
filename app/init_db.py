from app import app, db
from models import Book, Genre, Review, ReviewStatus, Role, User

with app.app_context():
    db.create_all()

    if db.session.query(Role).first():
        print('БД уже инициализирована')
    else:
        admin_role = Role(name=Role.ADMIN, description='Имеет полный доступ к системе, в том числе к созданию и удалению книг')
        moderator_role = Role(name=Role.MODERATOR, description='Может редактировать данные книг и модерировать рецензии')
        user_role = Role(name=Role.USER, description='Может оставлять рецензии')
        db.session.add_all([admin_role, moderator_role, user_role])
        db.session.flush()

        genres = [Genre(name=name) for name in ['Фантастика', 'Детектив', 'Роман', 'Поэзия', 'Историческая проза']]
        db.session.add_all(genres)
        db.session.flush()

        statuses = [ReviewStatus(name=name) for name in
                    [ReviewStatus.PENDING, ReviewStatus.APPROVED, ReviewStatus.REJECTED]]
        db.session.add_all(statuses)
        db.session.flush()
        pending_status, approved_status, rejected_status = statuses

        admin = User(login='admin', last_name='Кузнецова', first_name='Анна', middle_name='Викторовна', role_id=admin_role.id)
        admin.set_password('Admin1234!')

        moderator = User(login='moderator', last_name='Смирнов', first_name='Олег', middle_name='Игоревич', role_id=moderator_role.id)
        moderator.set_password('Moderator1234!')

        user = User(login='user', last_name='Соколова', first_name='Мария', middle_name='Павловна', role_id=user_role.id)
        user.set_password('User1234!')

        db.session.add_all([admin, moderator, user])
        db.session.flush()

        books = [
            Book(
                title='Мастер и Маргарита',
                description='**Роман** Михаила Булгакова о визите дьявола в Москву.',
                year=1967,
                publisher='Художественная литература',
                author='Михаил Булгаков',
                pages=480,
                genres=[genres[2]],
            ),
            Book(
                title='Преступление и наказание',
                description='Роман о студенте Раскольникове и его преступлении.',
                year=1866,
                publisher='Русский вестник',
                author='Фёдор Достоевский',
                pages=672,
                genres=[genres[1], genres[2]],
            ),
            Book(
                title='Солярис',
                description='Научно-фантастический роман о контакте с разумным океаном.',
                year=1961,
                publisher='Czytelnik',
                author='Станислав Лем',
                pages=288,
                genres=[genres[0]],
            ),
        ]
        db.session.add_all(books)
        db.session.flush()

        reviews = [
            Review(book=books[0], user=user, status=approved_status,
                   rating=5, text='Прекрасная книга, перечитываю уже не первый раз!'),
            Review(book=books[1], user=user, status=pending_status,
                   rating=4, text='Сильное произведение, но читается тяжело.'),
            Review(book=books[2], user=user, status=pending_status,
                   rating=3, text='Интересная идея, но местами затянуто.'),
            Review(book=books[0], user=moderator, status=pending_status,
                   rating=5, text='Шедевр мировой литературы.'),
        ]
        db.session.add_all(reviews)

        db.session.commit()
        print('БД инициализирована')
