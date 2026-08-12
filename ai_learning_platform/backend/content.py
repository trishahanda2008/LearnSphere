"""
content.py
------------
Static knowledge base for the AI Learning Platform. No external services.

Contains:
  - KB          : topic explanations used by the offline tutor (retrieval)
  - QUIZZES     : multiple-choice questions per subject (skill assessment)
  - CAREERS     : career paths mapped to skills (career guidance)
  - INTERVIEWS  : role-based interview questions + model pointers (placement prep)

Everything here is plain Python data so the platform runs with zero API keys.
Swap / extend freely for your hackathon domain.
"""

# ---------------------------------------------------------------------------
# 1. TUTOR KNOWLEDGE BASE  (used by tutor_engine's offline retrieval)
# ---------------------------------------------------------------------------
# Each entry: a topic with keywords and an explanation. The tutor matches a
# user question against these and returns the best explanation. When a real
# LLM key is configured, this is used as grounding context instead.

KB = [
    {
        "topic": "What is a variable (programming)",
        "keywords": ["variable", "store value", "assign", "declare"],
        "answer": (
            "A variable is a named container that stores a value your program can use "
            "and change later. For example, in Python `age = 20` creates a variable "
            "called age holding the number 20. You can update it (`age = 21`) or use it "
            "in expressions. Think of it as a labelled box you can look inside or refill."
        ),
    },
    {
        "topic": "Loops",
        "keywords": ["loop", "for loop", "while loop", "iterate", "repeat"],
        "answer": (
            "A loop repeats a block of code. A `for` loop runs a fixed number of times or "
            "over a collection (`for i in range(5):`). A `while` loop keeps running as long "
            "as a condition is true (`while x < 10:`). Loops save you from copy-pasting the "
            "same code and are how programs process lists, files, and streams of data."
        ),
    },
    {
        "topic": "Functions",
        "keywords": ["function", "def", "parameter", "argument", "return", "reuse"],
        "answer": (
            "A function is a reusable, named block of code that performs one task. You define "
            "it once (`def add(a, b): return a + b`) and call it many times (`add(2, 3)`). "
            "Functions take inputs (parameters), can return a result, and keep programs "
            "organized and testable by breaking big problems into small pieces."
        ),
    },
    {
        "topic": "Data structures",
        "keywords": ["data structure", "list", "array", "dictionary", "stack", "queue", "set"],
        "answer": (
            "Data structures organize data for efficient use. Common ones: a LIST/ARRAY holds "
            "an ordered sequence; a DICTIONARY (hash map) stores key->value pairs for fast "
            "lookup; a STACK is last-in-first-out; a QUEUE is first-in-first-out; a SET holds "
            "unique items. Choosing the right structure often matters more than the algorithm."
        ),
    },
    {
        "topic": "Conditionals",
        "keywords": ["if", "else", "elif", "condition", "boolean", "branch"],
        "answer": (
            "Conditionals let a program make decisions. `if` runs code when a condition is true, "
            "`elif` checks another condition, and `else` handles everything remaining. "
            "Conditions evaluate to True/False (booleans), e.g. `if score >= 40: print('Pass')`. "
            "They are how software reacts differently to different inputs."
        ),
    },
    {
        "topic": "Object oriented programming",
        "keywords": ["oop", "class", "object", "inheritance", "encapsulation", "polymorphism"],
        "answer": (
            "Object-Oriented Programming (OOP) models code as objects that bundle data "
            "(attributes) and behaviour (methods). A CLASS is a blueprint; an OBJECT is an "
            "instance of it. Key ideas: encapsulation (hide internals), inheritance (reuse a "
            "parent class), and polymorphism (same method name, different behaviour). It helps "
            "structure large programs around real-world concepts."
        ),
    },
    {
        "topic": "What is machine learning",
        "keywords": ["machine learning", "ml", "model", "train", "predict", "supervised"],
        "answer": (
            "Machine Learning is teaching a computer to find patterns in data rather than "
            "programming every rule by hand. You give a model examples (training data), it "
            "learns a mapping from inputs to outputs, and then it predicts on new, unseen data. "
            "Supervised learning uses labelled examples; unsupervised finds structure without "
            "labels; reinforcement learning learns by trial-and-error rewards."
        ),
    },
    {
        "topic": "Neural networks",
        "keywords": ["neural network", "deep learning", "neuron", "layer", "weights", "activation"],
        "answer": (
            "A neural network is a model loosely inspired by the brain. It has layers of simple "
            "units (neurons); each connection has a weight, and each neuron applies an activation "
            "function. During training the network adjusts weights (via backpropagation and "
            "gradient descent) to reduce error. Stacking many layers (deep learning) lets it learn "
            "complex patterns in images, text, and audio."
        ),
    },
    {
        "topic": "Databases and SQL",
        "keywords": ["database", "sql", "table", "query", "select", "join", "rows"],
        "answer": (
            "A database stores data in an organized way so you can retrieve and update it "
            "reliably. Relational databases use TABLES of rows and columns, and you query them "
            "with SQL, e.g. `SELECT name FROM students WHERE score > 40;`. JOINs combine related "
            "tables. Databases handle large data, enforce structure, and support many users at once."
        ),
    },
    {
        "topic": "Time complexity and Big O",
        "keywords": ["time complexity", "big o", "efficiency", "algorithm", "performance"],
        "answer": (
            "Big-O notation describes how an algorithm's running time grows as input size grows. "
            "O(1) is constant, O(n) grows linearly, O(n^2) grows quadratically, O(log n) grows "
            "slowly. It lets you compare algorithms independent of hardware. For large inputs, an "
            "O(n log n) sort beats an O(n^2) one dramatically. Always consider the worst case."
        ),
    },
    {
        "topic": "How the internet / HTTP works",
        "keywords": ["internet", "http", "request", "response", "api", "client", "server", "web"],
        "answer": (
            "When you open a website, your browser (the client) sends an HTTP request to a server, "
            "which sends back an HTTP response (HTML, JSON, images). APIs work the same way: a "
            "program sends a request to a URL and gets structured data back, usually JSON. Requests "
            "have methods (GET to read, POST to send data) and status codes (200 OK, 404 Not Found)."
        ),
    },
    {
        "topic": "Version control with Git",
        "keywords": ["git", "version control", "commit", "branch", "repository", "github"],
        "answer": (
            "Git tracks changes to your code over time so you can undo mistakes and collaborate. "
            "You COMMIT snapshots with a message, work on BRANCHES to try things safely, and MERGE "
            "them back. GitHub hosts repositories online so teams can share code. Core loop: "
            "`git add` (stage), `git commit` (save), `git push` (upload), `git pull` (fetch others')."
        ),
    },
]

