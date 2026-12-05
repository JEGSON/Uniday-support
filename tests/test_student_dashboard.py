import re
import time
from unittest.mock import patch

import pytest
from bson import ObjectId

from app import create_app
from services.auth import User


@pytest.fixture
def make_client():
    def build(role=None):
        account = User({'_id': ObjectId(), 'role': role}) if role else None
        with patch('db.init_app'), patch('services.auth.load_user', return_value=account):
            app = create_app()
        app.config['TESTING'] = True
        app.login_manager.session_protection = None
        client = app.test_client()
        if account:
            with client.session_transaction() as session:
                session['_user_id'] = account.id
                session['_fresh'] = True
                session['last_activity'] = time.time()
        return client
    return build


def test_anonymous_redirect_and_other_roles_forbidden(make_client):
    assert make_client().get('/student/home').status_code == 302
    for role in ('staff', 'admin'):
        with patch('services.audit.record') as audit:
            assert make_client(role).get('/student/home').status_code == 403
            audit.assert_called_once()


def test_unavailable_storage_is_not_shown_as_empty(make_client):
    with patch('services.cases.get_student_cases', side_effect=RuntimeError()):
        page = make_client('student').get('/student/home')
    assert page.status_code == 503 and b'temporarily unavailable' in page.data
    assert b'Nothing here yet' not in page.data


def test_submission_validation_and_csrf(make_client):
    client = make_client('student')
    data = {'category': 'Academic', 'description': 'Example request'}
    assert client.post('/student/requests/new', data=data).status_code == 400
    page = client.get('/student/requests/new').get_data(as_text=True)
    data['csrf_token'] = re.search(r'name="csrf_token" value="([^"]+)"', page).group(1)
    with patch('services.cases.create_student_case', return_value='a' * 32) as create:
        response = client.post('/student/requests/new', data=data)
        assert response.status_code == 302 and response.location.endswith('a' * 32)
        create.assert_called_once()
    data['category'] = 'not-a-category'
    assert client.post('/student/requests/new', data=data).status_code == 400


def test_student_delete_route_requires_csrf_and_records_success(make_client):
    client = make_client('student')
    reference = 'a' * 32
    case = {'reference': reference, 'status': 'Received', 'summary': 'Saved request',
            'progress': 0, 'timeline': [], 'can_delete': True}
    path = '/student/requests/' + reference
    with patch('services.cases.get_student_case', return_value=case), patch('services.audit.record') as audit:
        page = client.get(path).get_data(as_text=True)
        assert 'Delete request' in page
        csrf = re.search(r'name="csrf_token" value="([^"]+)"', page).group(1)
        with patch('services.cases.delete_student_case', return_value=True) as delete:
            assert client.post(path + '/delete').status_code == 400
            response = client.post(path + '/delete', data={'csrf_token': csrf})
            assert response.status_code == 302 and response.location.endswith('/student/home')
            delete.assert_called_once()
        assert audit.call_args.args[0] == 'case_deleted'


def test_student_delete_route_handles_stale_or_foreign_request_safely(make_client):
    client = make_client('student')
    reference = 'b' * 32
    path = '/student/requests/' + reference + '/delete'
    page = client.get('/student/requests/new').get_data(as_text=True)
    csrf = re.search(r'name="csrf_token" value="([^"]+)"', page).group(1)
    with patch('services.cases.delete_student_case', return_value=False), patch('services.audit.record') as audit:
        response = client.post(path, data={'csrf_token': csrf})
    assert response.status_code == 409
    assert b'could not be deleted' in response.data
    assert 'case_reference' not in audit.call_args.kwargs
