from pymongo import MongoClient

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")

# Select MilkBook database
db = client["milkbook"]

# Collections
customers_collection = db["customers"]
products_collection = db["products"]
transactions_collection = db["transactions"]
inventory_collection = db["inventory"]
invoices_collection = db["invoices"]
customer_accounts_collection = db["customer_accounts"]
customer_sessions_collection = db["customer_sessions"]

print("MongoDB Connected Successfully!")