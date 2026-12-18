import re
from flask import render_template
import secrets
import hashlib
from datetime import datetime, timezone, timedelta
from datetime import date, timedelta
from collections import defaultdict
from sklearn.ensemble import RandomForestRegressor
from dotenv import load_dotenv
import os

load_dotenv()

from flask import (

    Flask,

    render_template,

    request,

    jsonify

)

from bson import ObjectId

from werkzeug.security import (

    generate_password_hash,

    check_password_hash

)

from database import (

    customers_collection,

    products_collection,

    transactions_collection,

    inventory_collection,

    invoices_collection,

    customer_accounts_collection,

    customer_sessions_collection

)

app = Flask(

    __name__,

    template_folder="../frontend",

    static_folder="../static"

)
import os
@app.route("/admin-login", methods=["GET"])
def admin_login_page():
    return render_template("admin_login.html")

@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    data = request.get_json(silent=True) or {}

    username = data.get("username", "")
    password = data.get("password", "")

    admin_username = os.getenv("ADMIN_USERNAME")
    admin_password = os.getenv("ADMIN_PASSWORD")

    if (
        admin_username
        and admin_password
        and username == admin_username
        and password == admin_password
    ):
        return jsonify({
            "success": True,
            "message": "Login successful",
            "redirect": "/index"
        })

    return jsonify({
        "success": False,
        "message": "Invalid username or password"
    }), 401

@app.route("/index")

def home1():

    return render_template(

        "index.html"

    )

@app.route("/")

def home():

    return render_template(

        "homepage.html"

    )

@app.route(

    "/api/dashboard",

    methods=["GET"]

)

def dashboard_data():

    total_customers = (

        customers_collection.count_documents({})

    )

    transactions = list(

        transactions_collection.find()

    )


    paid_transactions = [

        transaction

        for transaction in transactions

        if transaction.get("status") == "Paid"

    ]


    today_revenue = sum(

        transaction.get(

            "amount",

            0

        )

        for transaction in paid_transactions

    )



    for transaction in transactions:

        transaction["_id"] = str(

            transaction["_id"]

        )



    return jsonify({

        "total_customers":

            total_customers,

        "today_revenue":

            today_revenue,

        "transactions":

            transactions

    })

@app.route("/customers")

def customers_page():

    return render_template(

        "customers.html"

    )

@app.route("/customer/account")
def customer_account_page():
    return render_template("customer_account.html")


@app.route(

    "/api/customers",

    methods=["GET"]

)

def get_customers():

    customers = list(

        customers_collection.find()

    )

    for customer in customers:

        customer["_id"] = str(

            customer["_id"]

        )

    return jsonify(

        customers

    )

@app.route(

    "/api/customers",

    methods=["POST"]

)

def add_customer():

    data = request.get_json()

    

    if not data.get("name"):

        return jsonify({

            "success":

                False,

            "message":

                "Customer name is required."

        })

    if not data.get("mobile"):

        return jsonify({

            "success":

                False,

            "message":

                "Mobile number is required."

        })


    customer = {

        "name":

            data.get(

                "name"

            ),

        "mobile":

            data.get(

                "mobile"

            ),

        "email":

            data.get(

                "email",

                ""

            ),

        "customer_type":

            data.get(

                "customer_type",

                "Regular"

            ),

        "address":

            data.get(

                "address",

                ""

            ),

        "milk_preference":

            data.get(

                "milk_preference",

                "Fresh Milk"

            )

    }

    

    customers_collection.insert_one(

        customer

    )

    return jsonify({

        "success":

            True,

        "message":

            "Customer added successfully."

    })

@app.route("/products")

def products_page():

    return render_template(

        "products.html"

    )

@app.route(

    "/api/products",

    methods=["GET"]

)

def get_products():

    products = list(

        products_collection.find()

    )

    for product in products:

        product["_id"] = str(

            product["_id"]

        )

    return jsonify(

        products

    )
@app.route(

    "/api/products",

    methods=["POST"]

)

