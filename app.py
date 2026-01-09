from flask import Flask, render_template, request, jsonify
import os
from database import get_db_connection, init_db

app = Flask(__name__)

# ---- DB PATH (Render safe) ----
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "greengrub.db")

# Initialize DB if not exists
if not os.path.exists(DB_PATH):
    init_db()

# ---------- ROUTES ----------
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/how-it-works')
def how_it_works():
    return render_template('how_it_works.html')

@app.route('/builder')
def builder():
    return render_template('builder.html')

@app.route('/dashboard')
def dashboard():
    conn = get_db_connection()
    orders = conn.execute(
        '''
        SELECT m.name, m.calories, o.timestamp
        FROM orders o
        JOIN meals m ON o.meal_id = m.id
        ORDER BY o.timestamp DESC
        LIMIT 5
        '''
    ).fetchall()
    conn.close()

    total_calories_today = sum([o['calories'] for o in orders])
    return render_template(
        'dashboard.html',
        orders=orders,
        total_calories=total_calories_today
    )

@app.route('/sustainability')
def sustainability():
    return render_template('sustainability.html')

@app.route('/corporate')
def corporate():
    return render_template('corporate.html')

# ---------- API ----------
@app.route('/api/recommend', methods=['POST'])
def recommend():
    data = request.json or {}

    goal = data.get('goal')
    allergy = data.get('allergy', 'none')
    cal_min = int(data.get('cal_min', 0))
    cal_max = int(data.get('cal_max', 3000))
    meal_type = data.get('type')

    query = "SELECT * FROM meals WHERE calories BETWEEN ? AND ?"
    params = [cal_min, cal_max]

    if meal_type and meal_type != 'any':
        query += " AND type = ?"
        params.append(meal_type)

    conn = get_db_connection()
    meals = conn.execute(query, params).fetchall()
    conn.close()

    recommendations = []
    for meal in meals:
        if allergy != 'none' and allergy in meal['allergens']:
            continue

        score = 0
        if goal == 'weight_loss' and meal['calories'] < 500:
            score += 10
        elif goal == 'muscle_gain' and meal['protein'] > 30:
            score += 10
        elif goal == 'balanced':
            score += 5

        recommendations.append({
            'id': meal['id'],
            'name': meal['name'],
            'calories': meal['calories'],
            'protein': meal['protein'],
            'carbs': meal['carbs'],
            'fat': meal['fat'],
            'score': score,
            'desc': meal['description'],
            'sust_score': meal['sustainability_score']
        })

    recommendations.sort(key=lambda x: x['score'], reverse=True)

    if not recommendations:
        return jsonify({'error': 'No matching meals found'}), 404

    return jsonify(recommendations[0])

@app.route('/api/order', methods=['POST'])
def order():
    data = request.json or {}
    meal_id = data.get('meal_id')

    if not meal_id:
        return jsonify({'error': 'Invalid meal ID'}), 400

    conn = get_db_connection()
    conn.execute('INSERT INTO orders (meal_id) VALUES (?)', (meal_id,))
    conn.commit()
    conn.close()

    return jsonify({'success': True, 'message': 'Meal prepared successfully!'})

# ---------- START ----------
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
