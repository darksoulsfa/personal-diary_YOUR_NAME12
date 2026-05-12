from flask import Flask, render_template, request, redirect, url_for
import json
import os
from datetime import datetime

app = Flask(__name__)

def load_entries():
    if not os.path.exists('entries.json'):
        return []
    with open('entries.json', 'r', encoding='utf-8') as f:
        return json.load(f)

def save_entries(entries):
    with open('entries.json', 'w', encoding='utf-8') as f:
        json.dump(entries, f, ensure_ascii=False, indent=4)

@app.route('/')
def index():
    entries = load_entries()
    entries.sort(key=lambda x: x['date'], reverse=True)
    return render_template('index.html', entries=entries)

@app.route('/add', methods=['GET', 'POST'])
def add_entry():
    if request.method == 'POST':
        entries = load_entries()
        new_id = max([e['id'] for e in entries], default=0) + 1
        new_entry = {
            'id': new_id,
            'title': request.form['title'],
            'content': request.form['content'],
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        entries.append(new_entry)
        save_entries(entries)
        return redirect(url_for('index'))
    return render_template('add.html')

@app.route('/view/<int:entry_id>')
def view_entry(entry_id):
    entries = load_entries()
    for e in entries:
        if e['id'] == entry_id:
            return render_template('detail.html', entry=e)
    return "Запись не найдена", 404

@app.route('/edit/<int:entry_id>', methods=['GET', 'POST'])
def edit_entry(entry_id):
    entries = load_entries()
    entry = None
    for e in entries:
        if e['id'] == entry_id:
            entry = e
            break
    if not entry:
        return "Запись не найдена", 404
    if request.method == 'POST':
        for e in entries:
            if e['id'] == entry_id:
                e['title'] = request.form['title']
                e['content'] = request.form['content']
                e['date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                break
        save_entries(entries)
        return redirect(url_for('index'))
    return render_template('edit.html', entry=entry)

@app.route('/delete/<int:entry_id>', methods=['POST'])
def delete_entry(entry_id):
    entries = load_entries()
    entries = [e for e in entries if e['id'] != entry_id]
    save_entries(entries)
    return redirect(url_for('index'))

@app.route('/search')
def search():
    query = request.args.get('q', '').lower()
    entries = load_entries()
    if query:
        entries = [e for e in entries if query in e['title'].lower() or query in e['content'].lower()]
    entries.sort(key=lambda x: x['date'], reverse=True)
    return render_template('index.html', entries=entries)

from datetime import timedelta
@app.route('/filter/week')
def filter_week():
    entries = load_entries()
    week_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
    entries = [e for e in entries if e['date'][:10] >= week_ago]
    entries.sort(key=lambda x: x['date'], reverse=True)
    return render_template('index.html', entries=entries)

if __name__ == '__main__':
    app.run(debug=True)
