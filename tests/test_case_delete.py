from unittest.mock import patch

from bson import ObjectId

from services.auth import User
from services import cases


class DeleteResult:
    def __init__(self, count):
        self.deleted_count = count


class DeleteCollection:
    def __init__(self, count=1):
        self.count = count
        self.query = None

    def delete_one(self, query):
        self.query = query
        return DeleteResult(self.count)


def test_delete_uses_owner_and_a_narrow_atomic_case_filter():
    student = User({'_id': ObjectId(), 'role': 'student'})
    collection = DeleteCollection()
    with patch('services.cases.db.get_cases', return_value=collection):
        assert cases.delete_student_case(student, 'a' * 32)

    query = collection.query
    assert query['owner_id'] == ObjectId(student.id)
    assert query['reference'] == 'a' * 32
    assert query['status'] == 'New'
    assert query['assigned_to'] is None
    assert query['archived'] == {'$ne': True}
    assert {'$or': [{'version': 0}, {'version': {'$exists': False}}]} in query['$and']
    assert {'$or': [{'staff_notes': {'$exists': False}}, {'staff_notes': {'$size': 0}}]} in query['$and']


def test_delete_rejects_other_roles_and_bad_references_before_database_access():
    staff = User({'_id': ObjectId(), 'role': 'staff'})
    student = User({'_id': ObjectId(), 'role': 'student'})
    with patch('services.cases.db.get_cases', side_effect=AssertionError('database should not be touched')):
        try:
            cases.delete_student_case(staff, 'a' * 32)
        except PermissionError:
            pass
        else:
            raise AssertionError('staff accounts must not use the student delete service')
        assert not cases.delete_student_case(student, '$ne')


def test_delete_reports_a_concurrent_or_missing_case_as_not_deleted():
    student = User({'_id': ObjectId(), 'role': 'student'})
    collection = DeleteCollection(count=0)
    with patch('services.cases.db.get_cases', return_value=collection):
        assert not cases.delete_student_case(student, 'b' * 32)
