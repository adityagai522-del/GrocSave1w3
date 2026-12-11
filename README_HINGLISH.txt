GROCSAVE - BEGINNER SETUP GUIDE (Ubuntu / VS Code)

WHAT THIS PROJECT DOES
1. Family profile: family name, members, children, meals and outside meals.
2. Grocery inventory: add items, quantity, purchase date, expiry date and monthly use.
3. Shopping plan: monthly use minus current stock = estimated amount to buy.
4. Nutrition guide: basic information about common foods.
5. Wellness: gentle movement ideas with safety notes.
6. Food waste log: record wasted food and reasons.

IMPORTANT LIMITATIONS
- This is a beginner MVP, not a finished commercial product.
- Shopping calculation is a simple estimate, not machine learning.
- The expiry reminder is based only on dates entered by the user.
- Nutrition and wellness pages are general educational information, not personal medical advice.
- Database is local on your computer. No login, cloud hosting or multi-family accounts yet.
- Do not put real sensitive family information into a public demo.

STEP 1 - OPEN THE PROJECT
Extract grocsave.zip.
Open VS Code -> File -> Open Folder -> select the grocsave folder.

STEP 2 - OPEN TERMINAL
In VS Code: Terminal -> New Terminal.
Make sure terminal is inside the grocsave project folder.

STEP 3 - CREATE A VIRTUAL ENVIRONMENT
Run:
python3 -m venv .venv

STEP 4 - ACTIVATE IT
Run:
source .venv/bin/activate

If activation works, terminal usually shows (.venv) at the start.

STEP 5 - INSTALL FLASK
Run:
python -m pip install -r requirements.txt

STEP 6 - RUN THE WEBSITE
Run:
python app.py

Terminal will show a local address, usually:
http://127.0.0.1:5000

STEP 7 - OPEN IT
Open Chrome and type:
http://127.0.0.1:5000

Keep the terminal running while using the website.
To stop the server, return to terminal and press Ctrl+C.

STEP 8 - TEST IN THIS ORDER
A. Click Family Profile and save a test family.
B. Open Grocery Inventory and add Rice:
   quantity 5, unit kg, monthly use 8, expiry date optional.
C. Add Potato and Tomato with sample quantities.
D. Open Shopping Plan. Rice should show an estimated 3 kg to buy.
E. Return to inventory and use the "Used" box to update stock.
F. Open Nutrition and Wellness pages.
G. Open Waste Log and record a sample item that was wasted.

STEP 9 - WHERE YOUR DATA IS STORED
The app creates grocsave.db in the project folder automatically.
Do not delete this file if you want to keep your local records.
To reset all data for a fresh demo, stop the app and delete grocsave.db; it will be recreated next time.

PROJECT FILE STRUCTURE
grocsave/
  app.py                 Python backend and routes
  requirements.txt       Python package list
  grocsave.db            Created automatically when app runs
  templates/
    base.html            Shared navigation and page layout
    index.html           Main dashboard
    family.html          Family profile form
    inventory.html       Grocery stock page
    prediction.html      Shopping estimate page
    nutrition.html       Food information page
    wellness.html        Exercise and wellness page
    waste.html           Food waste record page
  static/
    style.css            Website styling

HOW TO UNDERSTAND THE CODE
- @app.route(...) connects a URL/page to a Python function.
- render_template(...) displays an HTML file from templates/.
- request.form[...] reads data submitted in a form.
- sqlite3 stores information in a local database.
- INSERT adds a database record.
- SELECT reads database records.
- UPDATE changes a record.
- DELETE removes a record.
- url_for(...) creates links to routes.
- flash(...) shows a short message after an action.

COMMON PROBLEMS
1. "No module named flask"
   Activate .venv, then run: python -m pip install -r requirements.txt

2. "python: command not found"
   Try: python3 app.py
   (If using python3, install dependencies with python3 -m pip install -r requirements.txt)

3. "Address already in use"
   Another server may be running. Stop it with Ctrl+C, then run again.

4. Page not updating
   Save the file and refresh browser. Flask debug mode normally reloads code changes.

NEXT DEVELOPMENT STEPS
1. Add edit-item functionality.
2. Add weekly/monthly consumption history instead of manually entered monthly use.
3. Build a real calendar view.
4. Add charts for waste by category and month.
5. Add login and secure cloud database before allowing multiple families.
6. Improve prediction only after collecting reliable usage data.
7. Validate nutrition content with reliable public health sources or a qualified dietitian.
