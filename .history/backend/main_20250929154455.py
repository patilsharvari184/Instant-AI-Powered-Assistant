import os
import mysql.connector
import google.generativeai as genai
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
import traceback
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import re
import pymysql

# Load environment variables
dotenv_path = os.path.join(os.path.dirname(__file__), ".env")
load_dotenv(dotenv_path)

# Get API key
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file!")
genai.configure(api_key=API_KEY)

# FastAPI App
app = FastAPI()

# Enable CORS for frontend-backend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MySQL database connection details
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'root',
    'database': 'resort'
}

# Function to establish a database connection
def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="root",
        database="resort",
        cursorclass=pymysql.cursors.DictCursor  # ✅ This handles row-to-dict mapping
    )

# Pydantic Models
class QueryRequest(BaseModel): # Request model for user queries
    query: str

# Function to generate SQL query using Gemini
def generate_sql_query(user_query):
    sql_prompt = f"""
    You are an AI assistant for a hotel and resort management system. Convert the user's natural language query into a **valid MySQL query**.

    ## **Guidelines for SQL Query Generation**:
    1. **Understand the intent** of the user query and generate the most relevant SQL statement.
    2. **Use only SELECT statements** (do not generate INSERT, UPDATE, DELETE, or DROP queries).
    3. **Ensure correct filtering** using WHERE conditions based on the query context.
    4. **For date-based queries**:
       - "Today" refers to the current date and should use `CURDATE()`.
       - "Tomorrow" refers to one day after the current date and should use `DATE_ADD(CURDATE(), INTERVAL 1 DAY)`.
       - "Yesterday" refers to one day before the current date and should use `DATE_SUB(CURDATE(), INTERVAL 1 DAY)`.
       - Appointments with dates **before the current date** are "past appointments."
       - Appointments with dates **after the current date** are "upcoming appointments."
    5. **Strictly adhere to the given database schema** (avoid columns or tables that do not exist).
    6. **DO NOT** include markdown syntax (`sql`, ` ``` `).
    7. **Only output the SQL query** without explanations.

    ## **Database Schema**:
    - **properties** (property_id, name, location)
    - **users** (user_id, name, email, password, role, property_id, on_duty)
    - **appointments** (appointment_id, guest_name, room_number, property_id, service_type, scheduled_time, status)
    - **inventory** (item_id, item_name, quantity, property_id, last_updated)
    - **cleaning_schedule** (schedule_id, room_number, property_id, assigned_to, scheduled_date, status)

    ## **Example Queries**:
    - **User Query:** "Who is checking in today?"
      **Generated SQL:**  
      `SELECT guest_name, room_number FROM appointments WHERE DATE(scheduled_time) = CURDATE() AND status = 'confirmed';`

    - **User Query:** "List all appointments for tomorrow."
      **Generated SQL:**  
      `SELECT appointment_id, guest_name, room_number, service_type, scheduled_time, status FROM appointments WHERE DATE(scheduled_time) = DATE_ADD(CURDATE(), INTERVAL 1 DAY);`

    - **User Query:** "What happened yesterday?"
      **Generated SQL:**  
      `SELECT * FROM appointments WHERE DATE(scheduled_time) = DATE_SUB(CURDATE(), INTERVAL 1 DAY);`

    - **User Query:** "Show past appointments."
      **Generated SQL:**  
      `SELECT * FROM appointments WHERE DATE(scheduled_time) < CURDATE();`

    - **User Query:** "Show upcoming appointments."
      **Generated SQL:**  
      `SELECT * FROM appointments WHERE DATE(scheduled_time) > CURDATE();`

    - **User Query:** "Which staff members are on duty?"
      **Generated SQL:**  
      `SELECT name, role FROM users WHERE on_duty = 1;`

    - **User Query:** "What items are low in stock?"
      **Generated SQL:**  
      `SELECT item_name, quantity FROM inventory WHERE quantity < 10;`

    Now, generate the SQL query for the following user request:  
    **User Query:** "{user_query}"  
    """

    model = genai.GenerativeModel("gemini-flash-1.5")
    sql_response = model.generate_content(sql_prompt)

    # Remove markdown formatting (if any)
    sql_query = re.sub(r"```(sql)?", "", sql_response.text, flags=re.IGNORECASE).strip()

    print(f"Generated SQL Query: {sql_query}")  # Debugging output
    return sql_query

# Chatbot API Endpoint
@app.post("/chatbot") # Chatbot API
async def chat(request: QueryRequest):
    try:
        user_query = request.query.lower()

        # Step 1: Generate SQL Query
        sql_query = generate_sql_query(user_query)

        # Step 2: Execute SQL Query
        with get_db_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute(sql_query)
                result = cursor.fetchall()

        # If no data is found
        if not result:
            return {"response": "No relevant data found in the database."}

        # Step 3: Summarize Data with Gemini
        formatted_prompt = f"""
        You are an AI assistant summarizing hotel management data. 
        Based on the following query and database results, provide a **clear and professional response**:

        **User Query:** "{user_query}"
        **Database Results:** {result}

        - The response should be **simple and easy to understand**.
        - **Do not add random information**.
        - **Only summarize the database data**.

        **Example Responses:**
        - If the query is about appointments, respond like: "There are 5 appointments today. Guest names: John Doe, Alice Smith."
        - If the query is about inventory, respond like: "Current stock includes 50 towels, 30 bedsheets, and 20 soaps."
        - If no data is available, respond like: "No appointments found today."
        """

        model = genai.GenerativeModel("gemini-flash-1.5")
        final_response = model.generate_content(formatted_prompt)

        return {"response": final_response.text}

    except Exception as e:
        print("⚠️ Error Traceback:")
        traceback.print_exc()
        return {"error": str(e)}

# Run FastAPI (for local testing)
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
