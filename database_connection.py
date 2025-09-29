import mysql.connector as myconn
from datetime import datetime, timedelta
import random

mydb = myconn.connect(host="localhost",username="root", password="root", database="resort")
print(mydb, "Connection established...")
db_cursor = mydb.cursor() #Creating a cursor object to execute SQL queries

#creating property table
create_table_query = '''CREATE TABLE IF NOT EXISTS properties (
    property_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    location VARCHAR(255) NOT NULL
);'''

db_cursor.execute(create_table_query)
print("Table 'properties' created successfully.")

# Check if data already exists in the table
db_cursor.execute("SELECT COUNT(*) FROM properties;")
row_count = db_cursor.fetchone()[0]

if row_count == 0:
    # Insert data into the properties table if it's empty
    insert_query = """
    INSERT INTO properties (name, location)
    VALUES (%s, %s);
    """

    # Indian data to insert
    properties = [
        ('Taj Mahal Palace', 'Mumbai, Maharashtra'),
        ('Umaid Bhawan Palace', 'Jodhpur, Rajasthan'),
        ('The Oberoi Udaivilas', 'Udaipur, Rajasthan'),
        ('ITC Grand Chola', 'Chennai, Tamil Nadu'),
        ('The Leela Palace', 'New Delhi, Delhi'),
        ('Falaknuma Palace', 'Hyderabad, Telangana'),
        ('Evolve Back Resort', 'Kabini, Karnataka'),
        ('The Gateway Hotel', 'Varanasi, Uttar Pradesh'),
        ('Windflower Resort', 'Mysore, Karnataka'),
        ('Alila Diwa', 'Goa')
    ]

    # Execute the insert query
    db_cursor.executemany(insert_query, properties) 

    # Commit the transaction
    mydb.commit()
    print(f"{db_cursor.rowcount} records inserted successfully.")
else:
    print("Data already exists in the 'properties' table. No insertion performed.")
    

# Create the users table
create_users_table_query = """
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role ENUM('admin', 'manager', 'cleaner') NOT NULL,
    property_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (property_id) REFERENCES properties(property_id) ON DELETE CASCADE
);
"""

# Execute the create table query
db_cursor.execute(create_users_table_query)
print("Table 'users' checked or created successfully.")

# Check if data already exists in the 'users' table
db_cursor.execute("SELECT COUNT(*) FROM users;")
user_count = db_cursor.fetchone()[0]

if user_count == 0:
    # Prepare user data
    users = [
        ('Admin User', 'admin@example.com', 'securepassword', 'admin', properties[0][0])  # One admin
    ]

    # Add one manager and five cleaners for each property
    manager_counter = 1
    cleaner_counter = 1
    for property_id in properties:
        # One manager per property
        users.append((
            f"Manager {manager_counter}",
            f"manager{manager_counter}@example.com",
            'securepassword',
            'manager',
            property_id[0]
        ))
        manager_counter += 1

        # Five cleaners per property
        for _ in range(5):
            users.append((
                f"Cleaner {cleaner_counter}",
                f"cleaner{cleaner_counter}@example.com",
                'securepassword',
                'cleaner',
                property_id[0]
            ))
            cleaner_counter += 1

    # Insert data into the 'users' table
    insert_users_query = """
    INSERT INTO users (name, email, password, role, property_id)
    VALUES (%s, %s, %s, %s, %s);
    """
    db_cursor.executemany(insert_users_query, users)
    mydb.commit()

    print(f"{db_cursor.rowcount} users inserted successfully into 'users' table.")
else:
    print("Data already exists in the 'users' table. No insertion performed.")
    

#Add FK in properties table 
# Step 1: Add manager_id column to the properties table
alter_properties_query = """
ALTER TABLE properties
ADD COLUMN manager_id INT,
ADD CONSTRAINT fk_manager
FOREIGN KEY (manager_id) REFERENCES users(user_id) ON DELETE SET NULL;
"""

try:
    db_cursor.execute(alter_properties_query)
    print("Column 'manager_id' added to 'properties' table.")
except myconn.Error as err:
    print(f"Error: {err.msg}")

# Step 2: Update manager_id in the properties table
update_manager_id_query = """
UPDATE properties p
JOIN users u ON p.property_id = u.property_id
SET p.manager_id = u.user_id
WHERE u.role = 'manager';
"""