# ---------------------------------------------------------------------------
# 2. SKILL ASSESSMENT  (quiz bank)
# ---------------------------------------------------------------------------
# answer = index (0-based) of the correct option.

QUIZZES = {
    "Programming Basics": [
        {"q": "Which keyword defines a function in Python?",
         "options": ["func", "def", "function", "lambda"], "answer": 1,
         "skill": "functions"},
        {"q": "What does a `for` loop do?",
         "options": ["Stores data", "Repeats code a number of times",
                     "Deletes a file", "Connects to internet"], "answer": 1,
         "skill": "loops"},
        {"q": "Which of these is a valid variable assignment?",
         "options": ["5 = x", "x == 5", "x = 5", "let x -> 5"], "answer": 2,
         "skill": "variables"},
        {"q": "An `if` statement is used to...",
         "options": ["Repeat code", "Make a decision", "Import a library",
                     "Print forever"], "answer": 1, "skill": "conditionals"},
        {"q": "Which structure stores key -> value pairs?",
         "options": ["List", "Dictionary", "Stack", "Tuple"], "answer": 1,
         "skill": "data structures"},
    ],
    "Data Structures & Algorithms": [
        {"q": "A stack follows which order?",
         "options": ["First In First Out", "Last In First Out",
                     "Random", "Sorted"], "answer": 1, "skill": "stack"},
        {"q": "What is the time complexity of binary search?",
         "options": ["O(n)", "O(n^2)", "O(log n)", "O(1)"], "answer": 2,
         "skill": "complexity"},
        {"q": "Which structure is best for fast lookup by key?",
         "options": ["Array", "Linked list", "Hash map / dictionary",
                     "Queue"], "answer": 2, "skill": "data structures"},
        {"q": "A queue follows which order?",
         "options": ["LIFO", "FIFO", "Sorted", "Reverse"], "answer": 1,
         "skill": "queue"},
        {"q": "Big-O describes...",
         "options": ["Code colour", "How runtime grows with input size",
                     "Number of files", "Memory brand"], "answer": 1,
         "skill": "complexity"},
    ],
    "AI & Machine Learning": [
        {"q": "Supervised learning uses data that is...",
         "options": ["Unlabelled", "Labelled", "Encrypted", "Deleted"],
         "answer": 1, "skill": "ml basics"},
        {"q": "A neural network adjusts its ______ during training.",
         "options": ["colours", "weights", "file names", "users"], "answer": 1,
         "skill": "neural networks"},
        {"q": "Which is an example of a classification task?",
         "options": ["Predicting house price",
                     "Deciding if an email is spam or not",
                     "Sorting numbers", "Adding two numbers"], "answer": 1,
         "skill": "ml basics"},
        {"q": "Overfitting means a model...",
         "options": ["Works great on new data",
                     "Memorizes training data but fails on new data",
                     "Runs too fast", "Has no layers"], "answer": 1,
         "skill": "ml basics"},
        {"q": "Deep learning refers to networks with...",
         "options": ["One neuron", "Many layers", "No data", "Only text"],
         "answer": 1, "skill": "neural networks"},
    ],
    "Web & Databases": [
        {"q": "Which HTTP method usually reads data?",
         "options": ["POST", "DELETE", "GET", "PUT"], "answer": 2,
         "skill": "http"},
        {"q": "SQL is used to...",
         "options": ["Style web pages", "Query databases",
                     "Compile code", "Send email"], "answer": 1, "skill": "sql"},
        {"q": "HTTP status 404 means...",
         "options": ["Success", "Not Found", "Server error",
                     "Redirect"], "answer": 1, "skill": "http"},
        {"q": "A JOIN in SQL is used to...",
         "options": ["Delete rows", "Combine related tables",
                     "Encrypt data", "Backup files"], "answer": 1, "skill": "sql"},
        {"q": "APIs usually return data in which format?",
         "options": ["MP3", "JSON", "EXE", "PNG"], "answer": 1, "skill": "http"},
    ],
}

