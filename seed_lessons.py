from courses.models import Course, Quiz, Question

# Clear existing quizzes
Quiz.objects.all().delete()
print("Cleared all quizzes")

quiz_data = {
    'Python for Beginners': [
        ('What is Python?', 'A snake', 'A programming language', 'An operating system', 'A database', 'b'),
        ('Which keyword defines a function?', 'fun', 'define', 'def', 'func', 'c'),
        ('What does len() do?', 'Loops a list', 'Returns length', 'Deletes items', 'Sorts items', 'b'),
        ('How do you print in Python?', 'echo()', 'console.log()', 'print()', 'printf()', 'c'),
        ('Which is a Python data type?', 'int', 'integer', 'number', 'digit', 'a'),
    ],
    'Advanced Django': [
        ('What is Django?', 'A database', 'A Python web framework', 'A JavaScript library', 'A CSS tool', 'b'),
        ('What does ORM stand for?', 'Object Relational Mapping', 'Open Resource Model', 'Object Runtime Module', 'Online Resource Manager', 'a'),
        ('Which command creates migrations?', 'django migrate', 'makemigrations', 'createmigration', 'runmigrations', 'b'),
        ('What file contains URL patterns?', 'views.py', 'models.py', 'urls.py', 'settings.py', 'c'),
        ('What is a Django template?', 'A Python class', 'An HTML file with Django tags', 'A database table', 'A URL pattern', 'b'),
    ],
    'JavaScript Essentials': [
        ('What does JS stand for?', 'Java System', 'JavaScript', 'Java Source', 'Just Script', 'b'),
        ('Which keyword declares a variable?', 'var', 'variable', 'v', 'declare', 'a'),
        ('What does DOM stand for?', 'Document Object Model', 'Data Object Model', 'Document Oriented Model', 'Dynamic Object Model', 'a'),
        ('Which method adds an event listener?', 'addEvent()', 'addEventListener()', 'onEvent()', 'listenEvent()', 'b'),
        ('What is a promise?', 'A loop', 'A data type', 'An async operation handler', 'A CSS property', 'c'),
    ],
    'Machine Learning A-Z': [
        ('What is supervised learning?', 'Learning without labels', 'Learning with labeled data', 'Unsupervised training', 'Reinforcement training', 'b'),
        ('What does overfitting mean?', 'Model is too simple', 'Model performs well on all data', 'Model memorizes training data', 'Model has no parameters', 'c'),
        ('What is a feature?', 'A label', 'An input variable', 'An output variable', 'A model type', 'b'),
        ('What is linear regression used for?', 'Classification', 'Clustering', 'Predicting continuous values', 'Dimensionality reduction', 'c'),
        ('What does accuracy measure?', 'Speed of model', 'Correct predictions ratio', 'Training loss', 'Feature count', 'b'),
    ],
    'Deep Learning with TensorFlow': [
        ('What is a neural network?', 'A database system', 'A set of algorithms mimicking the brain', 'A web framework', 'A cloud service', 'b'),
        ('What is an activation function?', 'A loss function', 'A function that adds nonlinearity', 'A training method', 'A data loader', 'b'),
        ('What does CNN stand for?', 'Convolutional Neural Network', 'Connected Neural Node', 'Central Neural Network', 'Computed Neural Net', 'a'),
        ('What is a epoch?', 'A single layer', 'One pass through the dataset', 'A learning rate', 'A loss function', 'b'),
        ('What is dropout?', 'A regularization technique', 'A loss function', 'An optimizer', 'A data augmentation method', 'a'),
    ],
    'Data Analysis with Pandas': [
        ('What is a DataFrame?', 'A list', 'A 2D data structure', 'A dictionary', 'A tuple', 'b'),
        ('Which method shows first 5 rows?', 'tail()', 'show()', 'head()', 'first()', 'c'),
        ('What does groupby() do?', 'Sorts data', 'Groups data by a column', 'Filters data', 'Merges data', 'b'),
        ('How do you read a CSV in pandas?', 'pd.load_csv()', 'pd.read_csv()', 'pd.open_csv()', 'pd.import_csv()', 'b'),
        ('What does dropna() do?', 'Drops columns', 'Drops rows with missing values', 'Fills missing values', 'Renames columns', 'b'),
    ],
    'NLP with Python': [
        ('What does NLP stand for?', 'Neural Language Processing', 'Natural Language Processing', 'Network Learning Processing', 'Numerical Language Processing', 'b'),
        ('What is tokenization?', 'Encrypting text', 'Splitting text into words/sentences', 'Translating text', 'Summarizing text', 'b'),
        ('What is stemming?', 'Adding prefixes', 'Reducing words to root form', 'Translating words', 'Counting words', 'b'),
        ('What is TF-IDF?', 'A neural network', 'A text vectorization method', 'A classification algorithm', 'A tokenizer', 'b'),
        ('What is sentiment analysis?', 'Translating text', 'Determining emotion in text', 'Counting sentences', 'Removing stopwords', 'b'),
    ],
    'Computer Vision Basics': [
        ('What is computer vision?', 'A display technology', 'Teaching computers to interpret images', 'A graphics card', 'A camera type', 'b'),
        ('What does OpenCV stand for?', 'Open Computer Vision', 'Open Central Vision', 'Optical Computer View', 'Open Core Vision', 'a'),
        ('What is a pixel?', 'A file format', 'The smallest unit of an image', 'A filter', 'A camera lens', 'b'),
        ('What is edge detection?', 'Finding image borders', 'Colorizing images', 'Compressing images', 'Resizing images', 'a'),
        ('What is object detection?', 'Removing objects', 'Identifying objects in images', 'Creating 3D models', 'Measuring distances', 'b'),
    ],
    'Reinforcement Learning': [
        ('What is reinforcement learning?', 'Supervised learning', 'Learning from rewards and penalties', 'Unsupervised clustering', 'Data preprocessing', 'b'),
        ('What is an agent in RL?', 'A dataset', 'The learner that takes actions', 'A reward function', 'An environment', 'b'),
        ('What is a reward in RL?', 'A penalty only', 'Feedback signal for actions', 'A training dataset', 'A neural layer', 'b'),
        ('What does Q-learning do?', 'Classifies data', 'Learns action values', 'Clusters data', 'Reduces dimensions', 'b'),
        ('What is the environment in RL?', 'The agent', 'The world the agent interacts with', 'The reward', 'The policy', 'b'),
    ],
    'React JS Complete Guide': [
        ('What is React?', 'A backend framework', 'A JavaScript UI library', 'A database', 'A CSS framework', 'b'),
        ('What is JSX?', 'A JavaScript extension for HTML-like syntax', 'A CSS preprocessor', 'A database query language', 'A testing framework', 'a'),
        ('What is a component?', 'A CSS class', 'A reusable UI building block', 'A database table', 'A server route', 'b'),
        ('What is useState?', 'A router hook', 'A state management hook', 'A lifecycle method', 'A CSS-in-JS tool', 'b'),
        ('What is props in React?', 'State variables', 'Data passed to components', 'CSS styles', 'Event handlers', 'b'),
    ],
    'NodeJS and Express': [
        ('What is Node.js?', 'A browser', 'A JavaScript runtime environment', 'A database', 'A CSS framework', 'b'),
        ('What is Express.js?', 'A testing tool', 'A web framework for Node.js', 'A database ORM', 'A frontend library', 'b'),
        ('What is middleware?', 'A database', 'Functions that run between request and response', 'A frontend component', 'A CSS tool', 'b'),
        ('What does npm stand for?', 'Node Package Manager', 'New Project Manager', 'Node Project Module', 'Network Package Manager', 'a'),
        ('What is a REST API?', 'A database type', 'An architectural style for web services', 'A CSS framework', 'A JavaScript library', 'b'),
    ],
    'Node.js and Express': [
        ('What is Node.js?', 'A browser', 'A JavaScript runtime environment', 'A database', 'A CSS framework', 'b'),
        ('What is Express.js?', 'A testing tool', 'A web framework for Node.js', 'A database ORM', 'A frontend library', 'b'),
        ('What is middleware?', 'A database', 'Functions that run between request and response', 'A frontend component', 'A CSS tool', 'b'),
        ('What does npm stand for?', 'Node Package Manager', 'New Project Manager', 'Node Project Module', 'Network Package Manager', 'a'),
        ('What is a REST API?', 'A database type', 'An architectural style for web services', 'A CSS framework', 'A JavaScript library', 'b'),
    ],
    'HTML and CSS Bootcamp': [
        ('What does HTML stand for?', 'Hyper Text Markup Language', 'High Text Machine Language', 'Hyper Transfer Markup Language', 'Home Tool Markup Language', 'a'),
        ('Which tag creates a heading?', '<head>', '<h1>', '<heading>', '<title>', 'b'),
        ('What does CSS stand for?', 'Cascading Style Sheets', 'Creative Style System', 'Computer Style Sheets', 'Colorful Style Sheets', 'a'),
        ('What is flexbox?', 'A JavaScript library', 'A CSS layout model', 'An HTML tag', 'A database', 'b'),
        ('Which property changes text color?', 'font-color', 'text-color', 'color', 'foreground', 'c'),
    ],
    'Full Stack Development': [
        ('What is full stack development?', 'Only frontend', 'Only backend', 'Both frontend and backend', 'Only database', 'c'),
        ('What is the frontend?', 'Server-side code', 'Database layer', 'User interface layer', 'API layer', 'c'),
        ('What is an API?', 'A database', 'An interface for communication between systems', 'A CSS framework', 'A JavaScript library', 'b'),
        ('What is a database?', 'A web server', 'An organized collection of data', 'A frontend framework', 'A CSS tool', 'b'),
        ('What is deployment?', 'Writing code', 'Making an app available on the internet', 'Testing code', 'Designing UI', 'b'),
    ],
    'Advanced Machine Learning': [
        ('What is ensemble learning?', 'Using one model', 'Combining multiple models', 'A single algorithm', 'A neural network type', 'b'),
        ('What is XGBoost?', 'A neural network', 'A gradient boosting algorithm', 'A clustering method', 'A data preprocessor', 'b'),
        ('What is hyperparameter tuning?', 'Training a model', 'Optimizing model configuration', 'Cleaning data', 'Visualizing data', 'b'),
        ('What is feature engineering?', 'Building models', 'Creating new features from raw data', 'Evaluating models', 'Deploying models', 'b'),
        ('What is cross-validation?', 'A loss function', 'A technique to evaluate model generalization', 'A data type', 'An optimizer', 'b'),
    ],
    'Django REST API Development': [
        ('What is DRF?', 'Django React Framework', 'Django REST Framework', 'Django Resource Factory', 'Django Render Function', 'b'),
        ('What is a serializer?', 'A router', 'Converts data to/from JSON', 'A view class', 'A URL pattern', 'b'),
        ('What is a ViewSet?', 'A template', 'A class combining multiple views', 'A URL pattern', 'A model field', 'b'),
        ('What HTTP method is used to create data?', 'GET', 'DELETE', 'POST', 'PUT', 'c'),
        ('What is authentication in DRF?', 'URL routing', 'Verifying user identity', 'Data serialization', 'Model creation', 'b'),
    ],
    'Advanced Python Programming': [
        ('What is a decorator?', 'A CSS tool', 'A function that modifies another function', 'A data type', 'A loop type', 'b'),
        ('What is a generator?', 'A class', 'A function that yields values lazily', 'A module', 'A decorator', 'b'),
        ('What is multithreading?', 'Running one thread', 'Running multiple threads concurrently', 'A data structure', 'A design pattern', 'b'),
        ('What is async programming?', 'Synchronous execution', 'Non-blocking execution', 'A data type', 'A module type', 'b'),
        ('What is OOP?', 'A procedure style', 'Object Oriented Programming', 'A functional paradigm', 'A scripting style', 'b'),
    ],
    'JavaScript Advanced Concepts': [
        ('What is a closure?', 'A loop', 'A function with access to outer scope variables', 'A data type', 'A CSS property', 'b'),
        ('What is a prototype?', 'A design tool', 'An object that other objects inherit from', 'A CSS class', 'A module', 'b'),
        ('What is a Promise?', 'A variable', 'An object representing async operation', 'A loop', 'A CSS property', 'b'),
        ('What does async/await do?', 'Runs synchronously', 'Simplifies Promise handling', 'Creates loops', 'Defines classes', 'b'),
        ('What is the event loop?', 'A for loop', 'A mechanism handling async operations', 'A CSS animation', 'A data structure', 'b'),
    ],
    'Intermediate Python': [
        ('What is OOP in Python?', 'A module', 'Object-oriented programming using classes', 'A loop type', 'A decorator', 'b'),
        ('What is exception handling?', 'Deleting errors', 'Managing runtime errors gracefully', 'A loop', 'A data type', 'b'),
        ('What is a regular expression?', 'A normal function', 'A pattern for matching strings', 'A loop', 'A module', 'b'),
        ('What is web scraping?', 'Building websites', 'Extracting data from websites', 'Hosting websites', 'Designing websites', 'b'),
        ('What does pip do?', 'Runs Python code', 'Installs Python packages', 'Debugs code', 'Compiles code', 'b'),
    ],
    'Advanced Python': [
        ('What is a metaclass?', 'A regular class', 'A class that creates classes', 'A decorator', 'A module', 'b'),
        ('What is a descriptor?', 'A comment', 'An object defining attribute access', 'A loop', 'A data type', 'b'),
        ('What is GIL in Python?', 'A loop', 'Global Interpreter Lock', 'A data type', 'A module', 'b'),
        ('What is memory management in Python?', 'Manual memory allocation', 'Automatic garbage collection', 'Using C extensions', 'Using pointers', 'b'),
        ('What are Python internals?', 'External libraries', 'The internal workings of CPython', 'A web framework', 'A database', 'b'),
    ],
    'Django Web Development': [
        ('What is Django?', 'A JavaScript framework', 'A Python web framework', 'A database', 'A CSS tool', 'b'),
        ('What is a model in Django?', 'A template', 'A Python class representing a database table', 'A URL pattern', 'A view function', 'b'),
        ('What is a view in Django?', 'A template', 'A function handling HTTP requests', 'A model field', 'A URL pattern', 'b'),
        ('What is a template in Django?', 'A Python class', 'An HTML file with Django template language', 'A URL pattern', 'A model', 'b'),
        ('What command runs the Django server?', 'django start', 'python manage.py runserver', 'django run', 'python run.py', 'b'),
    ],
    'HTML & CSS Basics': [
        ('What does HTML stand for?', 'Hyper Text Markup Language', 'High Text Machine Language', 'Hyper Transfer Markup Language', 'Home Tool Markup Language', 'a'),
        ('Which tag creates a paragraph?', '<para>', '<p>', '<paragraph>', '<pg>', 'b'),
        ('What does CSS stand for?', 'Cascading Style Sheets', 'Creative Style System', 'Computer Style Sheets', 'Colorful Style Sheets', 'a'),
        ('What is the box model?', 'A 3D model', 'Content, padding, border, margin layout', 'A JavaScript concept', 'A database model', 'b'),
        ('What is flexbox used for?', 'Animations', 'Layout alignment', 'Colors', 'Fonts', 'b'),
    ],
    'Machine Learning Basics': [
        ('What is machine learning?', 'Manual programming', 'Systems learning from data', 'A database type', 'A web framework', 'b'),
        ('What is a training dataset?', 'Test data', 'Data used to train a model', 'Validation data', 'Raw data', 'b'),
        ('What is classification?', 'Predicting numbers', 'Predicting categories', 'Clustering data', 'Reducing dimensions', 'b'),
        ('What is a decision tree?', 'A neural network', 'A tree-like model for decisions', 'A clustering method', 'A regression type', 'b'),
        ('What is model accuracy?', 'Training speed', 'Ratio of correct predictions', 'Number of features', 'Loss value', 'b'),
    ],
    'Computer Vision with OpenCV': [
        ('What is OpenCV?', 'A database', 'An open-source computer vision library', 'A web framework', 'A CSS tool', 'b'),
        ('What is image processing?', 'Creating images', 'Manipulating and analyzing images', 'Storing images', 'Printing images', 'b'),
        ('What is a contour?', 'A color', 'A curve joining continuous points of same intensity', 'A filter', 'A pixel', 'b'),
        ('What is object tracking?', 'Deleting objects', 'Following objects across video frames', 'Creating objects', 'Resizing objects', 'b'),
        ('What is color space?', 'A storage format', 'A model for representing colors', 'A filter type', 'A compression method', 'b'),
    ],
    'Natural Language Processing': [
        ('What is NLP?', 'Network Level Protocol', 'Natural Language Processing', 'Neural Learning Program', 'Numeric Language Parser', 'b'),
        ('What is a word embedding?', 'A font style', 'A dense vector representation of words', 'A tokenizer', 'A stemmer', 'b'),
        ('What is a transformer?', 'An electrical device', 'A deep learning model architecture', 'A tokenizer', 'A stemmer', 'b'),
        ('What is BERT?', 'A language model', 'Bidirectional Encoder Representations from Transformers', 'A tokenizer', 'A clustering method', 'b'),
        ('What is text classification?', 'Sorting files', 'Assigning categories to text', 'Translating text', 'Summarizing text', 'b'),
    ],
    'Data Science with Python': [
        ('What is data science?', 'Web development', 'Extracting insights from data', 'Database administration', 'Network management', 'b'),
        ('What is NumPy used for?', 'Web scraping', 'Numerical computing with arrays', 'Database queries', 'CSS styling', 'b'),
        ('What is data visualization?', 'Storing data', 'Representing data graphically', 'Cleaning data', 'Collecting data', 'b'),
        ('What is statistical analysis?', 'Building models', 'Analyzing data using statistics', 'Collecting data', 'Visualizing data', 'b'),
        ('What is a data pipeline?', 'A water pipe', 'A series of data processing steps', 'A database', 'A model', 'b'),
    ],
    'Data Visualization': [
        ('What is Matplotlib?', 'A database', 'A Python plotting library', 'A web framework', 'A machine learning tool', 'b'),
        ('What is Seaborn?', 'A CSS framework', 'A statistical data visualization library', 'A database', 'A web scraper', 'b'),
        ('What is Plotly?', 'A text editor', 'An interactive visualization library', 'A database', 'A machine learning tool', 'b'),
        ('What is a bar chart used for?', 'Showing trends', 'Comparing categories', 'Showing distributions', 'Showing relationships', 'b'),
        ('What is Dash?', 'A CSS property', 'A framework for building dashboards', 'A database', 'A neural network', 'b'),
    ],
    'SQL for Beginners': [
        ('What does SQL stand for?', 'Structured Query Language', 'Simple Query Language', 'Standard Query Logic', 'Sequential Query Language', 'a'),
        ('Which command retrieves data?', 'INSERT', 'UPDATE', 'SELECT', 'DELETE', 'c'),
        ('Which command adds new data?', 'SELECT', 'INSERT', 'UPDATE', 'DROP', 'b'),
        ('What does WHERE clause do?', 'Joins tables', 'Filters records', 'Sorts records', 'Groups records', 'b'),
        ('What is a JOIN?', 'A delete operation', 'Combining rows from multiple tables', 'A sorting method', 'An index', 'b'),
    ],
    'PostgreSQL Advanced': [
        ('What is PostgreSQL?', 'A NoSQL database', 'An open-source relational database', 'A web framework', 'A Python library', 'b'),
        ('What is an index in SQL?', 'A table', 'A data structure improving query speed', 'A constraint', 'A trigger', 'b'),
        ('What is a stored procedure?', 'A table', 'A saved SQL code block', 'An index', 'A view', 'b'),
        ('What is a trigger?', 'A stored procedure', 'Automatic action on database events', 'An index', 'A constraint', 'b'),
        ('What is database security?', 'Backing up data', 'Protecting data from unauthorized access', 'Indexing data', 'Querying data', 'b'),
    ],
    'Python — Beginner Course': [
        ('What is Python?', 'A snake', 'A programming language', 'An operating system', 'A database', 'b'),
        ('How do you write a comment in Python?', '//', '/* */', '#', '--', 'c'),
        ('What is a variable?', 'A function', 'A storage location for data', 'A loop', 'A module', 'b'),
        ('Which is correct to print in Python?', 'echo "hi"', 'console.log("hi")', 'print("hi")', 'printf("hi")', 'c'),
        ('What is indentation in Python?', 'A decoration', 'Whitespace used to define code blocks', 'A comment', 'A variable', 'b'),
    ],
}

