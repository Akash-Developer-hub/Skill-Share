from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from datetime import datetime
import json
import os
import random
from dotenv import load_dotenv
import google.generativeai as genai
from pymongo import MongoClient
from bson.objectid import ObjectId
import uuid

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = "1234@"

# Configure Gemini AI
GEMINI_API_KEY = @app.route('/api/get-topic-notes/<int:task_id>')
def get_topic_notes(task_id):
    """Get AI-generated notes for a specific topic"""
    if 'username' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    username = session['username']
    weekly_tasks = get_user_weekly_tasks(username)
    
    if task_id not in weekly_tasks:
        return jsonify({'error': 'Invalid task ID for current week'}), 400
    
    task = weekly_tasks[task_id]
    topic = task['title']GEMINI_API_KEY')
if GEMINI_API_KEY and GEMINI_API_KEY != 'your_gemini_api_key_here':
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
else:
    model = None
    print("Warning: Gemini API key not configured. AI features will be disabled.")

# Configure MongoDB
MONGODB_CONNECTION = os.getenv('MONGODB_CONNECTION_STRING', 'mongodb://localhost:27017/')
DATABASE_NAME = os.getenv('DATABASE_NAME', 'skillshare_learning')

try:
    mongo_client = MongoClient(MONGODB_CONNECTION)
    db = mongo_client[DATABASE_NAME]
    # Test connection
    mongo_client.admin.command('ping')
    print("Successfully connected to MongoDB!")
except Exception as e:
    print(f"Failed to connect to MongoDB: {e}")
    db = None

# In-memory storage (replace with database in production)
users_data = {}

# Task pool for dynamic weekly assignments
TASK_POOL = [
    {"title": "Introduction to AI", "description": "Learn the basics of Artificial Intelligence", "points": 50, "category": "AI", "difficulty": "beginner"},
    {"title": "Basic Keys of AI", "description": "Understanding fundamental AI concepts", "points": 60, "category": "AI", "difficulty": "beginner"},
    {"title": "Machine Learning Basics", "description": "Introduction to ML algorithms", "points": 70, "category": "ML", "difficulty": "intermediate"},
    {"title": "Neural Networks", "description": "Understanding deep learning concepts", "points": 80, "category": "AI", "difficulty": "advanced"},
    {"title": "Conditional Statements", "description": "Learn if-else logic in programming", "points": 50, "category": "Programming", "difficulty": "beginner"},
    {"title": "Loops and Iterations", "description": "Master for and while loops", "points": 60, "category": "Programming", "difficulty": "beginner"},
    {"title": "Functions and Modules", "description": "Create reusable code blocks", "points": 70, "category": "Programming", "difficulty": "intermediate"},
    {"title": "Object-Oriented Programming", "description": "Learn classes and objects", "points": 80, "category": "Programming", "difficulty": "intermediate"},
    {"title": "Data Structures", "description": "Arrays, lists, and dictionaries", "points": 75, "category": "Programming", "difficulty": "intermediate"},
    {"title": "Algorithms Basics", "description": "Sorting and searching algorithms", "points": 85, "category": "Algorithms", "difficulty": "advanced"},
    {"title": "Database Fundamentals", "description": "SQL and database design", "points": 65, "category": "Database", "difficulty": "beginner"},
    {"title": "Web Development Basics", "description": "HTML, CSS, and JavaScript", "points": 70, "category": "Web", "difficulty": "beginner"},
    {"title": "API Development", "description": "REST APIs and endpoints", "points": 80, "category": "Web", "difficulty": "intermediate"},
    {"title": "Cloud Computing Intro", "description": "Understanding cloud services", "points": 75, "category": "Cloud", "difficulty": "intermediate"},
    {"title": "DevOps Basics", "description": "CI/CD and deployment", "points": 85, "category": "DevOps", "difficulty": "advanced"},
    {"title": "Cybersecurity Fundamentals", "description": "Security principles and practices", "points": 70, "category": "Security", "difficulty": "intermediate"},
    {"title": "Mobile App Development", "description": "Creating mobile applications", "points": 80, "category": "Mobile", "difficulty": "intermediate"},
    {"title": "Data Analysis", "description": "Working with data and statistics", "points": 75, "category": "Data", "difficulty": "intermediate"},
    {"title": "Project Management", "description": "Agile and project planning", "points": 60, "category": "Management", "difficulty": "beginner"},
    {"title": "Version Control (Git)", "description": "Source code management", "points": 55, "category": "Tools", "difficulty": "beginner"}
]

