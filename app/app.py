from flask import Flask, render_template, request, redirect
import mysql.connector, os
from dotenv import load_dotenv

load_dotenv()
app = Flask(__name__)

def getConnection():
    return mysql.connector.connect(
        host=os.getenv('SQL_HOST'),
        user=os.getenv('SQL_USER'),
        password=os.getenv('SQL_PWD'),
        db=os.getenv('SQL_DB')
    )

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/add_device")
def add_device():
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("select manufacturerID, companyName from Manufacturer")
    manufacturers = cursor.fetchall()
    cursor.execute("select categoryID, categoryName from Category")
    categories = cursor.fetchall()
    connection.close()
    return render_template("add_device.html", manufacturers=manufacturers, categories=categories)

@app.route("/result")
def result():
    connection = getConnection()
    cursor = connection.cursor()
    modelName = request.args.get("modelName")
    if modelName:
        query = "insert into Device (modelName, releaseYear, basePrice, manufacturerID, categoryID) values (%s, %s, %s, %s, %s)"
        cursor.execute(query, (modelName, request.args.get("releaseYear"), request.args.get("basePrice"), request.args.get("manufacturerID"), request.args.get("categoryID")))
        connection.commit()
        connection.close()
        return redirect("/result")
    cursor.execute(
        "select Device.deviceID, modelName, releaseYear, basePrice, companyName, categoryName from Device "
        "left join Manufacturer on Device.manufacturerID = Manufacturer.manufacturerID "
        "left join Category on Device.categoryID = Category.categoryID"
    )
    rows = cursor.fetchall()
    connection.close()
    return render_template("result.html", rows=rows)

@app.route("/edit/<deviceID>")
def edit(deviceID):
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("select deviceID, modelName, releaseYear, basePrice from Device where deviceID=%s", (deviceID,))
    device = cursor.fetchone()
    connection.close()
    return render_template("edit.html", device=device)

@app.route("/update")
def update():
    connection = getConnection()
    cursor = connection.cursor()
    query = "update Device set modelName=%s, releaseYear=%s, basePrice=%s where deviceID=%s"
    cursor.execute(query, (request.args.get("modelName"), request.args.get("releaseYear"), request.args.get("basePrice"), request.args.get("deviceID")))
    connection.commit()
    connection.close()
    return redirect("/result")

@app.route("/delete_confirm/<deviceID>")
def delete_confirm(deviceID):
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("select deviceID, modelName from Device where deviceID=%s", (deviceID,))
    device = cursor.fetchone()
    connection.close()
    return render_template("delete_confirm.html", device=device)

@app.route("/delete/<deviceID>")
def delete(deviceID):
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("delete from Device where deviceID=%s", (deviceID,))
    connection.commit()
    connection.close()
    return redirect("/result")

@app.route("/devices")
def devices():
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute(
        "select Device.deviceID, modelName, releaseYear, basePrice, companyName, categoryName "
        "from Device "
        "left join Manufacturer on Device.manufacturerID = Manufacturer.manufacturerID "
        "left join Category on Device.categoryID = Category.categoryID"
    )
    rows = cursor.fetchall()
    connection.close()
    return render_template("devices.html", rows=rows)

@app.route("/device_os")
def device_os():
    deviceID = request.args.get("deviceID")
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("select modelName from Device where deviceID = %s", (deviceID,))
    device = cursor.fetchone()
    cursor.execute(
        "select Operating_System.osID, osName, versionNumber, Developer from Operating_System "
        "join Device_OS on Operating_System.osID = Device_OS.osID "
        "where Device_OS.deviceID = %s", (deviceID,)
    )
    rows = cursor.fetchall()
    connection.close()
    return render_template("device_os.html", device=device, deviceID=deviceID, rows=rows)

@app.route("/remove_os")
def remove_os():
    deviceID = request.args.get("deviceID")
    osID = request.args.get("osID")
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("delete from Device_OS where deviceID=%s and osID=%s", (deviceID, osID))
    connection.commit()
    connection.close()
    return redirect("/device_os?deviceID=" + deviceID)

