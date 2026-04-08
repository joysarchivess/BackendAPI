from flask import *
import pymysql
import os

# create the app
app = Flask(__name__)

# create a variable to store the folder name where image files will be stored
app.config['UPLOAD_FOLDER'] = 'static/images'

#using the decorator define the api url/endpoint
@app.route("/api/test", methods=['GET'])
def test():
    text ={"message": "Success, your api works fine"}
    print(text)
    return text


#signup api
@app.route("/api/signup", methods=['POST'])
def signup():

    # check if the method is POST
    if request.method=="POST":
        username=request.form['username']
        email=request.form['email']
        password=request.form['password']
        phone=request.form['phone']

        #connect to the database
        connection = pymysql.connect(host='localhost',user='root',password='',database='elland_sokogarden')

        #inserting the data into the database
        # connect to the database
        cursor =connection.cursor()
        cursor.execute('INSERT INTO users(username,email,password,phone) VALUES(%s,%s,%s,%s)',(username,email,password,phone))

        #save the changes in the database
        connection.commit()

        # return the success message
        return jsonify({
            "success":"Thank you for joining"
        })

#SIGN IN API
@app.route("/api/signin", methods=['POST'])
def signin():
    # extract user data from the form for posting
    email =request.form['email']
    password = request.form['password']
    

    # connect to the database
    connection = pymysql.connect(host='localhost', user='root', password='', database='elland_sokogarden')


    # create a cursor variable to initiate the connection to the db and return the results on the db about the user trying to signin
    cursor=connection.cursor()
    sql="SELECT * FROM users WHERE email = %s and password = %s"

    # prepare the data to be replaced on the placeholders
    data=(email,password)

    # cursor to execute the command and provide the data of the placeholders on the query
    cursor.execute(sql,data)

    # check the number of rows returned or found after execution
    count = cursor.rowcount

    if count==0:

        return jsonify({
            'message':'Login Failed'
        })
    else:
        # fetch the user detailsfrom the cursor 
        user = cursor.fetchone()
        return jsonify({
            'message':'Login Success',
            'user': user
        })


#add products api
# define the route OR endpoint
@app.route("/api/add_products", methods=['POST'])
# create the function to help add products
def add_products():
    # check the method
    if request.method=='POST':
        # fill the form
        product_name = request.form['product_name']
        product_description = request.form ['product_description']
        product_cost = request.form ['product_cost']
       # product_photo = request.form ['product_photo']

        # extract the image from the form
        photo = request.files['product_photo']

        # extract only the name of the image
        filename = photo.filename

        # specify where the image will be saved(static/images)
        photo_path =os.path.join(app.config['UPLOAD_FOLDER'], filename)

        # save the image IN THE FOLDER
        photo.save(photo_path)



        # connect to the database
        connection = pymysql.connect(host='localhost',user='root',password='',database='elland_sokogarden')


        # initiate the connection in the database and run sql query to insert the data 
        cursor= connection.cursor()
        cursor.execute("INSERT INTO product_details(product_name,product_description,product_cost,product_photo) VALUES(%s, %s, %s, %s)",(product_name,product_description,product_cost,filename))


        # save the data in the database
        connection.commit()



        # return the message to indicate the data was saved
        return jsonify({
            'success':'Product has been added successfully'
        })


#Get Products API
@app.route("/api/get_product_details", methods=['GET'])
def get_products_details():

    #connect to the db
    connection = pymysql.connect(host='localhost', user='root',password='',database='elland_sokogarden')


    #create a variable called cursor to fetch all products from a table called product details
    cursor =connection.cursor()
    cursor.execute('SELECT * FROM product_details')


    #a variable to store the return results 
    product_details = cursor.fetchone()


    # close the database connection
    connection.close()


    # return the fetch product_details
    return jsonify(product_details)


# Mpesa Payment Route/Endpoint 
import requests
import datetime
import base64
from requests.auth import HTTPBasicAuth

@app.route('/api/mpesa_payment', methods=['POST'])
def mpesa_payment():
    if request.method == 'POST':
        amount = request.form['amount']
        phone = request.form['phone']
        # GENERATING THE ACCESS TOKEN
        # create an account on safaricom daraja
        consumer_key = "GTWADFxIpUfDoNikNGqq1C3023evM6UH"
        consumer_secret = "amFbAoUByPV2rM5A"

        api_URL = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"  # AUTH URL
        r = requests.get(api_URL, auth=HTTPBasicAuth(consumer_key, consumer_secret))

        data = r.json()
        access_token = "Bearer" + ' ' + data['access_token']

        #  GETTING THE PASSWORD
        timestamp = datetime.datetime.today().strftime('%Y%m%d%H%M%S')
        passkey = 'bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919'
        business_short_code = "174379"
        data = business_short_code + passkey + timestamp
        encoded = base64.b64encode(data.encode())
        password = encoded.decode('utf-8')

        # BODY OR PAYLOAD
        payload = {
            "BusinessShortCode": "174379",
            "Password": "{}".format(password),
            "Timestamp": "{}".format(timestamp),
            "TransactionType": "CustomerPayBillOnline",
            "Amount": "1",  # use 1 when testing
            "PartyA": phone,  # change to your number
            "PartyB": "174379",
            "PhoneNumber": phone,
            "CallBackURL": "https://modcom.co.ke/api/confirmation.php",
            "AccountReference": "account",
            "TransactionDesc": "account"
        }

        # POPULAING THE HTTP HEADER
        headers = {
            "Authorization": access_token,
            "Content-Type": "application/json"
        }

        url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"  # C2B URL

        response = requests.post(url, json=payload, headers=headers)
        print(response.text)
        return jsonify({"message": "Please Complete Payment in Your Phone and we will deliver in minutes"})
    




















# RUN MY APP
if __name__ == '__main__':
    app.run(debug=True)



