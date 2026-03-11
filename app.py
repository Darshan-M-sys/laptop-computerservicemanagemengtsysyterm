from flask import Flask, render_template,request,redirect,url_for,session
from bson.objectid import ObjectId
from werkzeug.security import generate_password_hash,check_password_hash
from werkzeug.utils import secure_filename
import os
import uuid
from pymongo import MongoClient
UPLOAD_FOLDER = "static/uploads"
app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.secret_key='abdbdssfgdcscxcbxcbxcxcxcxnc'
client=MongoClient('mongodb://localhost:27017')
db=client['lacms']
collection=db['user']
requestCreate=db['requestCreate']
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/services")
def services():
    return render_template("services.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

@app.route("/login",methods=['GET','POST'])
def login():
    if request.method=="POST":
        email=request.form.get('email')
        password=request.form.get('password')
        data={'email':email,'password':password}
        existingUser=collection.find_one({'email':email})
       
        if not existingUser:
            return render_template('login.html',message='User not found',data=data)
        isPasswordMatch=check_password_hash(existingUser['password'],password)
        print(data)  
        if not isPasswordMatch:
             return render_template('login.html',message='Invalid Credential',data=data)
        else:
            session['user_id']=str(existingUser['_id'])
            session['name']=existingUser['name']
            return redirect(url_for('dashboard'))
    return render_template("login.html")
@app.route("/register",methods=['GET','POST'])
def register():
   if request.method=='POST':
     name=request.form.get('name')
     email=request.form.get('email')
     phone=request.form.get('phone')
     address=request.form.get('address')
     password=request.form.get('password')
     hashPass=generate_password_hash(password)
     data={ "name":name,"email":email,"phone":phone,"address":address,"password":hashPass}
     print(data)
     existing_user=collection.find_one({'email':email})
     if existing_user:
        return render_template('register.html',message="email already registered",data=data)
     else:
        collection.insert_one(data)
        return redirect(url_for('login'))
   return render_template("register.html",message="")
# customer sends the request
@app.route("/create/request",methods=["GET",'POST'])
def requestIssue():
    userId=session.get('user_id')
    if not userId :
       return redirect(url_for("login"))
    if request.method=="POST":
       
        user_data=collection.find_one({'_id':ObjectId(userId)})
        count=requestCreate.count_documents({})
        ticketId=f'ABC {count+1}'
        device_type=request.form.get('device_type')
        brand=request.form.get("brand")
        model=request.form.get('model')
        issue_category=request.form.get("issue_category")
        description=request.form.get('description')
        service_type=request.form.get("service_type")
        images=request.files.getlist('images')
        
        image_list = []

       
    
       
        for image in images:
         if image and image.filename != "":
             ext = os.path.splitext(image.filename) [1]  # keep file extension
             filename = f"{uuid.uuid4().hex}{ext}"     # unique filename
             image.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))
             image_list.append(filename)
        
        data = {'name':user_data['name'],'email':user_data['email'],'phone':user_data['phone'],'address':user_data['address'],'ticketId':ticketId,"device_type":device_type,'model':model,'brand':brand,'issue_category':issue_category,'description':description,'service_type':service_type,'images':image_list,
            'status':"pending"}
        
        requestCreate.insert_one(data)
        return redirect(url_for("dashboard"))
    return render_template('create-request.html')

@app.route("/customer/dashboard")
def dashboard():
    userId=session.get('user_id')
    data=collection.find_one({"_id":ObjectId(userId)})
    return render_template('customerDashboard.html')
if __name__ == "__main__":
    app.run(debug=True,port='8000')