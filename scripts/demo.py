"""
Demo script to test the Customer Care Service Command Center
Run this after starting the Flask backend server
"""

import requests
import json
from typing import Dict, Any

BASE_URL = "http://localhost:5000/api"

def print_response(title: str, response: requests.Response):
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Status: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except:
        print(f"Response: {response.text}")

def demo():
    print("\n" + "="*60)
    print("CUSTOMER CARE SERVICE COMMAND CENTER - DEMO")
    print("="*60)
    
    # Step 1: Register an owner and create a company
    print("\n\n[STEP 1] Registering Company Owner...")
    owner_data = {
        "companyName": "TechCorp Solutions",
        "ownerName": "John Doe",
        "email": "owner@techcorp.com",
        "password": "owner123",
        "serviceGroups": [
            {"name": "Technical Support", "description": "Hardware and software issues"},
            {"name": "Billing", "description": "Payment and subscription issues"},
            {"name": "Account Management", "description": "Account settings and access"}
        ]
    }
    response = requests.post(f"{BASE_URL}/auth/register-owner", json=owner_data)
    print_response("Owner Registration", response)
    
    if response.status_code != 201:
        print("\n❌ Owner registration failed. Please check if the server is running.")
        return
    
    company_code = response.json().get("companyCode")
    print(f"\n✅ Company created! Company Code: {company_code}")
    
    # Step 1.5: Fetch service groups to get their IDs
    print("\n\n[STEP 1.5] Fetching Service Groups...")
    tech_support_id = None
    groups_response = requests.get(f"{BASE_URL}/company/public/{company_code}/service-groups")
    if groups_response.status_code == 200:
        groups = groups_response.json()
        print(f"✅ Found {len(groups)} service group(s)")
        for group in groups:
            print(f"   - {group['name']} (ID: {group['id']})")
        # Find Technical Support group ID
        for group in groups:
            if "Technical Support" in group['name'] or "technical" in group['name'].lower():
                tech_support_id = group['id']
                break
        if not tech_support_id and groups:
            tech_support_id = groups[0]['id']  # Use first group if Technical Support not found
            print(f"⚠️  Technical Support not found, using first group (ID: {tech_support_id})")
    else:
        print("⚠️  Could not fetch service groups")
        print_response("Service Groups Fetch", groups_response)
    
    # Step 2: Login as owner
    print("\n\n[STEP 2] Logging in as Owner...")
    login_data = {
        "email": "owner@techcorp.com",
        "password": "owner123"
    }
    response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    print_response("Owner Login", response)
    
    if response.status_code != 200:
        print("\n❌ Login failed.")
        return
    
    owner_token = response.json().get("accessToken")
    headers = {"Authorization": f"Bearer {owner_token}"}
    print(f"\n✅ Logged in successfully!")
    
    # Step 3: Register an employee
    print("\n\n[STEP 3] Registering Employee...")
    if not tech_support_id:
        print("❌ No service groups available. Cannot register employee.")
        return
    
    employee_data = {
        "companyCode": company_code,
        "serviceGroupId": tech_support_id,  # Use actual Technical Support group ID
        "name": "Jane Smith",
        "email": "jane@techcorp.com",
        "password": "employee123"
    }
    response = requests.post(f"{BASE_URL}/auth/register-employee", json=employee_data)
    print_response("Employee Registration", response)
    
    if response.status_code != 201:
        print(f"\n❌ Employee registration failed: {response.json().get('message', 'Unknown error')}")
        print("   Will try to login anyway (employee might already exist)...")
    else:
        print("\n✅ Employee registered successfully!")
    
    # Step 4: Login as employee
    print("\n\n[STEP 4] Logging in as Employee...")
    employee_login = {
        "email": "jane@techcorp.com",
        "password": "employee123"
    }
    response = requests.post(f"{BASE_URL}/auth/login", json=employee_login)
    print_response("Employee Login", response)
    
    if response.status_code != 200:
        print("\n❌ Employee login failed. Using owner account for remaining steps...")
        employee_headers = headers  # Fallback to owner headers
    else:
        employee_token = response.json().get("accessToken")
        employee_headers = {"Authorization": f"Bearer {employee_token}"}
        print(f"\n✅ Employee logged in successfully!")
    
    # Step 5: Submit customer issues (classification)
    print("\n\n[STEP 5] Submitting Customer Issues for Classification...")
    
    test_issues = [
        {
            "companyCode": company_code,
            "customerName": "Alice Johnson",
            "customerContact": "alice@example.com",
            "message": "My laptop won't turn on. The screen is black and nothing happens when I press the power button.",
            "channel": "web"
        },
        {
            "companyCode": company_code,
            "customerName": "Bob Williams",
            "customerContact": "bob@example.com",
            "message": "I was charged twice for my subscription this month. Please refund the duplicate charge.",
            "channel": "web"
        },
        {
            "companyCode": company_code,
            "customerName": "Charlie Brown",
            "customerContact": "charlie@example.com",
            "message": "I forgot my password and can't access my account. How do I reset it?",
            "channel": "web"
        }
    ]
    
    for i, issue in enumerate(test_issues, 1):
        print(f"\n--- Issue {i} ---")
        response = requests.post(f"{BASE_URL}/issues/classify", json=issue)
        print_response(f"Customer Issue {i} Classification", response)
        if response.status_code == 201:
            result = response.json()
            print(f"✅ Classified to: {result.get('serviceGroup')} (Confidence: {result.get('confidence'):.2f})")
            print(f"   Source: {result.get('source')}")
            print(f"   Explanation: {result.get('explanation')}")
    
    # Step 6: View issues as employee
    print("\n\n[STEP 6] Viewing Issues as Employee...")
    response = requests.get(f"{BASE_URL}/issues", headers=employee_headers)
    print_response("Employee Issues List", response)
    
    issues = []
    if response.status_code == 200:
        issues = response.json()
        print(f"\n✅ Found {len(issues)} issue(s) assigned to this service group")
        for issue in issues:
            print(f"   - Issue #{issue['id']}: {issue['message'][:50]}...")
            print(f"     Status: {issue['status']}, Group: {issue['serviceGroup']}")
    
    # Step 7: Resolve an issue
    if issues and len(issues) > 0:
        print("\n\n[STEP 7] Resolving an Issue...")
        issue_id = issues[0]['id']
        resolve_data = {
            "resolutionNotes": "Issue resolved. Customer's laptop battery was disconnected. Reconnected and tested - working now."
        }
        response = requests.post(
            f"{BASE_URL}/issues/{issue_id}/resolve",
            json=resolve_data,
            headers=employee_headers
        )
        print_response("Issue Resolution", response)
        
        if response.status_code == 200:
            print("\n✅ Issue resolved! Customer should receive a notification email.")
    
    # Step 8: View training samples
    print("\n\n[STEP 8] Viewing Training Data...")
    response = requests.get(f"{BASE_URL}/issues/training-samples", headers=employee_headers)
    print_response("Training Samples", response)
    
    if response.status_code == 200:
        samples = response.json()
        print(f"\n✅ Found {len(samples)} training sample(s)")
        print("   (These will be used to train the ML model after reaching the minimum threshold)")
    
    print("\n\n" + "="*60)
    print("DEMO COMPLETE!")
    print("="*60)
    print(f"\nCompany Code: {company_code}")
    print("\nYou can now:")
    print("1. Log in to the frontend with owner@techcorp.com / owner123")
    print("2. Log in as employee with jane@techcorp.com / employee123")
    print("3. Submit more issues via the customer portal")
    print("4. View and resolve issues in the dashboard")
    print("\n" + "="*60)

if __name__ == "__main__":
    try:
        demo()
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to the Flask server.")
        print("   Please make sure the backend server is running:")
        print("   cd backend")
        print("   .\\env\\Scripts\\activate")
        print("   flask --app app run")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        import traceback
        traceback.print_exc()

