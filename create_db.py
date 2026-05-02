import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

try:
    # Connect to default postgres database to create the new user and db
    conn = psycopg2.connect(
        dbname='postgres',
        user='postgres',
        password='postgres',  # Assuming default/common local setup
        host='localhost',
        port='5432'
    )
    conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
    cursor = conn.cursor()
    
    # Check if user exists
    cursor.execute("SELECT 1 FROM pg_roles WHERE rolname='cad_user'")
    if not cursor.fetchone():
        cursor.execute("CREATE USER cad_user WITH PASSWORD 'password'")
        print("Created user 'cad_user'.")
    else:
        print("User 'cad_user' already exists.")
        
    # Check if database exists
    cursor.execute("SELECT 1 FROM pg_database WHERE datname='cad_automation'")
    if not cursor.fetchone():
        cursor.execute("CREATE DATABASE cad_automation OWNER cad_user")
        print("Created database 'cad_automation'.")
    else:
        print("Database 'cad_automation' already exists.")
        
    cursor.execute("GRANT ALL PRIVILEGES ON DATABASE cad_automation TO cad_user")
    print("Granted privileges.")
    
    cursor.close()
    conn.close()
except Exception as e:
    print(f"Error initializing database: {e}")