def add_product():

    data = request.get_json()

    if not data:

        return jsonify({

            "success":

                False,

            "message":

                "No product data received."

        })

    if not data.get("name"):

        return jsonify({

            "success":

                False,

            "message":

                "Product name is required."

        })

    if not data.get("category"):

        return jsonify({

            "success":

                False,

            "message":

                "Product category is required."

        })
    try:

        purchase_price = float(

            data.get(

                "purchase_price",

                0

            )

        )

        selling_price = float(

            data.get(

                "selling_price",

                0

            )

        )

    except (

        ValueError,

        TypeError

    ):

        return jsonify({

            "success":

                False,

            "message":

                "Please enter valid prices."

        })

    product = {

        "name":

            data.get(

                "name"

            ),

        "category":

            data.get(

                "category"

            ),

        "unit":

            data.get(

                "unit",

                "Litre"

            ),

        "purchase_price":

            purchase_price,

        "selling_price":

            selling_price,

        "description":

            data.get(

                "description",

                ""

            ),

        "status":

            data.get(

                "status",

                "Active"

            )

    }
    products_collection.insert_one(

        product

    )

    return jsonify({

        "success":

            True,

        "message":

            "Product added successfully."

    })
@app.route(

    "/api/products/<product_id>",

    methods=["DELETE"]

)

def delete_product(

    product_id

):

    try:

        products_collection.delete_one({

            "_id":

                ObjectId(

                    product_id

                )

        })

        return jsonify({

            "success":

                True,

            "message":

                "Product deleted successfully."

        })

    except Exception:

        return jsonify({

            "success":

                False,

            "message":

                "Invalid product ID."

        })

@app.route("/inventory")

def inventory_page():

    return render_template(

        "inventory.html"

    )

@app.route(

    "/api/inventory",

    methods=["GET"]

)

def get_inventory():

    inventory = list(

        inventory_collection.find()

    )

    for item in inventory:

        item["_id"] = str(

            item["_id"]

        )

    return jsonify(

        inventory

    )

@app.route(

    "/api/inventory",

    methods=["POST"]

)

def add_inventory():

    data = request.get_json()

    if not data:

        return jsonify({

            "success":

                False,

            "message":

                "No inventory data received."

        })

    if not data.get("product"):

        return jsonify({

            "success":

                False,

            "message":

                "Product is required."

        })

    try:

        opening_stock = float(

            data.get(

                "opening_stock",

                0

            )

        )

        current_stock = float(

            data.get(

                "current_stock",

                opening_stock

            )

        )

        minimum_stock = float(

            data.get(

                "minimum_stock",

                0

            )

        )

    except (

        ValueError,

        TypeError

    ):

        return jsonify({

            "success":

                False,

            "message":

                "Please enter valid stock values."

        })

    existing_item = (

        inventory_collection.find_one({

            "product":

                data.get("product")

        })

    )

    if existing_item:

        return jsonify({

            "success":

                False,

            "message":

                "Inventory for this product already exists."

        })
    if current_stock <= 0:

        stock_status = "Out of Stock"

    elif current_stock <= minimum_stock:

        stock_status = "Low Stock"

    else:

        stock_status = "In Stock"

    inventory_item = {

        "product":

            data.get(

                "product"

            ),

        "category":

            data.get(

                "category",

                ""

            ),

        "unit":

            data.get(

                "unit",

                "Litre"

            ),

        "opening_stock":

            opening_stock,

        "current_stock":

            current_stock,

        "minimum_stock":

            minimum_stock,

        "stock_status":

            stock_status,

        "purchase_price":

            float(

                data.get(

                    "purchase_price",

                    0

                )

            ),

        "selling_price":

            float(

                data.get(

                    "selling_price",

                    0

                )

            )

    }

    inventory_collection.insert_one(

        inventory_item

    )

    return jsonify({

        "success":

            True,

        "message":

            "Inventory added successfully."

    })


@app.route(

    "/api/inventory/<inventory_id>/stock",

    methods=["PUT"]

)

