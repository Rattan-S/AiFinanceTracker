from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
from datetime import date, datetime
import urllib.request
import urllib.error
import json

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///finance.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


class Transaction(db.Model):
    id          = db.Column(db.Integer, primary_key=True)
    type        = db.Column(db.String(10), nullable=False)  # 'income' or 'expense'
    category    = db.Column(db.String(50), nullable=False)
    amount      = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(200), default='')
    date        = db.Column(db.Date, nullable=False)

    def to_dict(self):
        return {
            'id':          self.id,
            'type':        self.type,
            'category':    self.category,
            'amount':      self.amount,
            'description': self.description,
            'date':        self.date.isoformat(),
        }


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/transactions', methods=['GET'])
def get_transactions():
    txns = Transaction.query.order_by(Transaction.date.desc()).all()
    return jsonify([t.to_dict() for t in txns])


@app.route('/api/transactions', methods=['POST'])
def add_transaction():
    data = request.get_json()
    txn = Transaction(
        type        = data['type'],
        category    = data['category'],
        amount      = float(data['amount']),
        description = data.get('description', ''),
        date        = datetime.strptime(data['date'], '%Y-%m-%d').date(),
    )
    db.session.add(txn)
    db.session.commit()
    return jsonify(txn.to_dict()), 201


@app.route('/api/transactions/<int:txn_id>', methods=['DELETE'])
def delete_transaction(txn_id):
    txn = Transaction.query.get_or_404(txn_id)
    db.session.delete(txn)
    db.session.commit()
    return jsonify({'deleted': txn_id})


@app.route('/api/summary', methods=['GET'])
def get_summary():
    txns     = Transaction.query.all()
    income   = sum(t.amount for t in txns if t.type == 'income')
    expenses = sum(t.amount for t in txns if t.type == 'expense')

    by_category = {}
    for t in txns:
        if t.type == 'expense':
            by_category[t.category] = by_category.get(t.category, 0) + t.amount

    return jsonify({
        'income':      income,
        'expenses':    expenses,
        'balance':     income - expenses,
        'by_category': by_category,
    })


@app.route('/api/ai-analysis', methods=['POST'])
def ai_analysis():
    data    = request.get_json()
    api_key = data.get('api_key', '').strip()

    txns = Transaction.query.all()
    if not txns:
        return jsonify({'analysis': 'No transactions yet. Add some data first!'})

    income   = sum(t.amount for t in txns if t.type == 'income')
    expenses = sum(t.amount for t in txns if t.type == 'expense')

    by_cat = {}
    for t in txns:
        if t.type == 'expense':
            by_cat[t.category] = by_cat.get(t.category, 0) + t.amount

    summary = f"Income: ${income:.2f}, Expenses: ${expenses:.2f}, Balance: ${income - expenses:.2f}\n"
    summary += "Expenses by category:\n"
    for cat, amt in sorted(by_cat.items(), key=lambda x: -x[1]):
        summary += f"  {cat}: ${amt:.2f}\n"

    if not api_key:
        return jsonify({'analysis': f'Demo mode — enter your Anthropic API key to get real AI insights.\n\nYour balance is ${income - expenses:.2f}. Biggest spending category: {max(by_cat, key=by_cat.get) if by_cat else "none"}.'})

    prompt = (
        "You are a personal finance advisor. Look at this data and give 3 short, specific tips. "
        "Be direct and use the actual numbers. Keep it under 150 words.\n\n" + summary
    )

    payload = json.dumps({
        "model": "claude-sonnet-4-20250514",
        "max_tokens": 300,
        "messages": [{"role": "user", "content": prompt}]
    }).encode()

    req = urllib.request.Request(
        'https://api.anthropic.com/v1/messages',
        data=payload,
        headers={
            'Content-Type': 'application/json',
            'x-api-key': api_key,
            'anthropic-version': '2023-06-01',
        },
        method='POST'
    )

    try:
        with urllib.request.urlopen(req) as resp:
            result = json.loads(resp.read())
            return jsonify({'analysis': result['content'][0]['text']})
    except urllib.error.HTTPError as e:
        return jsonify({'error': f'API error: {e.code}'}), 500


with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)
