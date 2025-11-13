#!/usr/bin/env python3
"""
Test script to verify DateTimeLocalField functionality
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from forms import DateTimeLocalField
from wtforms import Form

class TestForm(Form):
    start_time = DateTimeLocalField('Start Time')
    end_time = DateTimeLocalField('End Time')

def test_datetime_field():
    print("Testing DateTimeLocalField with datetime-local format...")
    
    # Simulate form data that would come from an HTML5 datetime-local input
    # This is how Flask/WTForms receives form data from a POST request
    from werkzeug.datastructures import MultiDict
    
    form_data = MultiDict([
        ('start_time', '2025-11-06T14:30'),  # HTML5 datetime-local format
        ('end_time', '2025-11-06T16:30')
    ])
    
    form = TestForm(form_data)
    
    print(f"Form data: {dict(form_data)}")
    print(f"Form validation result: {form.validate()}")
    print(f"Form errors: {form.errors}")
    
    if form.start_time.data:
        print(f"Start time parsed: {form.start_time.data}")
        print(f"Start time type: {type(form.start_time.data)}")
    
    if form.end_time.data:
        print(f"End time parsed: {form.end_time.data}")
        print(f"End time type: {type(form.end_time.data)}")

if __name__ == "__main__":
    test_datetime_field()
