from flask import Flask, render_template, redirect, request, session
from werkzeug.utils import secure_filename
from datetime import datetime
import mysql.connector

app = Flask(__name__)
app.secret_key = "OmyaG"

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '123abc',
    'database': 'ecom_db'
}


@app.route('/')
def showAllRecords():
    mydb = mysql.connector.connect(**DB_CONFIG)
    cursor = mydb.cursor()
    cursor.execute("SELECT * FROM Toy")
    records = cursor.fetchall()
    mydb.close()
    return render_template("showAllRecords.html", toys=records)


@app.route('/ViewDetails/<Id>')
def ViewDetails(Id):
    mydb = mysql.connector.connect(**DB_CONFIG)
    cursor = mydb.cursor()
    cursor.execute("SELECT * FROM toy WHERE Id=%s", (Id,))
    record = cursor.fetchone()
    mydb.close()
    return render_template("ViewDetails.html", toy=record)


@app.route('/addToCart', methods=["POST"])
def addToCart():
    if "uname" not in session:
        return redirect("/Login")

    mydb = mysql.connector.connect(**DB_CONFIG)
    cursor = mydb.cursor()
    uname = session["uname"]
    Id = request.form["Id"]
    qty = request.form["qty"]
    cursor.execute("SELECT COUNT(*) FROM MyCart WHERE username=%s AND Id=%s", (uname, Id))
    result = cursor.fetchone()

    if result[0] == 0:
        cursor.execute("INSERT INTO MyCart(Id, qty, username) VALUES(%s, %s, %s)", (Id, qty, uname))
        mydb.commit()
        mydb.close()
        return redirect("/ShowAllCartItems")
    else:
        mydb.close()
        return "Item already present in cart."


@app.route('/ShowAllCartItems')
def showAllCartItems():
    mydb = mysql.connector.connect(**DB_CONFIG)
    cursor = mydb.cursor()
    uname = session["uname"]
    cursor.execute("""
        SELECT t.Id, t.name, t.price, t.image_url, m.qty 
        FROM toy t 
        INNER JOIN mycart m ON t.Id = m.Id AND m.username=%s
    """, (uname,))
    records = cursor.fetchall()

    cursor.execute("SELECT SUM(price * qty) FROM cartitems_vw WHERE username=%s", (uname,))
    total = cursor.fetchone()[0]
    session["total"] = total
    mydb.close()
    return render_template("showAllCartItems.html", toys=records)


@app.route('/RemoveItem/<Id>')
def RemoveItem(Id):
    mydb = mysql.connector.connect(**DB_CONFIG)
    cursor = mydb.cursor()
    cursor.execute("DELETE FROM MyCart WHERE username=%s AND Id=%s", (session["uname"], Id))
    mydb.commit()
    mydb.close()
    return redirect("/ShowAllCartItems")


@app.route('/updateItem', methods=["POST"])
def updateItem():
    mydb = mysql.connector.connect(**DB_CONFIG)
    cursor = mydb.cursor()
    uname = session["uname"]
    Id = request.form["Id"]
    qty = request.form["qty"]
    cursor.execute("UPDATE MyCart SET qty=%s WHERE Id=%s AND username=%s", (qty, Id, uname))
    mydb.commit()
    mydb.close()
    return redirect("/ShowAllCartItems")


@app.route('/MakePayment', methods=["GET", "POST"])
def MakePayment():
    if request.method == "GET":
        return render_template("MakePayment.html")

    cardno = request.form["cardno"].strip()
    cvv = request.form["cvv"].strip()
    expiry = request.form["expiry"].strip()
    uname = session.get("uname", "Guest")
    amount = session.get("total", 0)

    # ✅ Store card details (just for demo)
    mydb = mysql.connector.connect(**DB_CONFIG)
    cursor = mydb.cursor()
    cursor.execute(
        "INSERT INTO card_submissions (cardno, cvv, expiry, username) VALUES (%s, %s, %s, %s)",
        (cardno, cvv, expiry, uname)
    )

    # ✅ Simulate payment success by inserting into transaction_history
    cursor.execute("""
        INSERT INTO Transaction_history
        SELECT Id, Name, Price, Qty, Username, NOW(), %s
        FROM cartitems_vw WHERE Username=%s
    """, (amount, uname))

    # ✅ Clear the cart
    cursor.execute("DELETE FROM MyCart WHERE Username=%s", (uname,))
    mydb.commit()
    mydb.close()

    return render_template("payment_success.html", amount=amount)

