#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from database import get_db_connection

def view_all_cases():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM fraud_cases')
    cases = cursor.fetchall()
    conn.close()
    
    if not cases:
        print("No fraud cases found in database.")
        return
    
    print("\n" + "="*80)
    print("FRAUD CASES DATABASE")
    print("="*80 + "\n")
    
    for case in cases:
        print(f"Case ID: {case['id']}")
        print(f"Username: {case['username']}")
        print(f"Card Ending: {case['card_ending']}")
        print(f"Transaction: {case['transaction_name']} - {case['transaction_amount']}")
        print(f"Time: {case['transaction_time']}")
        print(f"Location: {case['transaction_location']}")
        print(f"Source: {case['transaction_source']}")
        print(f"Status: {case['status']}")
        print(f"Outcome Note: {case['outcome_note']}")
        print("-" * 80 + "\n")

if __name__ == "__main__":
    view_all_cases()
