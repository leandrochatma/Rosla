
from flask import Flask, render_template, request, redirect, url_for, flash, session
import os
import sqlite3
from werkzeug.utils import secure_filename
import uuid 
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps 
 
app=Flask(__name__)
#app.secret_key='bQ8v!fT@G$k9xLz#1uM4vC7wP2sJhXoE'
#app.secret_key='5c088c0200be092a2036d7d6fac6864689f19d1f81aad765a97ecc892c713ded'
app.secret_key=os.environ.get('SECRET_KEY')
 
if not app.secret_key:
    raise RuntimeError("Please configure the SECRET_KEY environment variable")


def login_required(f):
    @wraps(f)
    def decorated_function(*args,**kwargs):
        if 'username' not in session:
            flash('Please login first')
            return redirect(url_for('login'))
        return f(*args,**kwargs)
    return decorated_function

#this is secret message you goy, if you see this you're a tard
def role_required(required_role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args,**kwargs):
            if 'username' not in session:
                flash('Please log in first')
                return redirect(url_for('login'))
            if session.get('role')!=required_role:
                flash('Access denied. You dont have permission')
                return redirect(url_for('products'))
            return f(*args,**kwargs)
        return decorated_function
    return decorator
            



 
DATABASE='rosla.db'


UPLOAD_FOLDER = os.path.join('static','uploads')

app.config['UPLOAD_FOLDER']= UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 *1024 # 5 MB

ALLOWED_EXTENSIONS = {'png','jpg','jpeg','gif','webp'}

os.makedirs(UPLOAD_FOLDER,exist_ok=True)

def allowed_file(filename):
    return('.' in filename and filename.rsplit('.',1)[1].lower()in ALLOWED_EXTENSIONS
    )

