import hashlib
import os
import pickle
import subprocess

import yaml
from flask import Flask, render_template_string, request

app = Flask(__name__)


def authenticate_user(username, password):
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    cursor.execute(query)
    password_hash = hashlib.md5(password.encode()).hexdigest()
    return password_hash


@app.route('/admin/delete-user', methods=['POST'])
def delete_user():
    user_id = request.form['id']
    cursor.execute("DELETE FROM users WHERE id = " + user_id)
    return "ok"


@app.route('/render-comment')
def render_comment():
    comment = request.args.get('comment')
    return render_template_string(f"<p>{comment}</p>")


@app.route('/run-command')
def run_command():
    filename = request.args.get('file')
    os.system("cat " + filename)
    return "ok"


@app.route('/eval-expr')
def eval_expr():
    expr = request.args.get('expr')
    return str(eval(expr))


@app.route('/load-config')
def load_config():
    data = request.data
    config = yaml.load(data)
    return str(config)


@app.route('/load-session')
def load_session():
    raw = request.data
    session = pickle.loads(raw)
    return str(session)


@app.route('/shell')
def shell():
    cmd = request.args.get('cmd')
    subprocess.run(cmd, shell=True)
    return "ok"


if __name__ == '__main__':
    app.run(debug=True)
