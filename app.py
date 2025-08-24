from flask import Flask, render_template, request, redirect, session
import pymysql

app = Flask(__name__)
app.secret_key = 'supersecretkey'

# MySQL Connection
def get_db_connection():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='Abcd@1315',  # CHANGE THIS
        database='BANK_PROJRCT'
    )


# Dashboard Route
@app.route('/')
def home():
    if 'user' in session:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute("SELECT COUNT(*) FROM Customer")
        total_customers = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM Account")
        total_accounts = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM Loan")
        total_loans = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM Transaction")
        total_transactions = cur.fetchone()[0]

        cur.execute("SELECT Customer_ID, Name, Address, Phone, Email FROM Customer ORDER BY Customer_ID DESC LIMIT 5")
        recent_customers = cur.fetchall()

        cur.close()
        conn.close()

        return render_template('dashboard.html', user=session['user'],
                               customers=total_customers,
                               accounts=total_accounts,
                               loans=total_loans,
                               transactions=total_transactions,
                               recent_customers=recent_customers)
    return redirect('/login')


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    msg = ''
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM Users WHERE username=%s AND password=%s", (username, password))
        account = cur.fetchone()
        cur.close()
        conn.close()
        if account:
            session['user'] = username
            return redirect('/')
        else:
            msg = 'Incorrect username or password!'
    return render_template('login.html', msg=msg)


# Forgot Password
@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    msg = ''
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM Customer WHERE Name=%s AND Email=%s", (username, email))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user:
            msg = "✅ Reset link sent to your email (placeholder)"
        else:
            msg = "❌ User not found"

    return render_template("forgot_password.html", msg=msg)


# Logout
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')


# View Customers + Search
@app.route('/customers', methods=['GET', 'POST'])
def customers_page():
    if 'user' not in session:
        return redirect('/login')

    search_query = request.form.get('search')
    conn = get_db_connection()
    cur = conn.cursor()

    if search_query:
        cur.execute("SELECT * FROM Customer WHERE Name LIKE %s OR Email LIKE %s",
                    (f"%{search_query}%", f"%{search_query}%"))
    else:
        cur.execute("SELECT * FROM Customer")

    customers = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("view_customers.html", customers=customers, search_query=search_query or "")

@app.route('/add-customer', methods=['POST'])
def add_customer():
    if 'user' not in session:
        return redirect('/login')

    customer_id = request.form['customer_id']  # ← New field
    name = request.form['name']
    address = request.form['address']
    phone = request.form['phone']
    email = request.form['email']
    ssn = request.form['ssn']

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO Customer (Customer_ID, Name, Address, Phone, Email, SSN) VALUES (%s, %s, %s, %s, %s, %s)",
        (customer_id, name, address, phone, email, ssn)
    )
    conn.commit()
    cur.close()
    conn.close()
    return redirect('/')



# Transactions
@app.route('/transactions', methods=['GET', 'POST'])
def view_transactions():
    if 'user' not in session:
        return redirect('/login')

    search_query = request.form.get('search', '')
    conn = get_db_connection()
    cur = conn.cursor()

    if search_query:
        cur.execute("""
    SELECT * FROM Transaction
    WHERE 
      Transaction_ID LIKE %s OR
      Transaction_Type LIKE %s OR
      Date LIKE %s OR
      Account_ID LIKE %s
""", (f"%{search_query}%", f"%{search_query}%", f"%{search_query}%", f"%{search_query}%"))

    else:
        cur.execute("SELECT * FROM Transaction")

    transactions = cur.fetchall()
    cur.close()
    conn.close()

    return render_template("view_transactions.html", transactions=transactions, user=session['user'], search_query=search_query)




# Loans
@app.route('/loans', methods=['GET', 'POST'])
def view_loans():
    if 'user' not in session:
        return redirect('/login')

    search_query = request.form.get('search')
    conn = get_db_connection()
    cur = conn.cursor()

    if search_query:
        cur.execute("""
            SELECT * FROM Loan
            WHERE 
              Loan_ID LIKE %s OR
              Loan_Type LIKE %s OR
              Customer_ID LIKE %s OR
              Branch_ID LIKE %s
        """, (f"%{search_query}%", f"%{search_query}%", f"%{search_query}%", f"%{search_query}%"))
    else:
        cur.execute("SELECT * FROM Loan")

    loans = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("view_loans.html", loans=loans, user=session['user'], search_query=search_query or "")