# ---------------------------------------------------------------------------
# 3. CAREER GUIDANCE
# ---------------------------------------------------------------------------
# Each career lists the skills/subjects it draws on. The recommender scores
# careers by how well the learner's strengths overlap.

CAREERS = [
    {"title": "Software Engineer",
     "skills": ["functions", "loops", "variables", "conditionals", "data structures"],
     "why": "Builds applications and systems. Strong on core programming and problem solving.",
     "next": ["Master one language deeply", "Build 2-3 portfolio projects", "Practice DSA"]},
    {"title": "Data Scientist / ML Engineer",
     "skills": ["ml basics", "neural networks", "data structures", "complexity"],
     "why": "Turns data into predictions and insight. Blends statistics, ML, and coding.",
     "next": ["Learn pandas & scikit-learn", "Do a Kaggle competition", "Study maths for ML"]},
    {"title": "Backend / API Developer",
     "skills": ["http", "sql", "functions", "data structures"],
     "why": "Designs servers, APIs, and databases that power apps behind the scenes.",
     "next": ["Learn a web framework (FastAPI/Django)", "Build a REST API", "Learn SQL well"]},
    {"title": "Frontend / Web Developer",
     "skills": ["http", "variables", "conditionals"],
     "why": "Creates the interfaces users see and interact with in the browser.",
     "next": ["Learn HTML/CSS/JS", "Learn React", "Ship a responsive site"]},
    {"title": "Database / Data Engineer",
     "skills": ["sql", "data structures", "complexity"],
     "why": "Builds pipelines and storage so data is reliable, fast, and available.",
     "next": ["Master SQL & indexing", "Learn a cloud DB", "Study data modelling"]},
]

# ---------------------------------------------------------------------------
# 4. PLACEMENT PREPARATION  (interview practice)
# ---------------------------------------------------------------------------
# Voice-friendly questions with a short model-answer pointer the learner can
# compare against after speaking their response.

INTERVIEWS = {
    "Software Engineer": [
        {"q": "Explain the difference between a list and a dictionary.",
         "hint": "List = ordered sequence accessed by index; dictionary = key->value pairs for fast lookup."},
        {"q": "What is recursion and when would you use it?",
         "hint": "A function calling itself; good for problems that break into smaller similar subproblems, e.g. tree traversal."},
        {"q": "How would you find a duplicate in a list?",
         "hint": "Use a set to track seen items in one pass -> O(n) time, O(n) space."},
        {"q": "Tell me about a project you built and your role in it.",
         "hint": "Use STAR: Situation, Task, Action, Result. Focus on what YOU did and the impact."},
    ],
    "Data Scientist": [
        {"q": "What is overfitting and how do you prevent it?",
         "hint": "Model memorizes training data; prevent with more data, regularization, dropout, cross-validation."},
        {"q": "Explain supervised vs unsupervised learning.",
         "hint": "Supervised uses labelled data to predict; unsupervised finds structure/clusters without labels."},
        {"q": "How do you evaluate a classification model?",
         "hint": "Accuracy, precision, recall, F1, confusion matrix, ROC-AUC depending on the problem."},
        {"q": "Walk me through how you'd approach a new dataset.",
         "hint": "Understand the goal, explore/clean data, engineer features, baseline model, iterate, validate."},
    ],
    "General / HR": [
        {"q": "Tell me about yourself.",
         "hint": "60-90 seconds: present role/education, key strengths, one achievement, why this role."},
        {"q": "What are your strengths and weaknesses?",
         "hint": "Pick a real strength with proof; a genuine weakness plus how you're improving it."},
        {"q": "Why should we hire you?",
         "hint": "Match your skills to their needs; show enthusiasm and one concrete example of value."},
        {"q": "Where do you see yourself in 5 years?",
         "hint": "Show ambition aligned with growth in the role; emphasize learning and contribution."},
    ],
}