def update_inventory_stock(

    inventory_id

):

    data = request.get_json()

    try:

        change_quantity = float(

            data.get(

                "quantity",

                0

            )

        )

    except (

        ValueError,

        TypeError

    ):

        return jsonify({

            "success":

                False,

            "message":

                "Invalid quantity."

        })

    if change_quantity <= 0:

        return jsonify({

            "success":

                False,

            "message":

                "Quantity must be greater than zero."

        })

    action = data.get(

        "action",

        "add"

    )

    item = inventory_collection.find_one({

        "_id":

            ObjectId(

                inventory_id

            )

    })

    if not item:

        return jsonify({

            "success":

                False,

            "message":

                "Inventory item not found."

        })

    current_stock = float(

        item.get(

            "current_stock",

            0

        )

    )

    minimum_stock = float(

        item.get(

            "minimum_stock",

            0

        )

    )


    if action == "add":

        new_stock = (

            current_stock +

            change_quantity

        )

    elif action == "reduce":

        new_stock = (

            current_stock -

            change_quantity

        )

        if new_stock < 0:

            return jsonify({

                "success":

                    False,

                "message":

                    "Stock cannot be negative."

            })

    else:

        return jsonify({

            "success":

                False,

            "message":

                "Invalid stock action."

        })


    if new_stock <= 0:

        stock_status = "Out of Stock"

    elif new_stock <= minimum_stock:

        stock_status = "Low Stock"

    else:

        stock_status = "In Stock"

    
    inventory_collection.update_one(

        {

            "_id":

                ObjectId(

                    inventory_id

                )

        },

        {

            "$set": {

                "current_stock":

                    new_stock,

                "stock_status":

                    stock_status

            }

        }

    )

    return jsonify({

        "success":

            True,

        "message":

            "Stock updated successfully.",

        "current_stock":

            new_stock,

        "stock_status":

            stock_status

    })

@app.route(

    "/api/inventory/<inventory_id>",

    methods=["DELETE"]

)

def delete_inventory(

    inventory_id

):

    try:

        inventory_collection.delete_one({

            "_id":

                ObjectId(

                    inventory_id

                )

        })

        return jsonify({

            "success":

                True,

            "message":

                "Inventory deleted successfully."

        })

    except Exception:

        return jsonify({

            "success":

                False,

            "message":

                "Invalid inventory ID."

        })


@app.route(

    "/api/inventory/low-stock",

    methods=["GET"]

)

def get_low_stock():

    low_stock_items = list(

        inventory_collection.find({

            "$expr": {

                "$lte": [

                    "$current_stock",

                    "$minimum_stock"

                ]

            }

        })

    )

    for item in low_stock_items:

        item["_id"] = str(

            item["_id"]

        )

    return jsonify(

        low_stock_items

    )

@app.route("/billing")

def billing_page():

    return render_template("billing.html")

@app.route("/api/invoices", methods=["GET"])

def get_invoices():

    invoices = list(

        invoices_collection.find().sort("_id", -1)

    )

    for invoice in invoices:

        invoice["_id"] = str(invoice["_id"])

    return jsonify(invoices)

@app.route("/api/invoices", methods=["POST"])

