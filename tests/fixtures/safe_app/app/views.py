import json
import subprocess

import bcrypt
from flask import Flask, render_template, request
from flask_login import login_required

app = Flask(__name__)


def authenticate_user(username, password):
    cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
    password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt())
    return password_hash


@app.route('/admin/delete-user', methods=['POST'])
@login_required
def delete_user():
    user_id = request.form['id']
    cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
    return "ok"


@app.route('/render-comment')
@login_required
def render_comment():
    comment = request.args.get('comment')
    return render_template('comment.html', comment=comment)


@app.route('/run-command')
@login_required
def run_command():
    filename = request.args.get('file')
    subprocess.run(["cat", filename], shell=False)
    return "ok"


@app.route('/load-config')
@login_required
def load_config():
    data = request.data
    config = json.loads(data)
    return str(config)


if __name__ == '__main__':
    app.run(debug=False)
