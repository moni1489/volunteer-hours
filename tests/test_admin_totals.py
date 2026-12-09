from datetime import date
from decimal import Decimal

import pytest

from app import create_app, db
from app.admin import ADMIN_KEY
from app.models import Student, VolunteerEntry


@pytest.fixture
def client_with_data():
    app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite://", "WTF_CSRF_ENABLED": False})
    with app.app_context():
        db.create_all()
        s = Student(full_name="Test Student One", class_name="10A", email="test1@example.com")
        db.session.add(s)
        db.session.flush()
        for hours, status in [(Decimal("4.0"), "approved"), (Decimal("3.5"), "approved"), (Decimal("9.0"), "pending")]:
            db.session.add(VolunteerEntry(student_id=s.id, date_start=date(2026, 11, 1), date_end=date(2026, 11, 2),
                                          description="x", hours=hours, status=status))
        db.session.commit()
    client = app.test_client()
    with client.session_transaction() as sess:
        sess[ADMIN_KEY] = 1
    return client


def test_totals_sum_only_approved_hours(client_with_data):
    body = client_with_data.get("/admin").get_data(as_text=True)
    assert "Итого подтверждено по ученикам" in body
    assert "7.5" in body
    assert "9.0" not in body.split("Итого подтверждено")[1].split("</table>")[0]