try:
    db_cursor.execute(update_manager_id_query)
    mydb.commit()
    print(f"{db_cursor.rowcount} rows updated with manager_id in 'properties' table.")
except myconn.Error as err:
    print(f"Error: {err.msg}")
    
# Create the appointments table
create_appointments_table_query = """
CREATE TABLE IF NOT EXISTS appointments (
    appointment_id INT AUTO_INCREMENT PRIMARY KEY,
    guest_name VARCHAR(100) NOT NULL,
    room_number INT NOT NULL,
    property_id INT NOT NULL,
    service_type ENUM('check-in', 'check-out', 'cleaning', 'maintenance') NOT NULL,
    scheduled_time DATETIME NOT NULL,
    status ENUM('pending', 'completed', 'canceled') NOT NULL,
    FOREIGN KEY (property_id) REFERENCES properties(property_id) ON DELETE CASCADE
);
"""

# Execute the create table query
db_cursor.execute(create_appointments_table_query)
print("Table 'appointments' checked or created successfully.")

# Check if data is already present in the appointments table
db_cursor.execute("SELECT COUNT(*) FROM appointments;")
appointment_count = db_cursor.fetchone()[0]

if appointment_count == 0:
    # Fetch all property IDs from the properties table
    db_cursor.execute("SELECT property_id FROM properties LIMIT 10;")  # Assuming 10 properties
    properties = db_cursor.fetchall()

    # Prepare appointment data
    appointments = []
    service_types = ['check-in', 'check-out', 'cleaning', 'maintenance']
    statuses = ['pending', 'completed', 'canceled']

    # Define the date range for random scheduling
    start_date = datetime(2025, 3, 1)  # Start date for random scheduling
    end_date = datetime(2025, 6, 30)  # End date for random scheduling

    # Generate one appointment for each room (5 rooms per property)
    room_count_per_property = 5

    for property_id in properties:
        for room_number in range(1, room_count_per_property + 1):
            service_type = service_types[room_number % len(service_types)]
            status = statuses[room_number % len(statuses)]

            # Generate a random datetime within the specified range
            delta = end_date - start_date
            random_days = random.randint(0, delta.days)
            random_seconds = random.randint(0, 86400)  # Number of seconds in a day
            scheduled_time = start_date + timedelta(days=random_days, seconds=random_seconds)

            appointments.append((
                f"Guest {property_id[0]}-{room_number}",
                room_number,
                property_id[0],
                service_type,
                scheduled_time,
                status
            ))

    # Insert data into the appointments table
    insert_appointments_query = """
    INSERT INTO appointments (guest_name, room_number, property_id, service_type, scheduled_time, status)
    VALUES (%s, %s, %s, %s, %s, %s);
    """

    db_cursor.executemany(insert_appointments_query, appointments)
    mydb.commit()

    print(f"{db_cursor.rowcount} appointments inserted successfully into the 'appointments' table.")
else:
    print("Data already exists in the 'appointments' table. No insertion performed.")

# SQL query to create the inventory table
create_inventory_table_query = """
CREATE TABLE IF NOT EXISTS inventory (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    property_id INT NOT NULL,
    item_name VARCHAR(100) NOT NULL,
    quantity INT NOT NULL,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (property_id) REFERENCES properties(property_id) ON DELETE CASCADE
);
"""

try:
    # Execute the query
    db_cursor.execute(create_inventory_table_query)
    print("Table 'inventory' created successfully.")
except myconn.Error as err:
    print(f"Error: {err.msg}")
    
# Get all property IDs from the properties table
db_cursor.execute("SELECT property_id FROM properties;")
properties = db_cursor.fetchall()

# Prepare inventory data
inventory_items = [
    ("Vacuum Cleaner", 10),
    ("Washing Machine", 5),
    ("Mops and Buckets", 20),
    ("Trash Bags", 50),
    ("Toiletries", 100),
]

# Define the date range for random dates
start_date = datetime(2025, 3, 1)  # Example start date
end_date = datetime(2025, 6, 30)  # Example end date

