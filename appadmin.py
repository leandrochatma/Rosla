import sqlite3
from werkzeug.security import generate_password_hash

conn = sqlite3.Connection('rosla.db')
cursor = conn.cursor()

username = 'admin'
password='Password100'

hashed_password = generate_password_hash(password)

try:
    cursor.execute('''
    INSERT INTO users (username,password , role)
    VALUES(?, ?, ?)

    ''',(username,hashed_password,'admin'))


    conn.commit()
    print('Administrator account created successfully')

except sqlite3.IntegrityError:
    print('Admin already exists')

finally:
    conn.close()
    
