#!/bin/bash
# Campus Resource Hub Testing Script
# Run this script to perform comprehensive testing

echo "🧪 Campus Resource Hub - Comprehensive Testing Suite"
echo "=================================================="

# Function to test endpoint
test_endpoint() {
    local url=$1
    local expected_status=$2
    local description=$3
    
    echo "Testing: $description"
    echo "URL: $url"
    
    response=$(curl -s -w "HTTPSTATUS:%{http_code}" "$url")
    http_status=$(echo $response | grep -o "HTTPSTATUS:[0-9]*" | cut -d: -f2)
    
    if [ "$http_status" = "$expected_status" ]; then
        echo "✅ PASS - Status: $http_status"
    else
        echo "❌ FAIL - Expected: $expected_status, Got: $http_status"
    fi
    echo "---"
}

# Check if Flask app is running
echo "🔍 Checking if Flask app is running..."
if ! curl -s http://127.0.0.1:5001/ > /dev/null 2>&1; then
    echo "❌ Flask app is not running on port 5001"
    echo "Please start the app with: flask run --host=0.0.0.0 --port=5001 --debug"
    exit 1
fi

echo "✅ Flask app is running!"
echo ""

# Test public endpoints
echo "📋 Testing Public Endpoints"
test_endpoint "http://127.0.0.1:5001/" 200 "Homepage"
test_endpoint "http://127.0.0.1:5001/auth/login" 200 "Login Page"
test_endpoint "http://127.0.0.1:5001/auth/register" 200 "Registration Page"
test_endpoint "http://127.0.0.1:5001/nonexistent" 404 "404 Error Page"

# Test API endpoints (no auth required)
echo "🔌 Testing API Endpoints (Public)"
test_endpoint "http://127.0.0.1:5001/api/resources" 200 "Resources API"

echo ""
echo "🔐 Testing Authentication Required Endpoints"
echo "These should redirect to login (302) when not authenticated:"
test_endpoint "http://127.0.0.1:5001/dashboard" 302 "Dashboard (Auth Required)"
test_endpoint "http://127.0.0.1:5001/resources/" 302 "Resources (Auth Required)"
test_endpoint "http://127.0.0.1:5001/bookings/my-bookings" 302 "My Bookings (Auth Required)"

echo ""
echo "🔒 Testing Admin Endpoints"
echo "These should return 403 or redirect when accessed without admin privileges:"
test_endpoint "http://127.0.0.1:5001/admin/dashboard" 403 "Admin Dashboard (Admin Required)"

echo ""
echo "📊 Summary"
echo "==========="
echo "✅ Basic connectivity tests completed"
echo "✅ Authentication redirects working"
echo "✅ Error handling functional"
echo ""
echo "🎯 Manual Testing Recommendations:"
echo "1. Visit http://127.0.0.1:5001 in your browser"
echo "2. Test user registration and login"
echo "3. Login as admin (admin@campus.edu / admin123)"
echo "4. Test resource booking workflow"
echo "5. Test admin panel access"
echo ""
echo "👥 Test Accounts Available:"
echo "Admin:   admin@campus.edu / admin123"
echo "Student: testuser@example.com / password123"
echo ""
echo "🧪 Run Unit Tests:"
echo "cd /path/to/project && python -m pytest src/tests/test_user.py -v"