def create_invoice():

    data = request.get_json()

    if not data:

        return jsonify({

            "success": False,

            "message": "No invoice data received."

        })

    customer = data.get("customer", "").strip()

    invoice_number = data.get("invoice_number", "").strip()

    items = data.get("items", [])

    if not customer:

        return jsonify({

            "success": False,

            "message": "Customer is required."

        })

    if not invoice_number:

        return jsonify({

            "success": False,

            "message": "Invoice number is required."

        })

    if not items:

        return jsonify({

            "success": False,

            "message": "Please add at least one item."

        })

    try:

        subtotal = 0

        tax_amount = 0

        cleaned_items = []

        for item in items:

            quantity = float(

                item.get("quantity", 0)

            )

            rate = float(

                item.get("rate", 0)

            )

            tax_rate = float(

                item.get("tax_rate", 0)

            )

            if quantity <= 0:

                continue

            amount = quantity * rate

            item_tax = amount * tax_rate / 100

            subtotal += amount

            tax_amount += item_tax

            cleaned_items.append({

                "product": item.get(

                    "product",

                    ""

                ),

                "quantity": quantity,

                "unit": item.get(

                    "unit",

                    ""

                ),

                "rate": rate,

                "tax_rate": tax_rate,

                "amount": amount,

                "tax_amount": item_tax

            })

        if not cleaned_items:

            return jsonify({

                "success": False,

                "message": "Invalid invoice items."

            })

        grand_total = subtotal + tax_amount

        invoice_data = {

            "invoice_number": invoice_number,

            "customer": customer,

            "customer_mobile": data.get(

                "customer_mobile",

                ""

            ),

            "invoice_date": data.get(

                "invoice_date",

                ""

            ),

            "items": cleaned_items,

            "subtotal": round(

                subtotal,

                2

            ),

            "tax_amount": round(

                tax_amount,

                2

            ),

            "grand_total": round(

                grand_total,

                2

            ),

            "payment_status": data.get(

                "payment_status",

                "Pending"

            ),

            "notes": data.get(

                "notes",

                ""

            )

        }

        result = invoices_collection.insert_one(

            invoice_data

        )

        return jsonify({

            "success": True,

            "message":

                "Invoice created successfully.",

            "invoice_id":

                str(result.inserted_id),

            "grand_total":

                round(

                    grand_total,

                    2

                )

        })

    except (ValueError, TypeError):

        return jsonify({

            "success": False,

            "message":

                "Please enter valid quantity, rate and tax values."

        })


@app.route(

    "/api/invoices/<invoice_id>",

    methods=["DELETE"]

)

def delete_invoice(invoice_id):

    try:

        result = invoices_collection.delete_one({

            "_id": ObjectId(invoice_id)

        })

        if result.deleted_count == 0:

            return jsonify({

                "success": False,

                "message":

                    "Invoice not found."

            })

        return jsonify({

            "success": True,

            "message":

                "Invoice deleted successfully."

        })

    except Exception:

        return jsonify({

            "success": False,

            "message":

                "Invalid invoice ID."

        })

    
@app.route("/analytics")

def analytics_page():

    return render_template(

        "analytics.html"

    )

@app.route(

    "/api/analytics",

    methods=["GET"]

)