def get_week_number_for_user(username):
    """Get current week number for a user based on their start date"""
    from datetime import datetime, timedelta
    
    user_data = users_data.get(username, {})
    created_date = user_data.get('created_date')
    
    if not created_date:
        return 1
    
    try:
        start_date = datetime.fromisoformat(created_date)
        current_date = datetime.now()
        days_diff = (current_date - start_date).days
        week_number = (days_diff // 7) + 1
        return max(1, week_number)
    except:
        return 1

def generate_weekly_tasks(username, week_number):
    """Generate 7 daily tasks for a specific week for a user"""
    # Create a deterministic seed based on username and week
    import hashlib
    seed_string = f"{username}_{week_number}"
    seed = int(hashlib.md5(seed_string.encode()).hexdigest(), 16) % (2**32)
    
    # Use the seed to create consistent random selection
    import random
    rng = random.Random(seed)
    
    # Select 7 tasks from the pool, ensuring variety
    available_tasks = TASK_POOL.copy()
    selected_tasks = {}
    
    for day in range(1, 8):  # 7 days in a week
        if available_tasks:
            task = rng.choice(available_tasks)
            available_tasks.remove(task)  # Avoid duplicates within the week
            
            # Add date and unique ID
            task_copy = task.copy()
            task_copy['date'] = datetime.now().strftime('%Y-%m-%d')
            task_copy['week'] = week_number
            task_copy['day'] = day
            
            selected_tasks[day] = task_copy
    
    return selected_tasks

def get_user_weekly_tasks(username):
    """Get current week's tasks for a user"""
    week_number = get_week_number_for_user(username)
    return generate_weekly_tasks(username, week_number)

def initialize_mongodb_collections():
    """Initialize MongoDB collections with proper indexes"""
    if db is None:
        return
    
    try:
        # Create collections and indexes
        collections = {
            'quiz_results': ['user_id', 'task_id', 'timestamp'],
            'user_progress': ['user_id', 'week_number'],
            'user_interactions': ['user_id', 'timestamp'],
            'weekly_tasks': ['user_id', 'week_number'],
            'completed_tasks': ['user_id', 'task_id', 'completion_date'],
            'user_stats': ['user_id']
        }
        
        for collection_name, index_fields in collections.items():
            collection = db[collection_name]
            for field in index_fields:
                collection.create_index(field)
        
        print("MongoDB collections initialized successfully!")
    except Exception as e:
        print(f"Error initializing MongoDB collections: {e}")

def store_task_completion(username, task_id, task_data, score=0):
    """Store task completion in MongoDB"""
    if db is None:
        return
    
    try:
        completion_doc = {
            'user_id': username,
            'task_id': task_id,
            'task_title': task_data.get('title', ''),
            'task_category': task_data.get('category', ''),
            'task_difficulty': task_data.get('difficulty', ''),
            'points_earned': task_data.get('points', 0),
            'quiz_score': score,
            'completion_date': datetime.now(),
            'week_number': get_week_number_for_user(username)
        }
        
        db.completed_tasks.insert_one(completion_doc)
        
        # Update user stats
        update_user_stats(username)
        
    except Exception as e:
        print(f"Error storing task completion: {e}")

def update_user_stats(username):
    """Update user statistics in MongoDB"""
    if db is None:
        return
    
    try:
        # Calculate user statistics
        completed_tasks = list(db.completed_tasks.find({'user_id': username}))
        total_points = sum(task.get('points_earned', 0) for task in completed_tasks)
        total_quiz_score = sum(task.get('quiz_score', 0) for task in completed_tasks)
        avg_quiz_score = total_quiz_score / len(completed_tasks) if completed_tasks else 0
        
        # Count tasks by category
        categories = {}
        for task in completed_tasks:
            category = task.get('task_category', 'Other')
            categories[category] = categories.get(category, 0) + 1
        
        # Update or insert user stats
        stats_doc = {
            'user_id': username,
            'total_tasks_completed': len(completed_tasks),
            'total_points': total_points,
            'average_quiz_score': round(avg_quiz_score, 2),
            'categories_completed': categories,
            'last_updated': datetime.now(),
            'current_week': get_week_number_for_user(username),
            'current_level': calculate_user_level(total_points)
        }
        
        db.user_stats.update_one(
            {'user_id': username},
            {'$set': stats_doc},
            upsert=True
        )
        
    except Exception as e:
        print(f"Error updating user stats: {e}")

def calculate_user_level(total_points):
    """Calculate user level based on total points"""
    if total_points < 100:
        return 1
    elif total_points < 300:
        return 2
    elif total_points < 600:
        return 3
    elif total_points < 1000:
        return 4
    elif total_points < 1500:
        return 5
    else:
        return min(10, 5 + (total_points - 1500) // 500)

def load_user_data():
    """Load user data from file"""
    global users_data
    if os.path.exists('user_data.json'):
        try:
            with open('user_data.json', 'r') as f:
                users_data = json.load(f)
        except Exception:
            users_data = {}

def save_user_data():
    """Save user data to file"""
    try:
        with open('user_data.json', 'w') as f:
            json.dump(users_data, f)
    except Exception:
        pass

@app.route('/')
def home():
    return render_template('index.html')

@app.route("/signin", methods=["GET", "POST"])
def signin():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        email = request.form.get("email")
        mobile = request.form.get("mobile")
        
        if not username or not password:
            flash("Username and password are required", "error")
            return render_template("signin.html")
        
        # Create new user or validate existing user
        if username not in users_data:
            users_data[username] = {
                'password': password,
                'email': email,
                'mobile': mobile,
                'score': 0,
                'current_level': 1,
                'completed_daily_tasks': [],
                'created_date': datetime.now().isoformat()
            }
            save_user_data()
            flash(f"Welcome {username}! Account created successfully.", "success")
        else:
            if users_data[username]['password'] != password:
                flash("Invalid credentials", "error")
                return render_template("signin.html")
            flash(f"Welcome back {username}!", "success")
        
        session['username'] = username
        return redirect(url_for("home"))
    
    return render_template("signin.html")

@app.route('/daily-task')
def daily_task():
    """Render daily tasks page with dynamic weekly content"""
    if 'username' not in session:
        flash("Please sign in to access daily tasks", "error")
        return redirect(url_for('signin'))
    
    username = session['username']
    user_progress = users_data.get(username, {})
    completed_tasks = user_progress.get('completed_daily_tasks', [])
    
    # Get dynamic weekly tasks
    weekly_tasks = get_user_weekly_tasks(username)
    current_week = get_week_number_for_user(username)
    
    return render_template('daily-task.html', 
                         tasks=weekly_tasks, 
                         completed_tasks=completed_tasks,
                         current_week=current_week,
                         user_score=user_progress.get('score', 0))

@app.route('/api/complete-daily-task/<int:task_id>', methods=['POST'])
def complete_daily_task(task_id):
    """Mark daily task as completed and award points"""
    if 'username' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    username = session['username']
    if username not in users_data:
        return jsonify({'error': 'User not found'}), 404
    
    # Get current week's tasks
    weekly_tasks = get_user_weekly_tasks(username)
    if task_id not in weekly_tasks:
        return jsonify({'error': 'Invalid task ID for current week'}), 400
    
    task_data = weekly_tasks[task_id]
    
    if task_id not in users_data[username]['completed_daily_tasks']:
        users_data[username]['completed_daily_tasks'].append(task_id)
        points = task_data.get('points', 50)
        users_data[username]['score'] += points
        save_user_data()
        
        # Store completion in MongoDB
        store_task_completion(username, task_id, task_data)
        
        return jsonify({
            'success': True, 
            'points_earned': points,
            'new_score': users_data[username]['score']
        })
    
    return jsonify({'error': 'Task already completed'}), 400

@app.route('/level')
def level_page():
    """Render level progression page"""
    if 'username' not in session:
        flash("Please sign in to access levels", "error")
        return redirect(url_for('signin'))
    
    username = session['username']
    user_data = users_data.get(username, {'score': 0, 'current_level': 1})
    
    return render_template('level.html', 
                         current_level=user_data['current_level'],
                         score=user_data['score'])

@app.route('/api/user-progress')
def get_user_progress():
    """API endpoint to get user's current progress"""
    if 'username' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    username = session['username']
    user_data = users_data.get(username, {'score': 0, 'current_level': 1})
    
    return jsonify({
        'score': user_data.get('score', 0),
        'current_level': user_data.get('current_level', 1),
        'completed_daily_tasks': user_data.get('completed_daily_tasks', [])
    })

@app.route('/api/complete-level/<int:level_num>', methods=['POST'])
def complete_level(level_num):
    """Complete a level and update user progress"""
    if 'username' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    username = session['username']
    if username not in users_data:
        return jsonify({'error': 'User not found'}), 404
    
    user_data = users_data[username]
    
    if level_num == user_data.get('current_level', 1):
        points_earned = random.randint(10, 50)
        user_data['score'] += points_earned
        user_data['current_level'] += 1
        save_user_data()
        
        return jsonify({
            'success': True,
            'points_earned': points_earned,
            'new_level': user_data['current_level'],
            'new_score': user_data['score']
        })
    
    return jsonify({'error': 'Invalid level or already completed'}), 400

@app.route('/information')
def information():
    """Render information/schedule page"""
    return render_template('information.html')

@app.route('/api/leaderboard')
def leaderboard():
    """Get top users by score"""
    sorted_users = sorted(
        [(username, data.get('score', 0)) for username, data in users_data.items()],
        key=lambda x: x[1],
        reverse=True
    )
    return jsonify(sorted_users[:10])

@app.route('/profile')
def profile():
    """User profile page with statistics"""
    if 'username' not in session:
        flash("Please sign in to access your profile", "error")
        return redirect(url_for('signin'))
    
    username = session['username']
    user_data = users_data.get(username, {})
    
    return render_template('profile.html', 
                         username=username,
                         user_data=user_data)

@app.route('/logout')
def logout():
    """Logout user"""
    session.pop('username', None)
    flash("You have been logged out", "success")
    return redirect(url_for('home'))

@app.route('/api/generate-ai-task', methods=['POST'])
def generate_ai_task():
    """Generate AI-powered personalized task (mock implementation)"""
    if 'username' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    # Mock AI task generation
    ai_tasks = [
        "Create a simple chatbot using basic conditional statements",
        "Build a number guessing game with loops",
        "Design a basic calculator with error handling",
        "Implement a simple sorting algorithm",
        "Create a basic AI decision tree",
        "Build a simple recommendation system"
    ]
    
    task = random.choice(ai_tasks)
    points = random.randint(80, 120)
    
    return jsonify({
        'task': task,
        'points': points,
        'difficulty': random.choice(['Beginner', 'Intermediate', 'Advanced'])
    })

@app.route('/api/get-topic-notes/<int:task_id>', methods=['GET'])
def get_topic_notes(task_id):
    """Get AI-generated notes for a specific topic"""
    if 'username' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    if task_id not in daily_tasks_data:
        return jsonify({'error': 'Invalid task ID'}), 400
    
    task = daily_tasks_data[task_id]
    topic = task['title']
    
    if model is None:
        # Fallback content when Gemini API is not available
        fallback_notes = {
            "Introduction to AI": """
            # Introduction to Artificial Intelligence

            ## What is AI?
            Artificial Intelligence (AI) refers to the simulation of human intelligence in machines that are programmed to think like humans and mimic their actions.

            ## Key Concepts:
            1. **Machine Learning**: Algorithms that improve through experience
            2. **Neural Networks**: Computing systems inspired by biological neural networks
            3. **Deep Learning**: Machine learning using neural networks with multiple layers
            4. **Natural Language Processing**: AI's ability to understand human language

            ## Applications:
            - Virtual assistants (Siri, Alexa)
            - Recommendation systems (Netflix, Amazon)
            - Image recognition
            - Autonomous vehicles
            """,
            "Basic keys of AI": """
            # Basic Keys of AI

            ## Core Components:
            1. **Data**: The fuel that powers AI systems
            2. **Algorithms**: Mathematical procedures for problem-solving
            3. **Computing Power**: Hardware resources needed for processing
            4. **Domain Expertise**: Knowledge of the specific field

            ## Types of AI:
            - **Narrow AI**: Designed for specific tasks
            - **General AI**: Human-level intelligence across domains
            - **Super AI**: Surpasses human intelligence

            ## Key Technologies:
            - Machine Learning
            - Computer Vision
            - Natural Language Processing
            - Robotics
            """,
            "Conditional Statements": """
            # Conditional Statements in Programming

            ## What are Conditionals?
            Conditional statements allow programs to make decisions based on certain conditions.

            ## Basic Structure:
            ```python
            if condition:
                # code to execute if condition is True
            elif another_condition:
                # code to execute if another_condition is True
            else:
                # code to execute if all conditions are False
            ```

            ## Common Operators:
            - `==` : Equal to
            - `!=` : Not equal to
            - `>` : Greater than
            - `<` : Less than
            - `>=` : Greater than or equal to
            - `<=` : Less than or equal to

            ## Example:
            ```python
            age = 18
            if age >= 18:
                print("You are an adult")
            else:
                print("You are a minor")
            ```
            """,
            "Loops and Iterations": """
            # Loops and Iterations

            ## What are Loops?
            Loops allow you to repeat a block of code multiple times.

            ## Types of Loops:

            ### 1. For Loops
            Used when you know how many times to repeat:
            ```python
            for i in range(5):
                print(i)
            ```

            ### 2. While Loops
            Used when you want to repeat until a condition is met:
            ```python
            count = 0
            while count < 5:
                print(count)
                count += 1
            ```

            ## Loop Control:
            - `break`: Exit the loop early
            - `continue`: Skip the rest of the current iteration
            - `pass`: Do nothing (placeholder)

            ## Example:
            ```python
            numbers = [1, 2, 3, 4, 5]
            for num in numbers:
                if num % 2 == 0:
                    print(f"{num} is even")
                else:
                    print(f"{num} is odd")
            ```
            """
        }
        
        notes = fallback_notes.get(topic, f"# {topic}\n\nDetailed notes about {topic} will be available when the AI service is configured.")
        
        return jsonify({
            'success': True,
            'topic': topic,
            'notes': notes,
            'ai_powered': False
        })
    
    try:
        prompt = f"""
        Generate comprehensive educational notes about "{topic}" for beginners learning AI and programming.
        
        Format the response in markdown with:
        1. Clear headings and subheadings
        2. Key concepts explained simply
        3. Practical examples where applicable
        4. Code snippets if relevant
        5. Real-world applications
        
        Make it engaging and easy to understand for someone just starting their AI journey.
        Topic: {topic}
        """
        
        response = model.generate_content(prompt)
        notes = response.text
        
        # Store the interaction in MongoDB
        if db is not None:
            try:
                interaction = {
                    'username': session['username'],
                    'task_id': task_id,
                    'topic': topic,
                    'action': 'viewed_notes',
                    'timestamp': datetime.now(),
                    'notes_length': len(notes)
                }
                db.user_interactions.insert_one(interaction)
            except Exception as e:
                print(f"Failed to store interaction: {e}")
        
        return jsonify({
            'success': True,
            'topic': topic,
            'notes': notes,
            'ai_powered': True
        })
        
    except Exception as e:
        print(f"Error generating notes: {e}")
        return jsonify({'error': 'Failed to generate notes'}), 500

@app.route('/api/generate-questions/<int:task_id>', methods=['POST'])
def generate_questions(task_id):
    """Generate quiz questions for a specific topic"""
    if 'username' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    if task_id not in daily_tasks_data:
        return jsonify({'error': 'Invalid task ID'}), 400
    
    task = daily_tasks_data[task_id]
    topic = task['title']
    
    if model is None:
        # Fallback questions when Gemini API is not available
        fallback_questions = {
            "Introduction to AI": [
                {
                    "question": "What does AI stand for?",
                    "options": ["Artificial Intelligence", "Automated Information", "Advanced Integration", "Application Interface"],
                    "correct_answer": 0,
                    "explanation": "AI stands for Artificial Intelligence, which refers to the simulation of human intelligence in machines."
                },
                {
                    "question": "Which of the following is an example of AI application?",
                    "options": ["Calculator", "Virtual assistants like Siri", "Word processor", "Web browser"],
                    "correct_answer": 1,
                    "explanation": "Virtual assistants like Siri use AI technologies such as natural language processing and machine learning."
                }
            ],
            "Basic keys of AI": [
                {
                    "question": "What is the most important component that powers AI systems?",
                    "options": ["Electricity", "Data", "Internet", "Computers"],
                    "correct_answer": 1,
                    "explanation": "Data is the fuel that powers AI systems. Without quality data, AI algorithms cannot learn and make accurate predictions."
                },
                {
                    "question": "What type of AI is designed for specific tasks?",
                    "options": ["General AI", "Super AI", "Narrow AI", "Universal AI"],
                    "correct_answer": 2,
                    "explanation": "Narrow AI is designed to perform specific tasks, like image recognition or playing chess."
                }
            ],
            "Conditional Statements": [
                {
                    "question": "Which operator is used to check if two values are equal?",
                    "options": ["=", "==", "!=", "==="],
                    "correct_answer": 1,
                    "explanation": "The == operator is used to check equality in most programming languages. = is for assignment."
                },
                {
                    "question": "What happens when all if/elif conditions are False?",
                    "options": ["Program crashes", "Nothing happens", "else block executes", "Loop starts"],
                    "correct_answer": 2,
                    "explanation": "When all if/elif conditions are False, the else block (if present) will execute."
                }
            ],
            "Loops and Iterations": [
                {
                    "question": "Which loop is best when you know exactly how many times to repeat?",
                    "options": ["while loop", "for loop", "do-while loop", "infinite loop"],
                    "correct_answer": 1,
                    "explanation": "For loops are ideal when you know the exact number of iterations needed."
                },
                {
                    "question": "What does the 'break' statement do in a loop?",
                    "options": ["Pauses the loop", "Exits the loop completely", "Skips current iteration", "Restarts the loop"],
                    "correct_answer": 1,
                    "explanation": "The 'break' statement immediately exits the loop and continues with the code after the loop."
                }
            ]
        }
        
        questions = fallback_questions.get(topic, [
            {
                "question": f"What is the main concept of {topic}?",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "correct_answer": 0,
                "explanation": f"This is a placeholder question about {topic}. Configure the AI service for dynamic questions."
            }
        ])
        
        return jsonify({
            'success': True,
            'topic': topic,
            'questions': questions,
            'ai_powered': False
        })
    
    try:
        prompt = f"""
        Generate 3 multiple-choice quiz questions about "{topic}" for beginners.
        
        Return ONLY a valid JSON array with this exact structure:
        [
          {{
            "question": "Question text here?",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "correct_answer": 0,
            "explanation": "Brief explanation of why this answer is correct"
          }}
        ]
        
        Make questions:
        1. Clear and educational
        2. Appropriate for beginners
        3. Focused on key concepts
        4. With plausible wrong answers
        
        Topic: {topic}
        """
        
        response = model.generate_content(prompt)
        
        # Clean the response to extract JSON
        response_text = response.text.strip()
        if response_text.startswith('```json'):
            response_text = response_text[7:]
        if response_text.endswith('```'):
            response_text = response_text[:-3]
        
        questions = json.loads(response_text)
        
        # Validate the structure
        for q in questions:
            if not all(key in q for key in ['question', 'options', 'correct_answer', 'explanation']):
                raise ValueError("Invalid question structure")
        
        return jsonify({
            'success': True,
            'topic': topic,
            'questions': questions,
            'ai_powered': True
        })
        
    except Exception as e:
        print(f"Error generating questions: {e}")
        # Fallback to predefined questions on error
        return jsonify({
            'success': True,
            'topic': topic,
            'questions': [
                {
                    "question": f"What is the main focus of {topic}?",
                    "options": ["Basic concepts", "Advanced theory", "Practical applications", "All of the above"],
                    "correct_answer": 3,
                    "explanation": f"{topic} encompasses basic concepts, theory, and practical applications."
                }
            ],
            'ai_powered': False
        })

@app.route('/api/submit-answers/<int:task_id>', methods=['POST'])
def submit_answers(task_id):
    """Evaluate submitted answers and store results"""
    if 'username' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    answers = data.get('answers', [])
    questions = data.get('questions', [])
    
    if not answers or not questions:
        return jsonify({'error': 'Missing answers or questions'}), 400
    
    # Calculate score
    correct_count = 0
    total_questions = len(questions)
    results = []
    
    for i, (answer, question) in enumerate(zip(answers, questions)):
        is_correct = answer == question.get('correct_answer')
        if is_correct:
            correct_count += 1
        
        results.append({
            'question_index': i,
            'user_answer': answer,
            'correct_answer': question.get('correct_answer'),
            'is_correct': is_correct,
            'explanation': question.get('explanation', '')
        })
    
    score_percentage = (correct_count / total_questions) * 100
    task = daily_tasks_data.get(task_id, {})
    topic = task.get('title', 'Unknown')
    
    # Store results in MongoDB
    quiz_result = {
        'username': session['username'],
        'task_id': task_id,
        'topic': topic,
        'score': score_percentage,
        'correct_answers': correct_count,
        'total_questions': total_questions,
        'answers': results,
        'timestamp': datetime.now(),
        'completion_time': data.get('completion_time', 0)
    }
    
    if db is not None:
        try:
            # Store the quiz result
            result_id = db.quiz_results.insert_one(quiz_result).inserted_id
            
            # Update user's overall progress
            db.user_progress.update_one(
                {'username': session['username']},
                {
                    '$push': {
                        'quiz_scores': {
                            'task_id': task_id,
                            'topic': topic,
                            'score': score_percentage,
                            'timestamp': datetime.now()
                        }
                    },
                    '$inc': {
                        'total_quizzes': 1,
                        'total_score': score_percentage
                    }
                },
                upsert=True
            )
            
            print(f"Quiz result stored with ID: {result_id}")
            
        except Exception as e:
            print(f"Failed to store quiz result: {e}")
    
    # Award bonus points for good performance
    bonus_points = 0
    if score_percentage >= 80:
        bonus_points = 20
    elif score_percentage >= 60:
        bonus_points = 10
    
    if bonus_points > 0 and session['username'] in users_data:
        users_data[session['username']]['score'] += bonus_points
        save_user_data()
    
    return jsonify({
        'success': True,
        'score': score_percentage,
        'correct_answers': correct_count,
        'total_questions': total_questions,
        'results': results,
        'bonus_points': bonus_points,
        'message': get_score_message(score_percentage)
    })

def get_score_message(score):
    """Get encouraging message based on score"""
    if score >= 90:
        return "Excellent! You've mastered this topic! 🌟"
    elif score >= 80:
        return "Great job! You have a solid understanding! 👍"
    elif score >= 70:
        return "Good work! Keep practicing to improve! 💪"
    elif score >= 60:
        return "Nice try! Review the notes and try again! 📚"
    else:
        return "Keep learning! Practice makes perfect! 🚀"

@app.route('/api/user-statistics')
def get_user_statistics():
    """Get comprehensive user statistics from MongoDB"""
    if 'username' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    if db is None:
        return jsonify({'error': 'Database not available'}), 500
    
    username = session['username']
    
    try:
        # Get quiz results
        quiz_results = list(db.quiz_results.find(
            {'username': username},
            {'_id': 0}
        ).sort('timestamp', -1))
        
        # Get user progress
        user_progress = db.user_progress.find_one(
            {'username': username},
            {'_id': 0}
        )
        
        # Get user interactions
        interactions = list(db.user_interactions.find(
            {'username': username},
            {'_id': 0}
        ).sort('timestamp', -1).limit(10))
        
        # Calculate statistics
        total_quizzes = len(quiz_results)
        if total_quizzes > 0:
            avg_score = sum([result['score'] for result in quiz_results]) / total_quizzes
            best_score = max([result['score'] for result in quiz_results])
            topics_studied = len(set([result['topic'] for result in quiz_results]))
        else:
            avg_score = 0
            best_score = 0
            topics_studied = 0
        
        return jsonify({
            'success': True,
            'statistics': {
                'total_quizzes': total_quizzes,
                'average_score': round(avg_score, 1),
                'best_score': round(best_score, 1),
                'topics_studied': topics_studied,
                'recent_quiz_results': quiz_results[:5],
                'user_progress': user_progress or {},
                'recent_interactions': interactions
            }
        })
        
    except Exception as e:
        print(f"Error fetching user statistics: {e}")
        return jsonify({'error': 'Failed to fetch statistics'}), 500

def initialize_mongodb_collections():
    """Initialize MongoDB collections with proper indexes"""
    if db is None:
        return False
    
    try:
        # Create indexes for better performance
        db.quiz_results.create_index([("username", 1), ("timestamp", -1)])
        db.quiz_results.create_index([("task_id", 1)])
        
        db.user_interactions.create_index([("username", 1), ("timestamp", -1)])
        db.user_interactions.create_index([("task_id", 1)])
        
        db.user_progress.create_index([("username", 1)], unique=True)
        
        print("MongoDB collections initialized successfully!")
        return True
        
    except Exception as e:
        print(f"Failed to initialize MongoDB collections: {e}")
        return False

if __name__ == "__main__":
    load_user_data()
    initialize_mongodb_collections()
    print("\n" + "="*50)
    print("🚀 Skill Share Learning Platform")
    print("="*50)
    print("✅ Flask app initialized")
    print(f"✅ Gemini AI: {'Configured' if model else 'Not configured (using fallback content)'}")
    print(f"✅ MongoDB: {'Connected' if db is not None else 'Not connected (using local storage)'}")
    print("✅ User data loaded")
    print("="*50)
    print("📚 Features available:")
    print("  - AI-powered learning notes")
    print("  - Interactive quiz system")
    print("  - Progress tracking")
    print("  - Score storage in MongoDB")
    print("="*50)
    print("🌐 Access your app at: http://127.0.0.1:5000")
    print("="*50)
    app.run(debug=True)