def init_db():
    conn=sqlite3.connect(DATABASE)
    cursor=conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'staff'
        )
    ''')

#check whenever role column exists 
    cursor.execute("PRAGMA table_info(users)")
    columns = [column[1]for column in cursor.fetchall()]

    #Add role column to exisiting database ROSLA
    if 'role' not in columns:
        cursor.execute(""" 
        ALTER TABLE users
        ADD COLUMN role TEXT NOT NULL DEFAULT 'staff' """)

    cursor.execute('''
            CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id TEXT UNIQUE NOT NULL,
            product_name TEXT NOT NULL,
            product_quantity INTEGER NOT NULL,
            product_price REAL NOT NULL,
            product_image TEXT
            )
        ''')



    cursor.execute("PRAGMA table_info(products)")

    columns = [column[1] for column in cursor.fetchall()]

    if 'product_image' not in columns :
        cursor.execute(
            'ALTER TABLE products ADD COLUMN product_image TEXT' #COLUMNS
            )

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS customers
        ( 
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id TEXT UNIQUE NOT NULL,
        full_name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        address TEXT NOT NULL,
        password TEXT NOT NULL,
        phone TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
        
    conn.commit()
    conn.close()
 
 
@app.route('/')


def index():
    return render_template('index.html')

@app.route('/add_product', methods=['POST'])
@login_required
@role_required('admin')
def add_product():
 
    if 'username' not in session:
        return redirect(url_for('login'))
 
    product_id = request.form.get('product_id', '').strip()
    product_name = request.form.get('product_name', '').strip()
    product_price = request.form.get('product_price', '').strip()
    product_quantity = request.form.get('product_quantity', '').strip()
 
    image = request.files.get('product_image')
 
    # Validate input
    if not all([product_id, product_name, product_price, product_quantity]):
        flash('All product fields are required')
        return redirect(url_for('product'))
 
    try:
        price = float(product_price)
        quantity = int(product_quantity)
 
        if price < 0 or quantity < 1:
            flash('Price must be non-negative and quantity must be at least 1')
            return redirect(url_for('product'))
 
    except ValueError:
        flash('Please enter a valid price and quantity')
        return redirect(url_for('product'))
 
    # Validate image
    if not image or image.filename == '':
        flash('Please select a product image')
        return redirect(url_for('product'))
 
    if not allowed_file(image.filename):
        flash('Only PNG, JPG, JPEG, GIF and WEBP images are allowed')
        return redirect(url_for('product'))
 
    # Generate a unique filename
    extension = secure_filename(image.filename).rsplit('.', 1)[1].lower()
    # uuid.uuid4() Generates a random UUID.
    # .hex Removes the hyphens.
    # .{extension}" Combines the unique identifier with the image extension.
    image_filename = f"{uuid.uuid4().hex}.{extension}"
 
    image_path = os.path.join(
        app.config['UPLOAD_FOLDER'],
        image_filename
    )
 
    # Save image
    image.save(image_path)
 
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
 
    try:
        cursor.execute('''
            INSERT INTO products(
                product_id,
                product_name,
                product_price,
                product_quantity,
                product_image
            )
            VALUES (?, ?, ?, ?, ?)
        ''', (
            product_id,
            product_name,
            price,
            quantity,
            image_filename
        ))
 
        conn.commit()
 
        flash('Product successfully added with image!')
 
    except sqlite3.IntegrityError:
        if os.path.exists(image_path):
            os.remove(image_path)
 
        flash('Product id already exists')
 
    except Exception:
        if os.path.exists(image_path):
            os.remove(image_path)
 
        flash('An error occurred while adding the product')
 
    finally:
        conn.close()
 
    return redirect(url_for('product'))


 #edit not working mate


@app.route('/product.html')
@login_required
@role_required('admin')
def product():


    if 'username' not in session:
        return redirect(url_for('login'))


    


    return render_template('product.html')


@app.route('/login',methods=['GET','POST'])
# @login_required
# @role_required('admin')
def login():
    if request.method=='POST':
        #users=load_users()
        username=request.form.get('username','').strip()
        password=request.form.get('password','')
 
        conn=sqlite3.connect(DATABASE)
        cursor=conn.cursor()
        cursor.execute(
            # 'SELECT password FROM users WHERE username=?',
            # (username,)
            'SELECT username , password , role FROM users WHERE username=?',(username,)
        )
        user=cursor.fetchone()

        conn.close()
       
        if user and check_password_hash(user[1],password):
            #clear user session
            session.clear()

            session['username']=user[0]
            session['role'] = user[2]

            flash('Login successful')
            #redirect users based on role 
            if user[2]=='admin':
                return redirect(url_for('product'))
            elif user[2] == 'staff':
                return redirect(url_for('products'))

            # return redirect(url_for('product'))
            else:
                session.clear()
                flash('Invalid user role')

        else:
            flash('Invalid username or password')
    return render_template('login.html')






 
@app.route('/register', methods=['GET','POST'])
@login_required
@role_required('admin')
def register():
    if request.method=='POST':
        #users=load_users()
        username = request.form.get('username', '').strip()
        password=request.form.get('password','')
        role=request.form.get('role', 'staff')
       
        if not username or not password:
            flash('Username and password are required')
        elif role not in ['admin','staff']:
            flash("Invalid user role")
        else:
            hashed_password=generate_password_hash(password)
            #users[username]=password
            #save_users(users)
            #flash('Registration successful, please login')
            #return redirect(url_for('login'))
            try:
                conn=sqlite3.connect(DATABASE)
                cursor=conn.cursor()
               
                cursor.execute(
                    '''
                    INSERT INTO users(username, password , role )
                    VALUES(?, ?, ?)
                    ''',
                    (username, hashed_password , role))
                
                conn.commit()
                
                flash('Registration successful, please login')
                return redirect(url_for('login'))
            except sqlite3.IntegrityError:

                flash('Username already exists')
            finally:    
                conn.close()

                
 
    return render_template('register.html')



@app.route('/update_product/<int:id>', methods = ['GET','POST'])
@login_required
# @role_required('admin')
def update_product(id):

    if 'username' not in session:
        return redirect(url_for('login'))

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        'SELECT * FROM products WHERE id =?', (id,)

    )

    product = cursor.fetchone()


    if product is None:
        conn.close()
        flash('Product not found')
        return redirect(url_for('product'))


    if request.method == 'POST':
        product_id = request.form.get('product_id', '').strip()
        ProductName = request.form.get('ProductName', '').strip()
        Product_Price = request.form.get('Product_Price', '').strip()
        product_quantity = request.form.get('product_quantity', '').strip()


        if not all([product_id , ProductName , Product_Price , product_quantity, id  ]):
            flash('All products fields are required')
            conn.close()
            return redirect(url_for('update_product', id=id))


        try:
            price = float(Product_Price)
            quantity = int(product_quantity)


            if price < 0 or quantity < 1:
                flash('Price must be non negative and quantity must be at least 1')
                conn.close()
                return redirect(url_for('update_product', id=id))


        except ValueError:
            flash('Please enter a valid price and quantity')
            conn.close()
            return redirect(url_for('update_product',id=id))


        try:
            cursor.execute('''
            UPDATE products
            SET product_id=?,
            ProductName=?,
            Product_Price=?,
            product_quantity=?
            WHERE id=?
            ''', (product_id , ProductName , price , quantity , id))


            conn.commit()


            flash('Product successfully updated')


        except sqlite3.IntegrityError:
            flash('Product id already exists')


        finally:
            conn.close()


        return redirect(url_for('products'))


    conn.close()


    return render_template('update_product.html', product=product) 

@app.route('/delete_product/<int:id>' , methods = ['POST'])
@login_required

def delete_product(id):
    if 'username' not in session:
        return redirect(url_for('login'))
    conn=sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(
        'DELETE FROM products where id=?' , (id,)
    )
    if cursor.rowcount>0:
        conn.commit()
        flash('Product succesfully deleted')


    else:
        flash('product not found')

    conn.close()


    return redirect(url_for('products'))



# Display all products
@app.route('/products')
@login_required

def products():
 
   if 'username' not in session:
       return redirect(url_for('login'))
 
   conn = sqlite3.connect(DATABASE)
   conn.row_factory = sqlite3.Row
 
   cursor = conn.cursor()
 
   cursor.execute('''
       SELECT * FROM products
       ORDER BY id DESC
   ''')
 
   all_products = cursor.fetchall()
 
   conn.close()
 
   return render_template('displayallproducts.html', products=all_products)  




 
@app.route('/logout')
def logout():
    session.clear()
    #session.pop('username',None)
    flash('You have been logged out')
    return redirect(url_for('login'))
 
@app.route('/customer_register', methods = ['GET', 'POST'])
def customer_register():
    if request.method=='POST':
        full_name=request.form.get('full_name','').strip()
        email=request.form.get('email','').strip().lower()
        phone=request.form.get('phone','').strip()
        address=request.form.get('address','').strip()
        password=request.form.get('password','')


        if not all([full_name,email,phone,address,password]):
            flash("All fields are required")
            return render_template('customer_register.html')

        if len(password) < 8:
            flash('password must contain atleast 8 characters')
            return render_template('customer_register.html')

        customer_id=str(uuid.uuid4())
        hashed_password=generate_password_hash(password)

        conn=sqlite3.connect(DATABASE)

        try:
            cursor=conn.cursor()
            cursor.execute('''
                    INSERT INTO customers(
                    customer_id,
                    full_name,
                    email,
                    phone,
                    address,
                    password
                    )
                    VALUES(?, ?, ?, ?, ?, ?)
            ''',( 
                customer_id,
                full_name,
                email,
                phone,
                address,
                hashed_password

            ))

            conn.commit()

            flash('Customer registration is complete. Please Login')
            return redirect (url_for('customer_login'))
        except sqlite3.IntegrityError:
            flash('Email address already exists')
        finally:
            conn.close()
    return render_template('customer_register.html')

@app.route('/customer_login', methods = ['GET','POST'])
def customer_login():

    if request.method=='POST':

        email=request.form.get('email','').strip().lower()
        password=request.form.get('password','')

        conn=sqlite3.connect(DATABASE)
        cursor = conn.cursor()
        try:
            cursor.execute('''
            SELECT customer_id, full_name, email, password
            FROM customers
            WHERE email=?''',(email,))


            customer=cursor.fetchone()
        finally:
            conn.close()

        if customer and check_password_hash(customer[3], password):
            session.clear()
            session['customer_id']=customer[0]
            session['customer_name']=customer[1]
            session['customer_email']=customer[2]
            session['account_type']='customer'


            flash('Customer login Successfully')
            return redirect(url_for('customer_dashboard'))



        else:
            flash('Invalid email and password')
    return render_template('customer_login.html')

def customer_login_required(f):
    @wraps(f)
    def decorated_function(*args,**kwargs):
        if 'customer_id' not in session:
            flash('Please login as customer first')
            return redirect(url_for('customer_login'))
        return f(*args,**kwargs)
    return decorated_function



@app.route('/customer_dashboard')
@customer_login_required
def customer_dashboard():
    conn=sqlite3.connect(DATABASE)
    conn.row_factory=sqlite3.Row

    try:
        cursor=conn.cursor()
        cursor.execute('''
            SELECT *
            FROM customers
            WHERE customer_id=?
            ''',(session['customer_id'],))
        customer=cursor.fetchone()
    finally:
        conn.close()

    if customer is None:
        session.clear()
        flash('Customer account not found')
        return redirect(url_for('customer_login'))
    return render_template('customer_dashboard.html', customer=customer)

@app.route('/customer_products')
@customer_login_required
def customer_products():
 
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
 
    try:
        cursor = conn.cursor()
 
        cursor.execute('''
            SELECT
                product_id,
                product_name,
                product_price,
                product_quantity,
                product_image
            FROM products
            ORDER BY id DESC
        ''')
 
        all_products = cursor.fetchall()
 
    finally:
        conn.close()
 
    return render_template(
        'customer_products.html',
        products=all_products
    )

@app.route('/customer')
@login_required
@role_required('admin')

def customers():
    conn=sqlite3.connect(DATABASE)
    conn.row_factory=sqlite3.Row


    try:
        cursor=conn()

        cursor.execute('''
            SELECT id.,customer_id,full_name,email,phone,address,created_at
            FROM customers
            ORDER BY id DESC
            ''')


        all_customers=cursor.fetchall()
    finally:
        conn.close()

    return render_template('customers.html',customers=all_customers)


@app.route('/delete_customer/<int:id>', methods = ['POST'])
@login_required
@role_required('admin')


def deleted_customer(id):
    conn=sqlite3.connect(DATABASE)
    try:
        cursor=conn.cursor()
        cursor.execute(
            'DELETE FROM customers WHERE id=?',
            (id,)
        )
    
        conn.commit()
        if cursor.rowcount:
            flash('customer successfully deleted ')
        else:
            flash('customer not found')
    finally:
        conn.close()

    return redirect(url_for('customers'))


@app.route('/customer_logout')
def customer_logout():
    session.clear()
    flash('You have been logged out ')
    return redirect (url_for('customer_login'))













if __name__=='__main__':
    init_db()
    app.run(debug=True)
