from flask import Flask, jsonify, render_template, request
import psycopg2

app = Flask(__name__)

# PostgreSQL connection details
DB_HOST = "localhost"
DB_NAME = "bloodfinal"
DB_USER = "bhavana"
DB_PASSWORD = "likecrazyqueen"

def get_db_connection():
    """Create a database connection"""
    conn = psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )
    return conn

@app.route('/')
def homepage():
    return render_template('homepage.html')

@app.route('/check_avail')
def CheckAvail():
    return render_template('CheckAvail.html')

@app.route('/requestblood')
def RequestB():
    return render_template('RequestBlood.html')

@app.route('/login')
def Login():
    return render_template('index.html')

@app.route('/pay')
def Payment():
    return render_template('payment.html')

@app.route('/donor')
def Donor():
    return render_template('donor.html')

@app.route('/branch')
def Branch():
    return render_template('branch.html')

@app.route('/check_avail', methods=['GET'])
def check_availability():
    city = request.args.get('city')
    print(f"City received: {city}")  # Check the received city value

    if not city:
        return jsonify({'error': 'City parameter is required'}), 400

    try:
        # Establish the database connection and execute the query
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT h.HospitalName AS Hospital_Name, 
                           b.BranchName AS Branch_Name,
                           b.City AS City,
                           bt.BloodGroup AS Blood_Type,
                           bt.Total_Units AS Available_Units
                    FROM Hospital h
                    JOIN Branch b ON h.City = b.City
                    JOIN Distribution d ON b.Branch_ID = d.Branch_ID
                    JOIN BloodType bt ON d.BloodType_ID = bt.BloodType_ID
                    WHERE b.City = %s
                """, (city,))

                # Fetch all results
                result = cur.fetchall()
                print(f"Query result: {result}")  # Debugging the query result

        if result:
            result_dict = [
                {
                    "Hospital_Name": row[0],
                    "Branch_Name": row[1],
                    "City": row[2],
                    "Blood_Type": row[3],
                    "Available_Units": row[4]
                } for row in result
            ]
            return jsonify({'result': result_dict})
        else:
            return jsonify({'result': [], 'message': 'No records found'})

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/get_branchid', methods=['GET'])
def get_branchid():
    try:
        # Connect to the database
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                # Execute the query
                cur.execute("SELECT Branch_ID FROM Branch")
                # Fetch and format results
                branch_ids = [row[0] for row in cur.fetchall()]
        # Return the list of branch IDs as JSON
        return jsonify(branch_ids), 200
    except Exception as e:
        # Handle exceptions and return an error response
        return jsonify({'error': str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)
