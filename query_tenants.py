import psycopg2
from psycopg2.extras import RealDictCursor

def main():
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="elysian",
            password="elysian123",
            dbname="elysian"
        )
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        print("--- TENANTS ---")
        cursor.execute("SELECT id, name, plan_tier FROM tenants")
        for row in cursor.fetchall():
            print(f"ID: {row['id']} | Name: {row['name']} | Tier: {row['plan_tier']}")
            
        print("\n--- USERS ---")
        cursor.execute("SELECT id, email, full_name FROM users")
        for row in cursor.fetchall():
            print(f"ID: {row['id']} | Email: {row['email']} | Name: {row['full_name']}")
            
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error querying database: {e}")

if __name__ == "__main__":
    main()
