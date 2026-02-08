#!/usr/bin/env python3
import os

filepath = os.path.join(os.path.dirname(__file__), 'HostelManagement.py')

with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# Remove the fees line from nav_items
old_line = "            ('💰 Fees', 'fees'),\n"
if old_line in content:
    content = content.replace(old_line, "")
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Successfully removed fees from nav_items")
else:
    print("Fees line not found - may already be removed")
