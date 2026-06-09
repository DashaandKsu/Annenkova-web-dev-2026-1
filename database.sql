BEGIN TRANSACTION;
CREATE TABLE book_genres (
	book_id INTEGER NOT NULL, 
	genre_id INTEGER NOT NULL, 
	CONSTRAINT pk_book_genres PRIMARY KEY (book_id, genre_id), 
	CONSTRAINT fk_book_genres_book_id_books FOREIGN KEY(book_id) REFERENCES books (id) ON DELETE CASCADE, 
	CONSTRAINT fk_book_genres_genre_id_genres FOREIGN KEY(genre_id) REFERENCES genres (id) ON DELETE CASCADE
);
INSERT INTO "book_genres" VALUES(3,1);
INSERT INTO "book_genres" VALUES(1,3);
INSERT INTO "book_genres" VALUES(2,2);
INSERT INTO "book_genres" VALUES(2,3);
CREATE TABLE books (
	id INTEGER NOT NULL, 
	title VARCHAR(200) NOT NULL, 
	description TEXT NOT NULL, 
	year INTEGER NOT NULL, 
	publisher VARCHAR(200) NOT NULL, 
	author VARCHAR(200) NOT NULL, 
	pages INTEGER NOT NULL, 
	created_at DATETIME NOT NULL, 
	CONSTRAINT pk_books PRIMARY KEY (id)
);
INSERT INTO "books" VALUES(1,'Мастер и Маргарита','**Роман** Михаила Булгакова о визите дьявола в Москву.',1967,'Художественная литература','Михаил Булгаков',480,'2026-06-09 13:06:47.421629');
INSERT INTO "books" VALUES(2,'Преступление и наказание','Роман о студенте Раскольникове и его преступлении.',1866,'Русский вестник','Фёдор Достоевский',672,'2026-06-09 13:06:47.421650');
INSERT INTO "books" VALUES(3,'Солярис','Научно-фантастический роман о контакте с разумным океаном.',1961,'МОН','Станислав Лем',288,'2026-06-09 13:06:47.421650');
CREATE TABLE covers (
	id INTEGER NOT NULL, 
	file_name VARCHAR(150) NOT NULL, 
	mime_type VARCHAR(100) NOT NULL, 
	md5_hash VARCHAR(32) NOT NULL, 
	book_id INTEGER NOT NULL, 
	CONSTRAINT pk_covers PRIMARY KEY (id), 
	CONSTRAINT fk_covers_book_id_books FOREIGN KEY(book_id) REFERENCES books (id) ON DELETE CASCADE
);
CREATE TABLE genres (
	id INTEGER NOT NULL, 
	name VARCHAR(100) NOT NULL, 
	CONSTRAINT pk_genres PRIMARY KEY (id), 
	CONSTRAINT uq_genres_name UNIQUE (name)
);
INSERT INTO "genres" VALUES(1,'Фантастика');
INSERT INTO "genres" VALUES(2,'Детектив');
INSERT INTO "genres" VALUES(3,'Роман');
INSERT INTO "genres" VALUES(4,'Поэзия');
INSERT INTO "genres" VALUES(5,'Историческая проза');
CREATE TABLE review_statuses (
	id INTEGER NOT NULL, 
	name VARCHAR(100) NOT NULL, 
	CONSTRAINT pk_review_statuses PRIMARY KEY (id), 
	CONSTRAINT uq_review_statuses_name UNIQUE (name)
);
INSERT INTO "review_statuses" VALUES(1,'На рассмотрении');
INSERT INTO "review_statuses" VALUES(2,'Одобрена');
INSERT INTO "review_statuses" VALUES(3,'Отклонена');
CREATE TABLE reviews (
	id INTEGER NOT NULL, 
	book_id INTEGER NOT NULL, 
	user_id INTEGER NOT NULL, 
	status_id INTEGER NOT NULL, 
	rating INTEGER NOT NULL, 
	text TEXT NOT NULL, 
	created_at DATETIME NOT NULL, 
	CONSTRAINT pk_reviews PRIMARY KEY (id), 
	CONSTRAINT fk_reviews_book_id_books FOREIGN KEY(book_id) REFERENCES books (id) ON DELETE CASCADE, 
	CONSTRAINT fk_reviews_user_id_users FOREIGN KEY(user_id) REFERENCES users (id) ON DELETE CASCADE, 
	CONSTRAINT fk_reviews_status_id_review_statuses FOREIGN KEY(status_id) REFERENCES review_statuses (id)
);
INSERT INTO "reviews" VALUES(1,1,3,2,5,'Прекрасная книга, перечитываю уже не первый раз!','2026-06-09 13:06:47.425006');
INSERT INTO "reviews" VALUES(2,2,3,3,4,'Сильное произведение, но читается тяжело.','2026-06-09 13:06:47.425009');
INSERT INTO "reviews" VALUES(3,3,3,2,3,'Интересная идея, но местами затянуто.','2026-06-09 13:06:47.425009');
INSERT INTO "reviews" VALUES(4,1,2,2,5,'Шедевр мировой литературы.','2026-06-09 13:06:47.425010');
CREATE TABLE roles (
	id INTEGER NOT NULL, 
	name VARCHAR(100) NOT NULL, 
	description TEXT NOT NULL, 
	CONSTRAINT pk_roles PRIMARY KEY (id), 
	CONSTRAINT uq_roles_name UNIQUE (name)
);
INSERT INTO "roles" VALUES(1,'Администратор','Имеет полный доступ к системе, в том числе к созданию и удалению книг');
INSERT INTO "roles" VALUES(2,'Модератор','Может редактировать данные книг и модерировать рецензии');
INSERT INTO "roles" VALUES(3,'Пользователь','Может оставлять рецензии');
CREATE TABLE users (
	id INTEGER NOT NULL, 
	login VARCHAR(100) NOT NULL, 
	password_hash VARCHAR(200) NOT NULL, 
	last_name VARCHAR(100) NOT NULL, 
	first_name VARCHAR(100) NOT NULL, 
	middle_name VARCHAR(100), 
	role_id INTEGER NOT NULL, 
	CONSTRAINT pk_users PRIMARY KEY (id), 
	CONSTRAINT uq_users_login UNIQUE (login), 
	CONSTRAINT fk_users_role_id_roles FOREIGN KEY(role_id) REFERENCES roles (id)
);
INSERT INTO "users" VALUES(1,'admin','scrypt:32768:8:1$ahIWa8Inr59Rlzn6$6a5f2105a96a78d08109323c1865852bdab99874c6c222cf9384480b57507d8c379b5533d2f98eb5428992b347be8df757c670b2540491a7efd04421ac251e6b','Кузнецова','Анна','Викторовна',1);
INSERT INTO "users" VALUES(2,'moderator','scrypt:32768:8:1$SOYSEtJoa1S4mufz$765e707d62397161527552b12b75098e646b5afa52b0b6e593a285aa59f257d0fc18baef78a5c4eda224457ba298ebe5e7d2b75e58982d7c907260dc4050d464','Смирнов','Олег','Игоревич',2);
INSERT INTO "users" VALUES(3,'user','scrypt:32768:8:1$mvVShse946MZntEJ$c534b10f5f41e73c4a841ac2325213e7ab30d335875d64c0592c957d7858ec6fb699accd5740db87fd845756e5e828c389c0be1a1fe16bfb651d9d9b513b0e58','Соколова','Мария','Павловна',3);
COMMIT;