# Insert data into the inventory table if not already present
for property_id in properties:
    for item_name, quantity in inventory_items:
        # Check if the item already exists for the property
        check_query = """
        SELECT COUNT(*) FROM inventory
        WHERE property_id = %s AND item_name = %s;
        """
        db_cursor.execute(check_query, (property_id[0], item_name))
        count = db_cursor.fetchone()[0]

        if count == 0:
            # Generate a random datetime within the specified range
            delta = end_date - start_date
            random_days = random.randint(0, delta.days)
            random_seconds = random.randint(0, 86400)  # Number of seconds in a day
            last_updated = start_date + timedelta(days=random_days, seconds=random_seconds)

            # Insert the item if not present
            insert_query = """
            INSERT INTO inventory (property_id, item_name, quantity, last_updated)
            VALUES (%s, %s, %s, %s);
            """
            db_cursor.execute(insert_query, (property_id[0], item_name, quantity, last_updated))
            mydb.commit()

            print(f"Inserted {item_name} for property_id {property_id[0]} with last_updated: {last_updated}.")
        else:
            print(f"{item_name} for property_id {property_id[0]} already exists.")
            
# SQL query to create the cleaning_schedule table
create_table_query = """
CREATE TABLE IF NOT EXISTS cleaning_schedule (
    schedule_id INT AUTO_INCREMENT PRIMARY KEY,
    room_number INT NOT NULL,
    property_id INT NOT NULL,
    assigned_to INT NOT NULL,
    scheduled_date DATE NOT NULL,
    status ENUM('pending', 'in progress', 'completed') NOT NULL,
    FOREIGN KEY (property_id) REFERENCES properties(property_id) ON DELETE CASCADE,
    FOREIGN KEY (assigned_to) REFERENCES users(user_id) ON DELETE CASCADE
);
"""

try:
    db_cursor.execute(create_table_query)
    print("Table 'cleaning_schedule' created successfully.")
except myconn.Error as err:
    print(f"Error: {err.msg}")
    

# Truncate the cleaning_schedule table to reset the auto-increment ID
db_cursor.execute("TRUNCATE TABLE cleaning_schedule;")
print("Cleaning schedule table truncated. Auto-increment reset.")

# Prepare data for insertion
rooms_per_property = 5
records_inserted = 0

# Get all properties
db_cursor.execute("SELECT property_id FROM properties;")
properties = db_cursor.fetchall()

statuses = ['pending', 'in progress', 'completed']  # Possible statuses

# Define the date range for random dates
start_date = datetime(2025, 3, 1)  # Example start date
end_date = datetime(2025, 6, 30)  # Example end date

for property_index, property_id in enumerate(properties):
    property_id = property_id[0]

    # Get all cleaners for this property
    db_cursor.execute("""
        SELECT user_id FROM users 
        WHERE property_id = %s AND role = 'cleaner';
    """, (property_id,))
    cleaners = db_cursor.fetchall()

    if not cleaners:
        print(f"No cleaners found for property_id {property_id}. Skipping...")
        continue

    cleaner_index = 0  # To assign tasks to cleaners in a round-robin fashion

    for room_number in range(1, rooms_per_property + 1):
        if records_inserted >= 50:  # Limit to 50 records
            break

        # Generate a random datetime within the specified range
        delta = end_date - start_date
        random_days = random.randint(0, delta.days)
        random_seconds = random.randint(0, 86400)  # Number of seconds in a day
        scheduled_date = start_date + timedelta(days=random_days, seconds=random_seconds)

        random_status = random.choice(statuses)  # Assign random status

        # Insert the cleaning schedule
        insert_query = """
        INSERT INTO cleaning_schedule (room_number, property_id, assigned_to, scheduled_date, status)
        VALUES (%s, %s, %s, %s, %s);
        """
        assigned_to = cleaners[cleaner_index][0]  # Get cleaner user_id
        db_cursor.execute(insert_query, (room_number, property_id, assigned_to, scheduled_date, random_status))
        records_inserted += 1

        # Round-robin assignment of cleaners
        cleaner_index = (cleaner_index + 1) % len(cleaners)

# Commit changes to the database
mydb.commit()

# Output the result
if records_inserted > 0:
    print(f"{records_inserted} cleaning schedules inserted successfully with random statuses and dates.")
else:
    print("No new cleaning schedules were inserted.")

    
# Close the connection
db_cursor.close()
mydb.close()
