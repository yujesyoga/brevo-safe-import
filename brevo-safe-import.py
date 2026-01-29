#!/usr/bin/env python3
"""
Brevo Safe Import
Import contacts to Brevo respecting unsubscribes and blacklist
"""
import csv
import json
import os
import sys
import requests
from datetime import datetime

def get_api_key():
    """Get API key from file or environment"""
    if os.environ.get('BREVO_API_KEY'):
        return os.environ['BREVO_API_KEY']
    key_file = os.path.expanduser('~/.config/brevo/api_key')
    if os.path.exists(key_file):
        return open(key_file).read().strip()
    raise ValueError("No API key found. Set BREVO_API_KEY or create ~/.config/brevo/api_key")

HEADERS = {'api-key': get_api_key(), 'Content-Type': 'application/json'}
BASE_URL = 'https://api.brevo.com/v3'

def get_blacklisted_emails():
    """Get emails that are blacklisted or unsubscribed"""
    blacklisted = set()
    offset = 0
    
    while True:
        r = requests.get(
            f'{BASE_URL}/contacts?limit=100&offset={offset}&emailBlacklisted=true',
            headers=HEADERS
        )
        data = r.json()
        contacts = data.get('contacts', [])
        if not contacts:
            break
        for c in contacts:
            blacklisted.add(c['email'].lower())
        offset += 100
    
    return blacklisted

def import_contacts(csv_path, list_id, extra_attributes=None):
    """Import contacts from CSV respecting unsubscribes"""
    
    print(f"📂 Reading {csv_path}...")
    
    with open(csv_path, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        contacts = list(reader)
    
    print(f"📋 {len(contacts)} contacts in file")
    
    print("🔍 Checking blacklist/unsubscribes...")
    blacklisted = get_blacklisted_emails()
    print(f"🚫 {len(blacklisted)} emails in blacklist")
    
    valid = []
    skipped = []
    
    for c in contacts:
        email = c.get('email', c.get('Email', c.get('EMAIL', ''))).lower().strip()
        if not email:
            continue
        if email in blacklisted:
            skipped.append(email)
        else:
            valid.append(c)
    
    print(f"✓ {len(valid)} valid, ⏭ {len(skipped)} skipped (unsubscribed)")
    
    imported = 0
    errors = 0
    
    for c in valid:
        email = c.get('email', c.get('Email', c.get('EMAIL', ''))
        first_name = c.get('first_name', c.get('nombre', c.get('Nombre', c.get('NOMBRE', ''))))
        last_name = c.get('last_name', c.get('apellidos', c.get('Apellidos', c.get('APELLIDOS', ''))))
        
        payload = {
            'email': email,
            'listIds': [list_id],
            'updateEnabled': True,
            'attributes': {}
        }
        
        if first_name:
            payload['attributes']['FIRSTNAME'] = first_name
        if last_name:
            payload['attributes']['LASTNAME'] = last_name
        if extra_attributes:
            payload['attributes'].update(extra_attributes)
        
        r = requests.post(f'{BASE_URL}/contacts', headers=HEADERS, json=payload)
        
        if r.status_code in [200, 201, 204]:
            imported += 1
        else:
            r2 = requests.put(f'{BASE_URL}/contacts/{email}', headers=HEADERS, json={
                'listIds': [list_id],
                'attributes': payload['attributes']
            })
            if r2.status_code in [200, 204]:
                imported += 1
            else:
                errors += 1
                print(f"  ⚠️ Error with {email}: {r2.text[:100]}")
    
    print(f"\n✅ Import completed:")
    print(f"   - Imported: {imported}")
    print(f"   - Skipped (unsubscribed): {len(skipped)}")
    print(f"   - Errors: {errors}")
    
    return {
        'imported': imported,
        'skipped': len(skipped),
        'skipped_emails': skipped,
        'errors': errors
    }

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: brevo-safe-import.py <file.csv> <list_id> [--attr KEY=VALUE]...")
        print("Example: brevo-safe-import.py contacts.csv 10 --attr SOURCE=website")
        sys.exit(1)
    
    csv_path = sys.argv[1]
    list_id = int(sys.argv[2])
    
    attrs = {}
    i = 3
    while i < len(sys.argv):
        if sys.argv[i] == '--attr' and i + 1 < len(sys.argv):
            key, val = sys.argv[i + 1].split('=', 1)
            attrs[key] = val
            i += 2
        else:
            i += 1
    
    result = import_contacts(csv_path, list_id, attrs if attrs else None)
    print(json.dumps(result, indent=2))