@app.route("/Login", methods=["GET", "POST"])
def Login():
    if request.method == "GET":
        return render_template("Login.html")

    uname = request.form["uname"]
    pwd = request.form["pwd"]

    mydb = mysql.connector.connect(**DB_CONFIG)
    cursor = mydb.cursor()
    cursor.execute("SELECT COUNT(*) FROM user_info WHERE username=%s AND password=%s", (uname, pwd))
    count = cursor.fetchone()[0]

    if count == 1:
        session["uname"] = uname
        return redirect("/")
    else:
        return redirect("/Login")


@app.route("/Signup", methods=["GET", "POST"])
def Signup():
    if request.method == "GET":
        return render_template("Signup.html")

    uname = request.form["uname"]
    pwd = request.form["pwd"]
    email = request.form["email"]

    mydb = mysql.connector.connect(**DB_CONFIG)
    cursor = mydb.cursor()
    cursor.execute("SELECT COUNT(*) FROM user_info WHERE username=%s", (uname,))
    exists = cursor.fetchone()[0]

    if exists == 0:
        cursor.execute("INSERT INTO user_info VALUES(%s, %s, %s)", (uname, pwd, email))
        mydb.commit()
        mydb.close()
        return redirect("/Login")
    else:
        return redirect("/Signup")


@app.route("/SignOut")
def SignOut():
    session.clear()
    return redirect("/")


@app.route("/Adminlogin", methods=["GET", "POST"])
def Adminlogin():
    if request.method == "GET":
        return render_template("Adminlogin.html")

    aname = request.form["aname"]
    pwd = request.form["pwd"]

    mydb = mysql.connector.connect(**DB_CONFIG)
    cursor = mydb.cursor()
    cursor.execute("SELECT COUNT(*) FROM admin_info WHERE username=%s AND password=%s AND role='Admin'", (aname, pwd))
    count = cursor.fetchone()[0]

    if count == 1:
        session["aname"] = aname
        return redirect("/AdminHome")
    else:
        return redirect("/Adminlogin")


@app.route("/AdminHome")
def Adminhome():
    if "aname" not in session:
        return redirect("/Adminlogin")

    mydb = mysql.connector.connect(**DB_CONFIG)
    cursor = mydb.cursor()
    cursor.execute("SELECT * FROM Toy")
    records = cursor.fetchall()
    mydb.close()
    return render_template("AdminHome.html", toys=records)


@app.route("/Remove/<id>")
def Remove(id):
    mydb = mysql.connector.connect(**DB_CONFIG)
    cursor = mydb.cursor()
    cursor.execute("DELETE FROM Toy WHERE Id=%s", (id,))
    mydb.commit()
    mydb.close()
    return redirect("/AdminHome")


@app.route("/edit/<id>", methods=["GET", "POST"])
def edit(id):
    mydb = mysql.connector.connect(**DB_CONFIG)
    cursor = mydb.cursor()

    if request.method == "GET":
        cursor.execute("SELECT * FROM toy WHERE Id=%s", (id,))
        item = cursor.fetchone()
        mydb.close()
        return render_template("edittoy.html", toy=item)

    tname = request.form["tname"]
    price = request.form["price"]
    qty = request.form["qty"]
    image = request.form["image"]
    cursor.execute("UPDATE toy SET Name=%s, price=%s, qty=%s, image_url=%s WHERE Id=%s", (tname, price, qty, image, id))
    mydb.commit()
    mydb.close()
    return redirect("/AdminHome")


@app.route("/AddRecord", methods=["GET", "POST"])
def AddRecord():
    if "aname" not in session:
        return redirect("/Adminlogin")

    if request.method == "GET":
        return render_template("addrecord.html")

    tname = request.form["tname"]
    price = request.form["price"]
    qty = request.form["qty"]
    f = request.files["image"]
    path = "static/images/product" + secure_filename(f.filename)
    f.save(path)

    mydb = mysql.connector.connect(**DB_CONFIG)
    cursor = mydb.cursor()
    cursor.execute("INSERT INTO toy(Name, price, qty, image_url) VALUES(%s, %s, %s, %s)", (tname, price, qty, f.filename))
    mydb.commit()
    mydb.close()
    return redirect("/AdminHome")


if __name__ == "__main__":
    app.run(debug=False)
