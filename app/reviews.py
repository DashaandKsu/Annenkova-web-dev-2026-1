from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from auth import roles_required
from models import Review, ReviewStatus, Role, db

bp = Blueprint('reviews', __name__, url_prefix='/reviews')

PER_PAGE = 10


def status_by_name(name):
    return db.session.execute(db.select(ReviewStatus).filter_by(name=name)).scalar()


@bp.route('/mine')
@roles_required(Role.USER)
def my():
    page = request.args.get('page', 1, type=int)
    query = (db.select(Review)
             .filter_by(user_id=current_user.id)
             .order_by(Review.created_at.desc()))
    pagination = db.paginate(query, page=page, per_page=PER_PAGE)
    return render_template('reviews/my.html', reviews=pagination.items, pagination=pagination)


@bp.route('/moderation')
@roles_required(Role.MODERATOR)
def moderation():
    page = request.args.get('page', 1, type=int)
    query = (db.select(Review)
             .join(ReviewStatus)
             .filter(ReviewStatus.name == ReviewStatus.PENDING)
             .order_by(Review.created_at))
    pagination = db.paginate(query, page=page, per_page=PER_PAGE)
    return render_template('reviews/moderation.html', reviews=pagination.items, pagination=pagination)


@bp.route('/<int:review_id>/moderate')
@roles_required(Role.MODERATOR)
def moderate(review_id):
    review = db.get_or_404(Review, review_id)
    return render_template('reviews/moderate.html', review=review)


@bp.route('/<int:review_id>/approve', methods=['POST'])
@roles_required(Role.MODERATOR)
def approve(review_id):
    review = db.get_or_404(Review, review_id)
    review.status = status_by_name(ReviewStatus.APPROVED)
    db.session.commit()
    flash('Рецензия одобрена.', 'success')
    return redirect(url_for('reviews.moderation'))


@bp.route('/<int:review_id>/reject', methods=['POST'])
@roles_required(Role.MODERATOR)
def reject(review_id):
    review = db.get_or_404(Review, review_id)
    review.status = status_by_name(ReviewStatus.REJECTED)
    db.session.commit()
    flash('Рецензия отклонена.', 'success')
    return redirect(url_for('reviews.moderation'))
