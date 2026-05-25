import psycopg2
import sys

def main():
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="elysian",
            password="elysian123",
            dbname="elysian"
        )
        cursor = conn.cursor()
        conn.autocommit = True

        print("Connected to database successfully.")

        # 1. Truncate token_usage_ledgers
        print("Clearing token_usage_ledgers (LLM Token history)...")
        cursor.execute("TRUNCATE TABLE token_usage_ledgers CASCADE;")

        # 2. Truncate pipelines
        print("Clearing pipelines (MLOps & health score history)...")
        cursor.execute("TRUNCATE TABLE pipelines CASCADE;")

        # 3. Truncate swarm_tasks
        print("Clearing swarm_tasks (Swarm review consensus history)...")
        cursor.execute("TRUNCATE TABLE swarm_tasks CASCADE;")

        # 4. Delete seeded documents if they exist
        print("Clearing seeded documents...")
        cursor.execute("DELETE FROM documents WHERE title = 'RAPBD Dinas Pendidikan 2026';")

        cursor.close()
        conn.close()
        print("\nSUCCESS: All simulated telemetry wiped! Database metrics are now starting from 0.")
    except Exception as e:
        print(f"Error executing database cleanup: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
