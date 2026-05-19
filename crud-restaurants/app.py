from flask import Flask, render_template, request, redirect
from pymongo import MongoClient
from bson.objectid import ObjectId
import certifi

app = Flask(__name__)

# ======================================
# CONEXIÓN A MONGODB ATLAS
# ======================================
client = MongoClient(
    "mongodb+srv://abisailanderos2020_db_user:Juan12345@abisai.t4pinee.mongodb.net/?retryWrites=true&w=majority&appName=aBISAI",
    tls=True,
    tlsAllowInvalidCertificates=True
)

db = client["restaurantesDB"]          # Nombre de la base de datos
collection = db["restaurantes"]        # Nombre de la colección


# ======================================
# READ - Listar restaurantes
# ======================================
@app.route("/")
def index():
    borough = request.args.get("borough")
    cuisine = request.args.get("cuisine")

    query = {}
    if borough:
        query["borough"] = borough
    if cuisine:
        query["cuisine"] = cuisine

    restaurants = collection.find(query).limit(50)
    
    return render_template("index.html", restaurants=restaurants)


# ======================================
# CREATE - Nuevo restaurante
# ======================================
@app.route("/create", methods=["GET", "POST"])
def create():
    if request.method == "POST":
        new_restaurant = {
            "name": request.form["name"],
            "borough": request.form["borough"],
            "cuisine": request.form["cuisine"],
            "image": request.form.get("image"),  
            "address": {
                "zipcode": request.form["zipcode"]
            }
        }
        collection.insert_one(new_restaurant)
        return redirect("/")

    return render_template("create.html")


# ======================================
# UPDATE - Editar restaurante
# ======================================
@app.route("/edit/<id>", methods=["GET", "POST"])
def edit(id):
    restaurant = collection.find_one({"_id": ObjectId(id)})

    if request.method == "POST":
        collection.update_one(
            {"_id": ObjectId(id)},
            {"$set": {
                "name": request.form["name"],
                "borough": request.form["borough"],
                "cuisine": request.form["cuisine"],
                "image": request.form.get("image"),
                "address.zipcode": request.form["zipcode"]
            }}
        )
        return redirect("/")

    return render_template("edit.html", restaurant=restaurant)


# ======================================
# DELETE - Eliminar restaurante
# ======================================
@app.route("/delete/<id>")
def delete(id):
    collection.delete_one({"_id": ObjectId(id)})
    return redirect("/")


if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)