fallback_questions = [
    ('What is the main topic of this course?', 'Option A', 'Option B', 'The course subject', 'Option D', 'c'),
    ('Which is a key concept in this course?', 'Concept A', 'The primary concept', 'Concept C', 'Concept D', 'b'),
    ('What is the best practice in this field?', 'Avoid planning', 'Follow best practices', 'Skip testing', 'Ignore documentation', 'b'),
    ('What should you do first when learning?', 'Skip basics', 'Jump to advanced', 'Start with fundamentals', 'Avoid practice', 'c'),
    ('What is the goal of this course?', 'To confuse', 'To entertain', 'To teach core skills', 'To waste time', 'c'),
]

added = 0
for course in Course.objects.all():
    questions = quiz_data.get(course.title, fallback_questions)
    quiz = Quiz.objects.create(
        course=course,
        title='Quiz: ' + course.title,
        pass_score=70
    )
    for q in questions:
        Question.objects.create(
            quiz=quiz,
            text=q[0],
            option_a=q[1],
            option_b=q[2],
            option_c=q[3],
            option_d=q[4],
            correct=q[5]
        )
    added += 1
    print('Added quiz for: ' + course.title)

print('Done! Total quizzes: ' + str(Quiz.objects.count()))
print('Total questions: ' + str(Question.objects.count()))