@app.route("/os")
def os_list():
    connection = getConnection()
    cursor = connection.cursor()
    osName = request.args.get("osName")
    if osName:
        query = "insert into Operating_System (osName, versionNumber, Developer) values (%s, %s, %s)"
        cursor.execute(query, (osName, request.args.get("versionNumber"), request.args.get("developer")))
        connection.commit()
        connection.close()
        return redirect("/os")
    cursor.execute("select osID, osName, versionNumber, Developer from Operating_System")
    rows = cursor.fetchall()
    connection.close()
    return render_template("os.html", rows=rows)

@app.route("/edit_os/<osID>")
def edit_os(osID):
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("select osID, osName, versionNumber, Developer from Operating_System where osID=%s", (osID,))
    os_row = cursor.fetchone()
    connection.close()
    return render_template("edit_os.html", os_row=os_row)

@app.route("/update_os")
def update_os():
    connection = getConnection()
    cursor = connection.cursor()
    query = "update Operating_System set osName=%s, versionNumber=%s, Developer=%s where osID=%s"
    cursor.execute(query, (request.args.get("osName"), request.args.get("versionNumber"), request.args.get("developer"), request.args.get("osID")))
    connection.commit()
    connection.close()
    return redirect("/os")

@app.route("/delete_os_confirm/<osID>")
def delete_os_confirm(osID):
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("select osID, osName from Operating_System where osID=%s", (osID,))
    os_row = cursor.fetchone()
    connection.close()
    return render_template("delete_os_confirm.html", os_row=os_row)

@app.route("/delete_os/<osID>")
def delete_os(osID):
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("delete from Operating_System where osID=%s", (osID,))
    connection.commit()
    connection.close()
    return redirect("/os")

@app.route("/os_devices")
def os_devices():
    osID = request.args.get("osID")
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("select osName, versionNumber from Operating_System where osID = %s", (osID,))
    os_row = cursor.fetchone()
    cursor.execute(
        "select modelName, releaseYear, basePrice from Device "
        "join Device_OS on Device.deviceID = Device_OS.deviceID "
        "where Device_OS.osID = %s", (osID,)
    )
    rows = cursor.fetchall()
    connection.close()
    return render_template("os_devices.html", os_row=os_row, rows=rows)

@app.route("/add_os")
def add_os():
    deviceID = request.args.get("deviceID")
    osID = request.args.get("osID")
    connection = getConnection()
    cursor = connection.cursor()
    if deviceID and osID:
        cursor.execute("insert into Device_OS (deviceID, osID) values (%s, %s)", (deviceID, osID))
        connection.commit()
        connection.close()
        return redirect("/device_os?deviceID=" + deviceID)
    cursor.execute("select deviceID, modelName from Device")
    deviceRows = cursor.fetchall()
    cursor.execute("select osID, osName, versionNumber from Operating_System")
    osRows = cursor.fetchall()
    connection.close()
    return render_template("add_os.html", devices=deviceRows, oses=osRows)

@app.route("/manufacturers")
def manufacturers():
    connection = getConnection()
    cursor = connection.cursor()
    companyName = request.args.get("companyName")
    if companyName:
        query = "insert into Manufacturer (companyName, Country, yearFounded) values (%s, %s, %s)"
        cursor.execute(query, (companyName, request.args.get("country"), request.args.get("yearFounded")))
        connection.commit()
        connection.close()
        return redirect("/manufacturers")
    cursor.execute("select manufacturerID, companyName from Manufacturer")
    rows = cursor.fetchall()
    connection.close()
    return render_template("manufacturers.html", rows=rows)

@app.route("/edit_manufacturer/<manufacturerID>")
def edit_manufacturer(manufacturerID):
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("select manufacturerID, companyName, Country, yearFounded from Manufacturer where manufacturerID=%s", (manufacturerID,))
    manufacturer = cursor.fetchone()
    connection.close()
    return render_template("edit_manufacturer.html", manufacturer=manufacturer)

