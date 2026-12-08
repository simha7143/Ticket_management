from sqlalchemy import func

from models import Comment, Ticket, User
from seed import seed_data


def test_seed_data_inserts_expected_records_and_is_idempotent(db_session):
    first_result = seed_data(db_session)

    assert first_result == (5, 12, 12)
    assert db_session.query(func.count(User.id)).scalar() == 5
    assert db_session.query(func.count(Ticket.id)).scalar() == 12
    assert db_session.query(func.count(Comment.id)).scalar() == 12

    second_result = seed_data(db_session)

    assert second_result == (0, 0, 0)
    assert db_session.query(func.count(User.id)).scalar() == 5
    assert db_session.query(func.count(Ticket.id)).scalar() == 12
    assert db_session.query(func.count(Comment.id)).scalar() == 12