# Banks
@app.route('/banks', methods=['GET', 'POST'])
def view_banks():
    if 'user' not in session:
        return redirect('/login')

    search_query = request.form.get('search')
    conn = get_db_connection()
    cur = conn.cursor()

    if search_query:
        cur.execute("""
            SELECT * FROM Bank
            WHERE Bank_ID LIKE %s OR Name LIKE %s
        """, (f"%{search_query}%", f"%{search_query}%"))
    else:
        cur.execute("SELECT * FROM Bank")

    banks = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("view_banks.html", banks=banks, user=session['user'], search_query=search_query or "")



# Branches
@app.route('/branches', methods=['GET', 'POST'])
def view_branches():
    if 'user' not in session:
        return redirect('/login')

    search_query = request.form.get('search')
    conn = get_db_connection()
    cur = conn.cursor()

    if search_query:
        cur.execute("""
            SELECT * FROM Branch 
            WHERE Branch_ID LIKE %s 
               OR Branch_Name LIKE %s 
               OR Location LIKE %s 
               OR Bank_ID LIKE %s
        """, (f"%{search_query}%", f"%{search_query}%", f"%{search_query}%", f"%{search_query}%"))
    else:
        cur.execute("SELECT * FROM Branch")

    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("view_branches.html", branches=data, user=session['user'], search_query=search_query or "")



# Accounts
@app.route('/accounts', methods=['GET', 'POST'])
def view_accounts():
    if 'user' not in session:
        return redirect('/login')

    search_query = request.form.get('search')
    conn = get_db_connection()
    cur = conn.cursor()

    if search_query:
        cur.execute("""
            SELECT * FROM Account 
            WHERE Account_ID LIKE %s 
               OR Account_Type LIKE %s 
               OR Branch_ID LIKE %s
        """, (f"%{search_query}%", f"%{search_query}%", f"%{search_query}%"))
    else:
        cur.execute("SELECT * FROM Account")

    data = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("view_accounts.html", accounts=data, user=session['user'], search_query=search_query or "")



# Employees
@app.route('/employees', methods=['GET', 'POST'])
def view_employees():
    if 'user' not in session:
        return redirect('/login')

    search_query = request.form.get('search')
    conn = get_db_connection()
    cur = conn.cursor()

    if search_query:
        cur.execute("""
            SELECT * FROM Employee 
            WHERE 
              Employee_ID LIKE %s OR 
              First_Name LIKE %s OR 
              Last_Name LIKE %s OR 
              Role LIKE %s
        """, (f"%{search_query}%",)*4)
    else:
        cur.execute("SELECT * FROM Employee")

    employees = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("view_employees.html", employees=employees, user=session['user'], search_query=search_query or "")

@app.route('/add-employee', methods=['POST'])
def add_employee():
    if 'user' not in session:
        return redirect('/login')

    emp_id = request.form['employee_id']
    first = request.form['first_name']
    last = request.form['last_name']
    role = request.form['role']
    salary = request.form['salary']
    branch = request.form['branch_id']
    bank = request.form['bank_id']
    ssn = request.form['ssn']
    phone = request.form['phone_number']

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO Employee (Employee_ID, First_Name, Last_Name, Role, Salary, Branch_ID, Bank_ID, SSN, Phone_Number)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, (emp_id, first, last, role, salary, branch, bank, ssn, phone))
    conn.commit()
    cur.close()
    conn.close()
    return redirect('/employees')



# Payments
@app.route('/payments', methods=['GET', 'POST'])
def view_payments():
    if 'user' not in session:
        return redirect('/login')

    search_query = request.form.get('search')
    conn = get_db_connection()
    cur = conn.cursor()

    if search_query:
        cur.execute("""
            SELECT * FROM Payment
            WHERE 
                CAST(Payment_ID AS CHAR) LIKE %s OR
                CAST(Loan_ID AS CHAR) LIKE %s OR
                CAST(Amount_Paid AS CHAR) LIKE %s OR
                Date LIKE %s
        """, (f"%{search_query}%", f"%{search_query}%", f"%{search_query}%", f"%{search_query}%"))
    else:
        cur.execute("SELECT * FROM Payment")

    data = cur.fetchall()
    cur.close()
    conn.close()

    return render_template("view_payments.html", payments=data, search_query=search_query or "", user=session['user'])



if __name__ == '__main__':
    app.run(debug=True, port=5001)