def get_analytics():

    try:

        
        total_customers = (

            customers_collection.count_documents({})

        )

        total_products = (

            products_collection.count_documents({})

        )

        total_invoices = (

            invoices_collection.count_documents({})

        )

        
        invoices = list(

            invoices_collection.find()

        )

        
        total_revenue = 0

        paid_revenue = 0

        pending_revenue = 0

        paid_count = 0

        pending_count = 0

        
        weekly_sales = {}

        product_sales = {}

        customer_sales = {}

        
        for invoice in invoices:

            
            grand_total = float(

                invoice.get(

                    "grand_total",

                    0

                ) or 0

            )

            
            status = invoice.get(

                "payment_status",

                "Pending"

            )

            total_revenue += grand_total

            if status == "Paid":

                paid_revenue += grand_total

                paid_count += 1

            else:

                pending_revenue += grand_total

                pending_count += 1

            
            customer = invoice.get(

                "customer",

                "Unknown"

            )

            if customer not in customer_sales:

                customer_sales[customer] = 0

            customer_sales[customer] += grand_total

            
            invoice_date = invoice.get(

                "invoice_date",

                ""

            )

            if invoice_date:

                try:

                    date_parts = invoice_date.split("-")

                    if len(date_parts) == 3:

                        year = int(

                            date_parts[0]

                        )

                        month = int(

                            date_parts[1]

                        )

                        day = int(

                            date_parts[2]

                        )

                        
                        week_number = (

                            ((day - 1) // 7) + 1

                        )

                        

                        week_key = (

                            f"{year}-{month:02d}-"

                            f"Week {week_number}"

                        )

                        if week_key not in weekly_sales:

                            weekly_sales[week_key] = 0

                        weekly_sales[week_key] += (

                            grand_total

                        )

                except (

                    ValueError,

                    TypeError

                ):

                    pass

            
            items = invoice.get(

                "items",

                []

            )

            for item in items:

                product = item.get(

                    "product",

                    "Unknown"

                )

                amount = float(

                    item.get(

                        "amount",

                        0

                    ) or 0

                )

                if product not in product_sales:

                    product_sales[product] = 0

                product_sales[product] += amount

       

        weekly_sales_list = []

        for week, amount in sorted(

            weekly_sales.items()

        ):

            
            display_week = week.split(

                "-",

                2

            )[-1]

            weekly_sales_list.append({

                "week":

                    display_week,

                "sales":

                    round(

                        amount,

                        2

                    )

            })

        
        product_sales_list = []

        for product, amount in sorted(

            product_sales.items(),

            key=lambda x: x[1],

            reverse=True

        ):

            product_sales_list.append({

                "product":

                    product,

                "sales":

                    round(

                        amount,

                        2

                    )

            })

        
        customer_sales_list = []

        for customer, amount in sorted(

            customer_sales.items(),

            key=lambda x: x[1],

            reverse=True

        ):

            customer_sales_list.append({

                "customer":

                    customer,

                "sales":

                    round(

                        amount,

                        2

                    )

            })

        
        return jsonify({

            "summary": {

                "total_customers":

                    total_customers,

                "total_products":

                    total_products,

                "total_invoices":

                    total_invoices,

                "total_revenue":

                    round(

                        total_revenue,

                        2

                    ),

                "paid_revenue":

                    round(

                        paid_revenue,

                        2

                    ),

                "pending_revenue":

                    round(

                        pending_revenue,

                        2

                    ),

                "paid_count":

                    paid_count,

                "pending_count":

                    pending_count

            },

            

            "weekly_sales":

                weekly_sales_list,

            "product_sales":

                product_sales_list,

            "customer_sales":

                customer_sales_list

        })

    except Exception as e:

        print(

            "Analytics Error:",

            e

        )

        return jsonify({

            "success":

                False,

            "message":

                "Unable to load analytics data."

        }), 500
    
#Random Forest
@app.route("/api/milk-demand-prediction", methods=["GET"])
def milk_demand_prediction():

    try:
        today = date.today()
        yesterday = today - timedelta(days=1)

        daily_sales = defaultdict(float)

        
        invoices = list(invoices_collection.find())

        for invoice in invoices:
            invoice_date = invoice.get("invoice_date")

            if not invoice_date:
                continue

            try:
                sale_date = date.fromisoformat(
                    str(invoice_date)[:10]
                )
            except (ValueError, TypeError):
                continue

            for item in invoice.get("items", []):

                product = str(
                    item.get("product", "")
                ).strip().lower()

                unit = str(
                    item.get("unit", "")
                ).strip().lower()

                try:
                    quantity = float(
                        item.get("quantity", 0) or 0
                    )
                except (ValueError, TypeError):
                    continue

                
                if "milk" not in product:
                    continue

                
                if unit in [
                    "l", "litre", "litres", "liter", "liters"
                ]:
                    litres = quantity

                elif unit in [
                    "ml", "millilitre", "milliliter"
                ]:
                    litres = quantity / 1000

                else:
                   
                    continue

                if litres > 0:
                    daily_sales[sale_date] += litres

        
        if not daily_sales:
            return jsonify({
                "success": False,
                "message": (
                    "Milk sales history not found. "
                    "Check invoice dates, product names and units."
                )
            }), 200

        
        first_date = min(daily_sales.keys())
        last_date = max(today, max(daily_sales.keys()))

        all_dates = []
        current_date = first_date

        while current_date <= last_date:
            all_dates.append(current_date)
            current_date += timedelta(days=1)

        # Actual sales for today and yesterday
        today_sales = round(
            daily_sales[today], 2
        )

        yesterday_sales = round(
            daily_sales[yesterday], 2
        )

        X = []
        y = []

        for i in range(7, len(all_dates)):

            features = [
                daily_sales[all_dates[i - lag]]
                for lag in range(1, 8)
            ]
            features.append(
                all_dates[i].weekday()
            )

            X.append(features)
            y.append(
                daily_sales[all_dates[i]]
            )
        if len(X) < 14:
            return jsonify({
                "success": True,
                "model": "Random Forest Regressor",
                "today_sales_litres": today_sales,
                "yesterday_sales_litres": yesterday_sales,
                "predicted_demand_litres": None,
                "prediction_for": (
                    today + timedelta(days=1)
                ).isoformat(),
                "training_days": len(X),
                "message": (
                    "Not enough historical data to train "
                    "the model. Record at least 21 days "
                    "of dated milk sales, preferably more."
                )
            })
        model = RandomForestRegressor(
            n_estimators=100,
            random_state=42,
            max_depth=6
        )
        model.fit(X, y)
        next_day = today + timedelta(days=1)

        prediction_features = [
            daily_sales.get(
                today - timedelta(days=lag - 1),
                0
            )
            for lag in range(1, 8)
        ]

        prediction_features.append(
            next_day.weekday()
        )

        prediction = float(
            model.predict([prediction_features])[0]
        )

        prediction = max(0, prediction)

        return jsonify({
            "success": True,
            "model": "Random Forest Regressor",
            "today_sales_litres": today_sales,
            "yesterday_sales_litres": yesterday_sales,
            "predicted_demand_litres": round(
                prediction, 2
            ),
            "prediction_for": next_day.isoformat(),
            "training_days": len(X),
            "message": (
                "Prediction generated successfully."
            )
        })

    except Exception as e:
        print(
            "Milk Demand Prediction Error:", e
        )

        return jsonify({
            "success": False,
            "message": (
                "Unable to generate milk demand prediction."
            )
        }), 500


@app.route(

    "/api/transactions",

    methods=["POST"]

)

def add_transaction():

    data = request.get_json()

    if not data:

        return jsonify({

            "success":

                False,

            "message":

                "No transaction data received."

        })


    try:

        quantity = float(

            data.get(

                "quantity",

                0

            )

        )

        rate = float(

            data.get(

                "rate",

                0

            )

        )

        amount = float(

            data.get(

                "amount",

                0

            )

        )

    except (

        ValueError,

        TypeError

    ):

        return jsonify({

            "success":

                False,

            "message":

                "Invalid quantity, rate or amount."

        })

    transaction = {

        "invoice":

            data.get(

                "invoice",

                ""

            ),

        "customer":

            data.get(

                "customer",

                ""

            ),

        "product":

            data.get(

                "product",

                ""

            ),

        "quantity":

            quantity,

        "rate":

            rate,

        "amount":

            amount,

        "status":

            data.get(

                "status",

                "Paid"

            )

    }

    transactions_collection.insert_one(

        transaction

    )

    return jsonify({

        "success":

            True,

        "message":

            "Transaction added successfully."

    })



@app.route(

    "/api/transactions",

    methods=["GET"]

)

def get_transactions():

    transactions = list(

        transactions_collection.find()

    )

    for transaction in transactions:

        transaction["_id"] = str(

            transaction["_id"]

        )

    return jsonify(

        transactions

    )

@app.route("/transactions")

def transactions_page():

    return render_template(

        "transactions.html"

    )

@app.route("/api/customer/transactions", methods=["GET"])
def customer_transactions_api():
    account = get_logged_in_customer()

    if not account:
        return jsonify({
            "success": False,
            "message": "Please login again."
        }), 401

    
    admin_customer = customers_collection.find_one({
        "mobile": account.get("phone", "")
    })

    if not admin_customer:
        return jsonify({
            "success": True,
            "transactions": [],
            "message": "Your account is not linked to an Admin customer record yet."
        }), 200

    customer_name = admin_customer.get("name", "")

    transactions = list(
        transactions_collection.find({
            "customer": customer_name
        }).sort("_id", -1)
    )

    result = []

    for transaction in transactions:
        result.append({
            "invoice": transaction.get("invoice", ""),
            "product": transaction.get("product", ""),
            "quantity": transaction.get("quantity", 0),
            "rate": transaction.get("rate", 0),
            "amount": transaction.get("amount", 0),
            "status": transaction.get("status", "")
        })

    return jsonify({
        "success": True,
        "transactions": result
    }), 200


@app.route("/customer/transactions")
def customer_transactions_page():
    return render_template("customer_transactions.html")

@app.route(

    "/api/customers/<customer_id>",

    methods=["DELETE"]

)

def delete_customer(

    customer_id

):

    try:

        customers_collection.delete_one({

            "_id":

                ObjectId(

                    customer_id

                )

        })

        return jsonify({

            "success":

                True,

            "message":

                "Customer deleted successfully."

        })

    except Exception:

        return jsonify({

            "success":

                False,

            "message":

                "Invalid customer ID."

        })



def get_token_hash(token):

    return hashlib.sha256(token.encode("utf-8")).hexdigest()

def get_logged_in_customer():

    auth_header = request.headers.get("Authorization", "")

    if not auth_header.startswith("Bearer "):

        return None

    token = auth_header[7:].strip()

    if not token:

        return None

    now = datetime.now(timezone.utc)

    session_data = customer_sessions_collection.find_one({

        "token_hash": get_token_hash(token),

        "expires_at": {"$gt": now}

    })

    if not session_data:

        return None

    try:

        customer_id = ObjectId(session_data["customer_id"])

    except Exception:

        return None

    return customer_accounts_collection.find_one({

        "_id": customer_id

    })



@app.route("/customer/register", methods=["GET"])

def customer_register_page():

    return render_template("customer_register.html")



@app.route("/api/customer/register", methods=["POST"])

def customer_register():

    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()

    email = str(data.get("email", "")).strip().lower()

    phone = str(data.get("phone", "")).strip()

    address = str(data.get("address", "")).strip()

    password = str(data.get("password", ""))

    if not all([name, email, phone, address, password]):

        return jsonify({

            "success": False,

            "message": "Please fill in all fields."

        }), 400

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):

        return jsonify({

            "success": False,

            "message": "Please enter a valid email address."

        }), 400

    if not re.fullmatch(r"\d{10}", phone):

        return jsonify({

            "success": False,

            "message": "Enter a valid 10-digit mobile number."

        }), 400

    if len(password) < 8:

        return jsonify({

            "success": False,

            "message": "Password must contain at least 8 characters."

        }), 400

    existing_account = customer_accounts_collection.find_one({

        "$or": [

            {"email": email},

            {"phone": phone}

        ]

    })

    if existing_account:

        return jsonify({

            "success": False,

            "message": "Email or mobile number is already registered."

        }), 409

    customer_accounts_collection.insert_one({

        "name": name,

        "email": email,

        "phone": phone,

        "address": address,

        "password_hash": generate_password_hash(password),

        "created_at": datetime.now(timezone.utc)

    })

    return jsonify({

        "success": True,

        "message": "Registration successful! Please login."

    }), 201



