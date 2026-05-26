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
        
        tables = ["documents", "workflows", "pipelines", "token_usage_ledgers", "swarm_tasks"]
        
        # Get all tenants
        cursor.execute("SELECT id, name FROM tenants")
        tenants = cursor.fetchall()
        
        for tenant in tenants:
            tenant_id = tenant['id']
            print(f"\nTenant: {tenant['name']} ({tenant_id})")
            for table in tables:
                if table == "swarm_tasks":
                    # Swarm tasks don't have tenant_id directly, they join on documents
                    cursor.execute("""
                        SELECT COUNT(*) as count 
                        FROM swarm_tasks s 
                        JOIN documents d ON s.document_id = d.id 
                        WHERE d.tenant_id = %s
                    """, [tenant_id])
                else:
                    cursor.execute(f"SELECT COUNT(*) as count FROM {table} WHERE tenant_id = %s", [tenant_id])
                count = cursor.fetchone()['count']
                print(f"  - {table}: {count}")
                
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error querying database: {e}")

if __name__ == "__main__":
    main()
