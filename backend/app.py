
from flask import Flask, request, jsonify, abort
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)
migrate = Migrate(app, db)

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    comments = db.relationship('Comment', backref='task', cascade='all, delete-orphan', lazy=True)

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task_id = db.Column(db.Integer, db.ForeignKey('task.id'), nullable=False)
    author = db.Column(db.String(120), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# Simple healthcheck
@app.route('/health')
def health():
    return jsonify({'status': 'ok'})

# Create comment
@app.route('/tasks/<int:task_id>/comments', methods=['POST'])
def create_comment(task_id):
    data = request.get_json() or {}
    author = data.get('author')
    body = data.get('body')
    if not author or not body:
        return jsonify({'error': 'author and body are required'}), 400
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'error': 'task not found'}), 404
    comment = Comment(task_id=task_id, author=author, body=body)
    db.session.add(comment)
    db.session.commit()
    return jsonify({'id': comment.id, 'task_id': comment.task_id, 'author': comment.author, 'body': comment.body}), 201

# Read comments for a task
@app.route('/tasks/<int:task_id>/comments', methods=['GET'])
def list_comments(task_id):
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'error': 'task not found'}), 404
    comments = Comment.query.filter_by(task_id=task_id).order_by(Comment.created_at.asc()).all()
    return jsonify([{'id': c.id, 'author': c.author, 'body': c.body, 'created_at': c.created_at.isoformat()} for c in comments])

# Update comment
@app.route('/comments/<int:comment_id>', methods=['PUT', 'PATCH'])
def update_comment(comment_id):
    comment = Comment.query.get(comment_id)
    if not comment:
        return jsonify({'error': 'comment not found'}), 404
    data = request.get_json() or {}
    body = data.get('body')
    author = data.get('author')
    updated = False
    if body:
        comment.body = body
        updated = True
    if author:
        comment.author = author
        updated = True
    if not updated:
        return jsonify({'error': 'nothing to update'}), 400
    db.session.commit()
    return jsonify({'id': comment.id, 'author': comment.author, 'body': comment.body, 'updated_at': comment.updated_at.isoformat()})

# Delete comment
@app.route('/comments/<int:comment_id>', methods=['DELETE'])
def delete_comment(comment_id):
    comment = Comment.query.get(comment_id)
    if not comment:
        return jsonify({'error': 'comment not found'}), 404
    db.session.delete(comment)
    db.session.commit()
    return jsonify({'result': 'deleted'})

# Minimal task CRUD to support frontend bonus
@app.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json() or {}
    title = data.get('title')
    description = data.get('description')
    if not title:
        return jsonify({'error': 'title required'}), 400
    task = Task(title=title, description=description)
    db.session.add(task)
    db.session.commit()
    return jsonify({'id': task.id, 'title': task.title, 'description': task.description}), 201

@app.route('/tasks', methods=['GET'])
def get_tasks():
    tasks = Task.query.order_by(Task.created_at.desc()).all()
    return jsonify([{'id': t.id, 'title': t.title, 'description': t.description} for t in tasks])

@app.route('/tasks/<int:task_id>', methods=['PUT', 'PATCH'])
def update_task(task_id):
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'error': 'task not found'}), 404
    data = request.get_json() or {}
    title = data.get('title')
    description = data.get('description')
    if title:
        task.title = title
    if description is not None:
        task.description = description
    db.session.commit()
    return jsonify({'id': task.id, 'title': task.title, 'description': task.description})

@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    task = Task.query.get(task_id)
    if not task:
        return jsonify({'error': 'task not found'}), 404
    db.session.delete(task)
    db.session.commit()
    return jsonify({'result': 'deleted'})

if __name__ == '__main__':
    app.run(debug=True)
