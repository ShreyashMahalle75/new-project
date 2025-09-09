
import os
import tempfile
import pytest
from app import app, db, Task, Comment

@pytest.fixture
def client():
    db_fd, db_path = tempfile.mkstemp(suffix='.db')
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + db_path
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client
    os.close(db_fd)
    os.remove(db_path)

def test_create_list_update_delete_comment(client):
    # create a task first
    rv = client.post('/tasks', json={'title': 'Test Task', 'description': 'desc'})
    assert rv.status_code == 201
    task = rv.get_json()
    task_id = task['id']

    # create comment
    rv = client.post(f'/tasks/{task_id}/comments', json={'author': 'Alice', 'body': 'Hello'})
    assert rv.status_code == 201
    comment = rv.get_json()
    assert comment['author'] == 'Alice'
    comment_id = comment['id']

    # list comments
    rv = client.get(f'/tasks/{task_id}/comments')
    assert rv.status_code == 200
    data = rv.get_json()
    assert isinstance(data, list)
    assert len(data) == 1

    # update comment
    rv = client.put(f'/comments/{comment_id}', json={'body': 'Updated'})
    assert rv.status_code == 200
    updated = rv.get_json()
    assert updated['body'] == 'Updated'

    # delete comment
    rv = client.delete(f'/comments/{comment_id}')
    assert rv.status_code == 200
    assert rv.get_json()['result'] == 'deleted'
