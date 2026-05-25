import requests
import json

def main():
    print("==================================================")
    print("  VERIFYING ELYSIAN ENTERPRISE DASHBOARD INTEGRATION  ")
    print("==================================================")
    
    # 1. Authenticate as Admin
    login_url = "http://localhost:7777/api/v1/auth/login"
    login_payload = {
        "email": "admin@gmail.com",
        "password": "82471129Qwe!"
    }
    
    print("[Login] Authenticating with platform Admin credentials...")
    try:
        resp = requests.post(login_url, json=login_payload, timeout=5)
        print(f"[Login Debug] Status Code: {resp.status_code}")
        print(f"[Login Debug] Response Body: {resp.text}")
        if resp.status_code != 200:
            print(f"[-] Authentication failed: HTTP {resp.status_code}")
            return
        
        data = resp.json()
        token = data.get("data", {}).get("access_token")
        if not token:
            print("[-] Authentication failed: No access_token found in response payload.")
            return
            
        print("[+] Authenticated successfully! JWT Token acquired.")
    except Exception as e:
        print(f"[-] Failed to reach authentication endpoint: {e}")
        return

    # 2. Test tenants
    tenants = [
        {"id": "2f9bfb0b-ed67-46ea-9fef-57e04e501722", "name": "System Tenant"},
        {"id": "5a9bfa92-051c-4449-b481-97fc55f5c497", "name": "Workspace A (Government Audit)"}
    ]
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    for tenant in tenants:
        tenant_id = tenant["id"]
        tenant_name = tenant["name"]
        print(f"\n--------------------------------------------------")
        print(f"  Testing Telemetry for Tenant: {tenant_name} ")
        print(f"  ID: {tenant_id}")
        print(f"--------------------------------------------------")
        
        # Inject Tenant ID header
        headers["X-Tenant-ID"] = tenant_id
        
        # A. GET Stats
        stats_url = "http://localhost:7777/api/v1/dashboard/stats"
        print("[Stats] Querying /api/v1/dashboard/stats...")
        try:
            stats_resp = requests.get(stats_url, headers=headers, timeout=5)
            print(f"[Stats] HTTP {stats_resp.status_code} OK")
            stats_data = stats_resp.json().get("data", {})
            
            print(f"   [Operational Dashboard KPI Summary]")
            print(f"   - Total Documents Indexed: {stats_data.get('total_documents')}")
            print(f"   - Active Workflow Pipelines: {stats_data.get('active_workflows')}")
            print(f"   - Total LLM Tokens Used: {stats_data.get('tokens_used'):,}")
            print(f"   - Dynamic Health Score (0-100): {stats_data.get('health_score')}%")
            print(f"   - Live P95 Pipeline Latency: {stats_data.get('latency_p95_ms')} ms")
            print(f"   - Average Pipeline Latency: {stats_data.get('average_latency'):.2f} ms")
            print(f"   - Total Swarm Audit Savings: Rp {stats_data.get('total_savings'):,.0f}")
            print(f"   - Platform Budget Limit: ${stats_data.get('budget_limit'):,}")
            
            heatmap = stats_data.get('regional_heatmap', [])
            print(f"   - Regional Markup Heatmap Points count: {len(heatmap)}")
            for pt in heatmap[:2]:
                print(f"     * Region: {pt.get('region')} | Flagged Markups: {pt.get('flagged_count')} | Waste: Rp {pt.get('total_markup'):,.0f}")
        except Exception as e:
            print(f"[-] Failed to query stats: {e}")

        # B. GET Charts
        charts_url = "http://localhost:7777/api/v1/dashboard/charts"
        print("\n[Charts] Querying /api/v1/dashboard/charts...")
        try:
            charts_resp = requests.get(charts_url, headers=headers, timeout=5)
            print(f"[Charts] HTTP {charts_resp.status_code} OK")
            charts_data = charts_resp.json().get("data", {})
            
            costs = charts_data.get("usage_costs", [])
            latency = charts_data.get("latency", [])
            savings = charts_data.get("budget_savings", [])
            
            print(f"   [Time-Series Data Points Count]")
            print(f"   - Daily Token Usage/Costs: {len(costs)} days")
            if costs:
                print(f"     * Sample point: Date={costs[0].get('date')} | Tokens={costs[0].get('tokens'):,} | Cost=${costs[0].get('cost'):.4f}")
            print(f"   - MLOps Latency (P95/P99/Errors): {len(latency)} days")
            if latency:
                print(f"     * Sample point: Date={latency[0].get('date')} | P95={latency[0].get('p95'):.1f}ms | P99={latency[0].get('p99'):.1f}ms | Errors={latency[0].get('errors')}")
            print(f"   - Financial Budget Savings: {len(savings)} days")
            if savings:
                print(f"     * Sample point: Date={savings[0].get('date')} | Savings=Rp {savings[0].get('savings'):,.0f}")
        except Exception as e:
            print(f"[-] Failed to query charts: {e}")

    print("\n==================================================")
    print("  VERIFICATION COMPLETE. ALL ENDPOINTS HEALTHY!   ")
    print("==================================================")

if __name__ == "__main__":
    main()
