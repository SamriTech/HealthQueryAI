import requests
import json

base_url = "http://127.0.0.1:8000"

def test_chat(prompt, session_id):
    res = requests.post(f"{base_url}/api/chat", json={"prompt": prompt, "session_id": session_id})
    try:
        data = res.json()
        print(f"[{prompt}] -> Chart: {data['suggested_chart']}, Table: {data.get('target_table')}")
        print(f"   Context: {data.get('extracted_entities')}")
        print(f"   Rows Output: {data.get('count')}")
    except Exception as e:
        print(f"Error querying {prompt}: {res.text}")

def test_reset(session_id):
    res = requests.post(f"{base_url}/api/reset", json={"session_id": session_id})
    print("Reset response:", res.json())

if __name__ == "__main__":
    sid = "test_session_1"
    print("--- Session 1 ---")
    test_chat("Show malaria trend from 2015 to 2020", sid)
    test_chat("What about in Oromia?", sid) # Should inherit malaria and 2015-2020
    
    print("\n--- Resetting ---")
    test_reset(sid)
    
    print("\n--- Session 1 After Reset ---")
    test_chat("Compare diabetes and HIV in Amhara and Tigray for 2022", sid)
    test_chat("Show vaccination coverage", sid)
    
    print("\n--- Demographic test ---")
    test_chat("Show population breakdown in 2022", sid)
