import sqlite3
import os

DB_NAME = "greengrub.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)

    conn = get_db_connection()
    cursor = conn.cursor()

    # Create Users table (for prototype purposes, mostly to store preferences locally per session/request)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dietary_goal TEXT,
        allergy TEXT,
        calorie_range TEXT
    )
    ''')

    # Create Meals table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS meals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        type TEXT NOT NULL,
        calories INTEGER NOT NULL,
        protein INTEGER NOT NULL,
        carbs INTEGER NOT NULL,
        fat INTEGER NOT NULL,
        allergens TEXT,
        sustainability_score INTEGER,
        description TEXT
    )
    ''')
    
    # Create Orders table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        meal_id INTEGER,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (meal_id) REFERENCES meals (id)
    )
    ''')

    # Seed Meals
    meals = [
        ('Quinoa Power Bowl', 'bowl', 450, 20, 60, 15, 'none', 95, 'High-protein ancient grains with kale and chickpeas.'),
        ('Keto Avocado Salmon Salad', 'salad', 500, 35, 10, 35, 'fish', 85, 'Omega-3 rich atlantic salmon with fresh greens.'),
        ('Mediterranean Falafel Wrap', 'wrap', 550, 15, 70, 20, 'gluten', 90, 'Crispy falafel with hummus and whole wheat wrap.'),
        ('Lean Green Detox Salad', 'salad', 350, 10, 40, 15, 'none', 98, 'Spinach, cucumber, green apple, and lime vinaigrette.'),
        ('Muscle Builder Beef Bowl', 'bowl', 700, 50, 60, 25, 'none', 80, 'Grass-fed beef with sweet potato and broccoli.'),
        ('Vegan Buddha Bowl', 'bowl', 400, 12, 55, 12, 'nuts', 92, 'Roasted veggies, tahini blossom dressing, and walnuts.'),
        ('Chicken Pesto Pasta', 'bowl', 600, 40, 50, 22, 'gluten,dairy', 82, 'Whole grain pasta with basil pesto and grilled chicken.'),
        ('Spicy Tofu Stir-fry', 'bowl', 420, 25, 30, 20, 'soy', 94, 'Organic tofu with chili garlic sauce and mixed peppers.'),
        ('Greek Yogurt Parfait', 'salad', 300, 15, 35, 8, 'dairy', 88, 'Probiotic yogurt with honey and seasonal berries.')
    ]

    cursor.executemany('''
    INSERT INTO meals (name, type, calories, protein, carbs, fat, allergens, sustainability_score, description)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', meals)

    conn.commit()
    conn.close()
    print("Database initialized and seated with meal data.")

if __name__ == '__main__':
    init_db()
