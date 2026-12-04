from flask import Flask ,request,redirect,url_for
app =Flask(__name__)


#routing#
# app=Flask(__name__)
# @app.route('/hi/<name>')
# def hello(name):
#     return 'Hello %s!' % name 
# if __name__ == '__main__':
#     app.debug=True
#     app.run()


#addition
# app =Flask(__name__)
# @app.route('/')
# def sayhello():
#     return 'Hello'
# @app.route('/<one>+<two>')
# def add(one,two):
#     return f"{one}+{two}={float(one)+float(two)}"
# if __name__ == '__main__':
#     app.debug=True
#     app.run()




#Prompting Hello
# @app.route('/')
# def sayhello():
#     return 'Hello'
# @app.route('/<name>')
# def sayhi(name):
#     return f'Hi,{name}'
# @app.route('/panel/<salutation>')
# def saysomething(salutation):
#     if salutation == 'guest':
#         return redirect(url_for('sayhello'))
#     else:
#         return redirect(url_for('sayhi',name =salutation))
   
    


@app.route('/success/<name>')
def success(name):
    return f'Hello,{name}'
@app.route('/login',methods=['POST','GET'])
def login():
    if request.method=='POST':
        user = request.form['firstname']
        return redirect(url_for('success',name=user))
    else:
        user=request.args.get('firstname')
        return redirect(url_for('success',name=user))
if __name__=='__main__':
    app.debug=True
    app.run()