@app.route("/update_manufacturer")
def update_manufacturer():
    connection = getConnection()
    cursor = connection.cursor()
    query = "update Manufacturer set companyName=%s, Country=%s, yearFounded=%s where manufacturerID=%s"
    cursor.execute(query, (request.args.get("companyName"), request.args.get("country"), request.args.get("yearFounded"), request.args.get("manufacturerID")))
    connection.commit()
    connection.close()
    return redirect("/manufacturers")

@app.route("/delete_manufacturer_confirm/<manufacturerID>")
def delete_manufacturer_confirm(manufacturerID):
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("select manufacturerID, companyName from Manufacturer where manufacturerID=%s", (manufacturerID,))
    manufacturer = cursor.fetchone()
    connection.close()
    return render_template("delete_manufacturer_confirm.html", manufacturer=manufacturer)

@app.route("/delete_manufacturer/<manufacturerID>")
def delete_manufacturer(manufacturerID):
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("delete from Manufacturer where manufacturerID=%s", (manufacturerID,))
    connection.commit()
    connection.close()
    return redirect("/manufacturers")

@app.route("/manufacturer_devices")
def manufacturer_devices():
    manufacturerID = request.args.get("manufacturerID")
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("select companyName from Manufacturer where manufacturerID=%s", (manufacturerID,))
    manufacturer = cursor.fetchone()
    cursor.execute("select modelName, releaseYear, basePrice from Device where manufacturerID=%s", (manufacturerID,))
    rows = cursor.fetchall()
    connection.close()
    return render_template("manufacturer_devices.html", manufacturer=manufacturer, rows=rows)

@app.route("/categories")
def categories():
    connection = getConnection()
    cursor = connection.cursor()
    categoryName = request.args.get("categoryName")
    if categoryName:
        query = "insert into Category (categoryName, Description, avgPriceRange) values (%s, %s, %s)"
        cursor.execute(query, (categoryName, request.args.get("description"), request.args.get("avgPriceRange")))
        connection.commit()
        connection.close()
        return redirect("/categories")
    cursor.execute("select categoryID, categoryName from Category")
    rows = cursor.fetchall()
    connection.close()
    return render_template("categories.html", rows=rows)

@app.route("/edit_category/<categoryID>")
def edit_category(categoryID):
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("select categoryID, categoryName, Description, avgPriceRange from Category where categoryID=%s", (categoryID,))
    category = cursor.fetchone()
    connection.close()
    return render_template("edit_category.html", category=category)

@app.route("/update_category")
def update_category():
    connection = getConnection()
    cursor = connection.cursor()
    query = "update Category set categoryName=%s, Description=%s, avgPriceRange=%s where categoryID=%s"
    cursor.execute(query, (request.args.get("categoryName"), request.args.get("description"), request.args.get("avgPriceRange"), request.args.get("categoryID")))
    connection.commit()
    connection.close()
    return redirect("/categories")

@app.route("/delete_category_confirm/<categoryID>")
def delete_category_confirm(categoryID):
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("select categoryID, categoryName from Category where categoryID=%s", (categoryID,))
    category = cursor.fetchone()
    connection.close()
    return render_template("delete_category_confirm.html", category=category)

@app.route("/delete_category/<categoryID>")
def delete_category(categoryID):
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("delete from Category where categoryID=%s", (categoryID,))
    connection.commit()
    connection.close()
    return redirect("/categories")

@app.route("/category_devices")
def category_devices():
    categoryID = request.args.get("categoryID")
    minPrice = request.args.get("minPrice")
    maxPrice = request.args.get("maxPrice")
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("select categoryName from Category where categoryID=%s", (categoryID,))
    category = cursor.fetchone()
    query = "select modelName, releaseYear, basePrice from Device where categoryID=%s"
    params = [categoryID]
    if minPrice:
        query += " and basePrice >= %s"
        params.append(minPrice)
    if maxPrice:
        query += " and basePrice <= %s"
        params.append(maxPrice)
    cursor.execute(query, params)
    rows = cursor.fetchall()
    connection.close()
    return render_template("category_devices.html", category=category, rows=rows)