@app.route("/customer/login", methods=["GET"])

def customer_login_page():

    return render_template("customer_login.html")



@app.route("/api/customer/login", methods=["POST"])

def customer_login():

    data = request.get_json(silent=True) or {}

    email = str(data.get("email", "")).strip().lower()

    password = str(data.get("password", ""))

    account = customer_accounts_collection.find_one({

        "email": email

    })

    if (

        not account

        or not check_password_hash(

            account.get("password_hash", ""),

            password

        )

    ):

        return jsonify({

            "success": False,

            "message": "Invalid email or password."

        }), 401

    token = secrets.token_urlsafe(32)

    now = datetime.now(timezone.utc)

    customer_sessions_collection.insert_one({

        "token_hash": get_token_hash(token),

        "customer_id": str(account["_id"]),

        "created_at": now,

        "expires_at": now + timedelta(days=7)

    })

    return jsonify({

        "success": True,

        "message": "Login successful!",

        "token": token,

        "customer": {

            "name": account["name"],

            "email": account["email"],

            "phone": account["phone"]

        }

    }), 200



@app.route("/customer/dashboard", methods=["GET"])

def customer_dashboard_page():

    return render_template("customer_dashboard.html")



@app.route("/api/customer/me", methods=["GET"])

def customer_me():

    customer = get_logged_in_customer()

    if not customer:

        return jsonify({

            "success": False,

            "message": "Please login again."

        }), 401

    return jsonify({

        "success": True,

        "customer": {

            "name": customer["name"],

            "email": customer["email"],

            "phone": customer["phone"],

            "address": customer["address"]

        }

    }), 200


