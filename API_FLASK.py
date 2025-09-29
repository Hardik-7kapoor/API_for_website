from flask import Flask, request, jsonify
import traceback
from pymongo import MongoClient
app = Flask(__name__)
# --- MongoDB Connection ---
client = MongoClient("PASTE YOUR DATABASE LINK ")
db = client["data"]
trades_live = db["Falsk_Api"]
# --- Routes ---
# To get only one user by _id ===
@app.route("/find_user/<int:user_id>", methods=["GET"])
def Find_user(user_id):
    try:
        user = trades_live.find_one({"_id": user_id}, {"_id": 0})

        if user.get("account_status") != "true":
            return jsonify({"message": "Account is not active"}), 403
        elif user.get("account_status") == "true":
            return jsonify(user)
        else:
            return jsonify({"message": "User not found"}), 404
    except Exception :
        print(traceback.format_exc())
        return jsonify({"error": "Invalid user ID format"}), 400

@app.route("/user_data", methods=['GET'])
# To get all users ===
def get_user():
    try:
        users = list(trades_live.find({}, {"_id": 0}))
        return jsonify(users)
    except Exception:
        print(traceback.format_exc())
        return {"res": "error"} 

@app.route("/user", methods=['POST'])
# User by True False ====
def get_user_data():
    try:
        data = request.get_json()
        status_param = data.get("account_status").lower()
        users = list(trades_live.find({"account_status":status_param}, {"_id": 0, "Email":1}))
        return jsonify(users)
    except Exception:
        print(traceback.format_exc())
        return {"res": "error"}, 500

@app.route("/registration", methods=["POST"])
# To register a new user ===
def registration():
    try:
        new_user = request.get_json()
        last_user = trades_live.find_one(sort=[("_id", -1)])
        if last_user and "_id" in last_user:
            new_id = last_user["_id"] + 1
        else:
            new_id = 1
        new_user["_id"] = new_id

        # Default: account_status is False if not provided
        if "account_status" not in new_user:
            new_user["account_status"] = "true"

        trades_live.insert_one(new_user)
        return jsonify({"message": f"User added successfully with ID {new_user['_id']}"}), 201

    except Exception:
        print(traceback.format_exc())
        return {'res': 'error'}

# To update a user by _id ===
@app.route("/update_data/<int:user_id>", methods=['PUT'])
def update_user(user_id):
    try:
        new_data = request.get_json()
        if 'Email' in new_data:
            return jsonify({"message": "Email cannot be updated"}), 400
        if 'phn_no' in new_data:
            return jsonify({"message": "Phone number cannot be updated"}), 400
       
        # Update only if account_status is "true"
        updated_user = trades_live.find_one_and_update(
            {"_id": user_id, "account_status": "true"}, 
            {"$set": new_data})
        
        if not updated_user:
            return jsonify({"message": f"User with ID '{user_id}' not found or inactive"}), 404
        return jsonify({"message": f"User with ID '{user_id}' updated"}), 200
    except Exception:
        print(traceback.format_exc())
        return {'res': 'error'}

# To delete a user by _id ===
@app.route("/update_data_delete/<int:user_id>", methods=['DELETE'])
def delete_user(user_id):
    try:
        deleted_user = trades_live.find_one_and_delete(
            {"_id": user_id, "account_status": "false"})
        if not deleted_user:
            return jsonify({"message": f"User with ID '{user_id}' not found or Active "}), 404
        return jsonify({"message": f"Unactive user with ID '{user_id}' deleted"}), 200
    except Exception:
        print(traceback.format_exc())
        return {'res': 'error'}
    
# To delete all inactive users === 
@app.route("/delete_non_active", methods=['Get'])
def delete_non_active_user():
    try:
        filter_query = {"account_status": "false"}
        result = trades_live.delete_many(filter_query)
        deleted_count = result.deleted_count
        return jsonify({"message": f"{deleted_count} non-active users deleted successfully"}), 200
    except Exception:
        print(traceback.format_exc())
        return {"res": "error"}

# to update status only === 
@app.route("/update_status/<int:user_id>", methods=['PUT'])   
def update_status (user_id):
    try:
        user = trades_live.find_one({"_id": user_id})
        if not user:
            return jsonify({"message": f"User with ID '{user_id}' not found"}), 404

        new_data = request.get_json()
        if 'name' in new_data:
            return jsonify({"message": "name cannot be updated"}), 400
        if 'Email' in new_data:
            return jsonify({"message": "Email cannot be updated"}), 400
        
        if 'phn_no' in new_data:
            return jsonify({"message": "Phone number cannot be updated"}), 400
        
        trades_live.update_one({"_id": user_id}, {"$set": new_data})
        return jsonify({"message": f"User with ID '{user_id}' updated"}), 200    
    
    except Exception as e:
        print(traceback.format_exc())
        return {"res": "error"}
    
if __name__ == '__main__':
    app.run(port=5000, debug=True, host='0.0.0.0')



# ----------------------------------