@app.route("/variants/<deviceID>")
def variants(deviceID):
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("select modelName from Device where deviceID=%s", (deviceID,))
    device = cursor.fetchone()
    variantNumber = request.args.get("variantNumber")
    if variantNumber:
        query = "insert into Device_Variant (deviceID, variantNumber, Color, storageCapacity, variantPrice) values (%s, %s, %s, %s, %s)"
        cursor.execute(query, (deviceID, variantNumber, request.args.get("color"), request.args.get("storageCapacity"), request.args.get("variantPrice")))
        connection.commit()
        connection.close()
        return redirect("/variants/" + deviceID)
    cursor.execute("select variantNumber, Color, storageCapacity, variantPrice from Device_Variant where deviceID=%s", (deviceID,))
    rows = cursor.fetchall()
    connection.close()
    return render_template("variants.html", device=device, deviceID=deviceID, rows=rows)

@app.route("/edit_variant/<deviceID>/<variantNumber>")
def edit_variant(deviceID, variantNumber):
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("select deviceID, variantNumber, Color, storageCapacity, variantPrice from Device_Variant where deviceID=%s and variantNumber=%s", (deviceID, variantNumber))
    variant = cursor.fetchone()
    connection.close()
    return render_template("edit_variant.html", variant=variant)

@app.route("/update_variant")
def update_variant():
    connection = getConnection()
    cursor = connection.cursor()
    query = "update Device_Variant set Color=%s, storageCapacity=%s, variantPrice=%s where deviceID=%s and variantNumber=%s"
    cursor.execute(query, (request.args.get("color"), request.args.get("storageCapacity"), request.args.get("variantPrice"), request.args.get("deviceID"), request.args.get("variantNumber")))
    connection.commit()
    connection.close()
    return redirect("/variants/" + request.args.get("deviceID"))

@app.route("/delete_variant/<deviceID>/<variantNumber>")
def delete_variant(deviceID, variantNumber):
    connection = getConnection()
    cursor = connection.cursor()
    cursor.execute("delete from Device_Variant where deviceID=%s and variantNumber=%s", (deviceID, variantNumber))
    connection.commit()
    connection.close()
    return redirect("/variants/" + deviceID)
    
@app.route("/compare")
def compare():
    connection = getConnection()
    cursor = connection.cursor()

    manufacturerID = request.args.get("manufacturerID")
    categoryID = request.args.get("categoryID")
    sort = request.args.get("sort")

    query = (
        "select Device.deviceID, modelName, releaseYear, basePrice, companyName, categoryName "
        "from Device "
        "left join Manufacturer on Device.manufacturerID = Manufacturer.manufacturerID "
        "left join Category on Device.categoryID = Category.categoryID where 1=1"
    )
    params = []
    if manufacturerID:
        query += " and Device.manufacturerID = %s"
        params.append(manufacturerID)
    if categoryID:
        query += " and Device.categoryID = %s"
        params.append(categoryID)
    if sort == "price_asc":
        query += " order by basePrice asc"
    elif sort == "price_desc":
        query += " order by basePrice desc"
    elif sort == "name":
        query += " order by modelName asc"

    cursor.execute(query, params)
    rows = cursor.fetchall()

    cursor.execute("select manufacturerID, companyName from Manufacturer")
    manufacturers = cursor.fetchall()
    cursor.execute("select categoryID, categoryName from Category")
    categories = cursor.fetchall()

    compareIDs = request.args.getlist("compare")
    compareRows = []
    if compareIDs:
        placeholders = ",".join(["%s"] * len(compareIDs))
        cursor.execute(
            "select Device.deviceID, modelName, releaseYear, basePrice, companyName, categoryName "
            "from Device "
            "left join Manufacturer on Device.manufacturerID = Manufacturer.manufacturerID "
            "left join Category on Device.categoryID = Category.categoryID "
            "where Device.deviceID in (" + placeholders + ")",
            compareIDs
        )
        compareRows = cursor.fetchall()

    connection.close()
    return render_template(
        "compare.html",
        rows=rows,
        manufacturers=manufacturers,
        categories=categories,
        compareRows=compareRows,
        manufacturerID=manufacturerID,
        categoryID=categoryID,
        sort=sort
    )






if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)