@app.route("/api/customer/dashboard-data", methods=["GET"])
def customer_dashboard_data():
    account = get_logged_in_customer()

    if not account:
        return jsonify({
            "success": False,
            "message": "Please login again."
        }), 401

    
    admin_customer = customers_collection.find_one({
        "mobile": account.get("phone", "")
    })

    if not admin_customer:
        return jsonify({
            "success": True,
            "linked": False,
            "message": "Your account is not linked to an Admin customer record yet.",
            "summary": {
                "total_transactions": 0,
                "total_amount": 0,
                "pending_amount": 0
            },
            "transactions": []
        }), 200

    customer_name = admin_customer.get("name", "")

    
    transactions = list(transactions_collection.find({
        "customer": customer_name
    }).sort("_id", -1))

    total_amount = sum(
        float(t.get("amount", 0) or 0)
        for t in transactions
    )

    pending_amount = sum(
        float(t.get("amount", 0) or 0)
        for t in transactions
        if str(t.get("status", "")).lower() == "pending"
    )

    recent_transactions = []

    for t in transactions[:5]:
        recent_transactions.append({
            "invoice": t.get("invoice", ""),
            "product": t.get("product", ""),
            "quantity": t.get("quantity", 0),
            "amount": t.get("amount", 0),
            "status": t.get("status", "")
        })

    return jsonify({
        "success": True,
        "linked": True,
        "customer": {
            "name": admin_customer.get("name", ""),
            "email": admin_customer.get("email", ""),
            "phone": admin_customer.get("mobile", ""),
            "address": admin_customer.get("address", ""),
            "milk_preference": admin_customer.get(
                "milk_preference", ""
            )
        },
        "summary": {
            "total_transactions": len(transactions),
            "total_amount": total_amount,
            "pending_amount": pending_amount
        },
        "transactions": recent_transactions
    }), 200




