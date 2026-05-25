import psycopg2
from psycopg2.extras import RealDictCursor
import uuid
import random
from datetime import datetime, timedelta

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
        conn.autocommit = True
        
        # 1. Fetch active tenants
        cursor.execute("SELECT id, name FROM tenants")
        tenants = cursor.fetchall()
        print(f"Found {len(tenants)} active tenants to seed.")
        
        # We will seed 7 days of data leading up to the current date (May 25, 2026)
        end_date = datetime(2026, 5, 25, 12, 0, 0)
        
        # Base user to assign documents to
        cursor.execute("SELECT id FROM users LIMIT 1")
        user_row = cursor.fetchone()
        if not user_row:
            print("No users found in database to associate documents. Please register an admin first.")
            return
        user_id = user_row['id']
        
        for tenant in tenants:
            tenant_id = tenant['id']
            tenant_name = tenant['name']
            print(f"\nSeeding operational telemetry for Tenant: {tenant_name} ({tenant_id})")
            
            # Clean up existing seeded data for clean runs
            # We only delete ledger records in the range we are seeding
            cursor.execute("""
                DELETE FROM token_usage_ledgers 
                WHERE tenant_id = %s AND created_at >= %s AND created_at <= %s
            """, [tenant_id, end_date - timedelta(days=8), end_date + timedelta(days=1)])
            
            cursor.execute("""
                DELETE FROM pipelines 
                WHERE tenant_id = %s AND started_at >= %s AND started_at <= %s
            """, [tenant_id, end_date - timedelta(days=8), end_date + timedelta(days=1)])
            
            # A. Ensure we have at least one workflow and version for pipeline execution
            cursor.execute("SELECT id FROM workflows WHERE tenant_id = %s LIMIT 1", [tenant_id])
            wf_row = cursor.fetchone()
            
            if wf_row:
                workflow_id = wf_row['id']
            else:
                workflow_id = str(uuid.uuid4())
                cursor.execute("""
                    INSERT INTO workflows (id, tenant_id, name, status, created_at)
                    VALUES (%s, %s, 'RAG Compliance & Audit Flow', 'published', NOW())
                """, [workflow_id, tenant_id])
                
            cursor.execute("SELECT id FROM workflow_versions WHERE workflow_id = %s ORDER BY version_number DESC LIMIT 1", [workflow_id])
            version_row = cursor.fetchone()
            
            if version_row:
                version_id = version_row['id']
            else:
                version_id = str(uuid.uuid4())
                config_json = '{"nodes": [], "edges": []}'
                cursor.execute("""
                    INSERT INTO workflow_versions (id, workflow_id, version_number, configuration, created_at)
                    VALUES (%s, %s, 1, %s, NOW())
                """, [version_id, workflow_id, config_json])
                
            # B. Ensure we have a document for Swarm review
            cursor.execute("SELECT id FROM documents WHERE tenant_id = %s LIMIT 1", [tenant_id])
            doc_row = cursor.fetchone()
            
            if doc_row:
                document_id = doc_row['id']
            else:
                document_id = str(uuid.uuid4())
                cursor.execute("""
                    INSERT INTO documents (id, tenant_id, user_id, title, category, status, created_at, last_updated_at)
                    VALUES (%s, %s, %s, 'RAPBD Dinas Pendidikan 2026', 'RAPBD', 'completed', NOW(), NOW())
                """, [document_id, tenant_id, user_id])
                
            # C. Seed 7 days of Token Usage Ledgers
            print("  - Seeding 7 days of Token Usage Ledgers...")
            models = ["MiniMax-M2.5", "gpt-4o-mini", "embo-01"]
            for d in range(7):
                current_day = end_date - timedelta(days=d)
                
                # Insert 2-3 log entries per day for different models
                for model in models:
                    prompt = random.randint(45000, 110000)
                    completion = random.randint(25000, 75000)
                    total = prompt + completion
                    cost = total * 0.00000015
                    
                    ledger_id = str(uuid.uuid4())
                    cursor.execute("""
                        INSERT INTO token_usage_ledgers (id, tenant_id, workflow_id, model, prompt_tokens, completion_tokens, cost, created_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, [ledger_id, tenant_id, workflow_id, model, prompt, completion, cost, current_day])
                    
            # D. Seed 7 days of Pipeline Executions (MLOps / Health Score)
            print("  - Seeding 7 days of Pipeline Executions...")
            for d in range(7):
                current_day = end_date - timedelta(days=d)
                
                # Insert 3-6 executions per day
                num_runs = random.randint(3, 6)
                for r in range(num_runs):
                    run_id = str(uuid.uuid4())
                    run_name = f"Execution-{int(current_day.timestamp()) + r * 120}"
                    
                    # 90% success, 10% failed
                    status = "success" if random.random() > 0.1 else "failed"
                    
                    # Latency metrics: P95 should be around 350ms, some spikes
                    latency = random.randint(180, 850)
                    if random.random() > 0.95:  # latency spike
                        latency = random.randint(1200, 2500)
                        
                    started_at = current_day - timedelta(minutes=random.randint(5, 120))
                    completed_at = started_at + timedelta(milliseconds=latency)
                    
                    cursor.execute("""
                        INSERT INTO pipelines (id, tenant_id, workflow_version_id, name, status, execution_time_ms, started_at, completed_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, [run_id, tenant_id, version_id, run_name, status, latency, started_at, completed_at])
                    
            # E. Ensure we have completed Swarm Tasks with actual budget savings
            cursor.execute("""
                SELECT COUNT(*) as count 
                FROM swarm_tasks s 
                JOIN documents d ON s.document_id = d.id 
                WHERE d.tenant_id = %s AND s.status = 'COMPLETED'
            """, [tenant_id])
            swarm_count = cursor.fetchone()['count']
            
            if swarm_count == 0:
                print("  - Seeding completed Swarm Task with budget savings...")
                swarm_task_id = str(uuid.uuid4())
                
                # Completed results showing price savings
                results_json = [
                    {
                        "item_id": "item-1",
                        "name": "Laptop Pengadaan TI Sekolah",
                        "qty": 45,
                        "unit_price": 18500000,
                        "requested_price": 18500000,
                        "max_price": 15000000,
                        "region": "Purbalingga",
                        "status": "FLAGGED",
                        "manager_conclusion": "Harga melebihi standar POJK sebesar Rp 3.500.000 per unit."
                    },
                    {
                        "item_id": "item-2",
                        "name": "Printer Laser Multifungsi Dinas",
                        "qty": 12,
                        "unit_price": 3200000,
                        "requested_price": 3200000,
                        "max_price": 2500000,
                        "region": "Purbalingga",
                        "status": "FLAGGED",
                        "manager_conclusion": "Harga kemahalan Rp 700.000 per unit dibanding referensi Nemesis."
                    },
                    {
                        "item_id": "item-3",
                        "name": "Semen Portland konstruksi Sekolah",
                        "qty": 850,
                        "unit_price": 90000,
                        "requested_price": 90000,
                        "max_price": 90000,
                        "region": "Purbalingga",
                        "status": "CLEARED",
                        "manager_conclusion": "Harga wajar sesuai standar regional."
                    }
                ]
                
                results_str = psycopg2.extras.Json(results_json)
                rationale_hash = "0x" + uuid.uuid4().hex
                consensus_hash = "0x" + uuid.uuid4().hex
                
                # Insert Swarm task for past days to show history in chart
                for d in [1, 3, 5]:
                    task_id = str(uuid.uuid4())
                    task_date = end_date - timedelta(days=d)
                    cursor.execute("""
                        INSERT INTO swarm_tasks (id, document_id, status, summary, results, rationale_hash, consensus_hash, blockchain_tx, blockchain_net, blockchain_stat, created_at, updated_at)
                        VALUES (%s, %s, 'COMPLETED', 'Analisis Swarm Selesai. Ditemukan 2 markup.', %s, %s, %s, '0xbf782e36785...', 'sepolia', 'VERIFIED', %s, %s)
                    """, [task_id, document_id, results_str, rationale_hash, consensus_hash, task_date, task_date])
                    
        cursor.close()
        conn.close()
        print("\nSUCCESS: All dashboard database tables seeded successfully!")
    except Exception as e:
        print(f"Error seeding database: {e}")

if __name__ == "__main__":
    main()