@app.route("/api/customer/logout", methods=["POST"])

def customer_logout():

    auth_header = request.headers.get("Authorization", "")

    if auth_header.startswith("Bearer "):

        token = auth_header[7:].strip()

        if token:

            customer_sessions_collection.delete_one({

                "token_hash": get_token_hash(token)

            })

    return jsonify({

        "success": True,

        "message": "Logged out successfully."

    }), 200




@app.route("/api/customer/invoices", methods=["GET"])
def customer_invoices_api():

    account = get_logged_in_customer()

    if not account:
        return jsonify({
            "success": False,
            "message": "Please login again."
        }), 401

    
    phone = str(account.get("phone", "")).strip()

    admin_customer = customers_collection.find_one({
        "mobile": phone
    })

    if not admin_customer:
        return jsonify({
            "success": True,
            "invoices": [],
            "message": "Your account is not linked to an Admin customer record yet."
        }), 200

    customer_name = admin_customer.get("name", "")

   
    invoices = list(
        invoices_collection.find({
            "customer": customer_name
        }).sort("_id", -1)
    )

   
    print("Logged-in customer:", repr(customer_name))
    print("Matching invoices:", len(invoices))
    print(
        "All invoice customer names:",
        invoices_collection.distinct("customer")
    )
    print(
        "Payment statuses:",
        invoices_collection.distinct("payment_status")
    )

    
    result = []

    for invoice in invoices:
        result.append({
            "id": str(invoice["_id"]),
            "invoice_number": invoice.get("invoice_number", ""),
            "customer": invoice.get("customer", ""),
            "invoice_date": invoice.get("invoice_date", ""),
            "items": invoice.get("items", []),
            "subtotal": invoice.get("subtotal", 0),
            "tax_amount": invoice.get("tax_amount", 0),
            "grand_total": invoice.get("grand_total", 0),
            "payment_status": invoice.get("payment_status", "Pending"),
            "notes": invoice.get("notes", "")
        })

    return jsonify({
        "success": True,
        "invoices": result
    }), 200


if __name__ == "__main__":

    app.run(

        debug=True

    )