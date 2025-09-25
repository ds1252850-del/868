import requests
import sys
import json
from datetime import datetime

class TradingGrowAPITester:
    def __init__(self, base_url="https://market-pulse-255.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.token = None
        self.admin_token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None, use_admin=False):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        # Add authorization if needed
        if use_admin and self.admin_token:
            test_headers['Authorization'] = f'Bearer {self.admin_token}'
        elif self.token:
            test_headers['Authorization'] = f'Bearer {self.token}'
            
        if headers:
            test_headers.update(headers)

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=10)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=test_headers, timeout=10)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers, timeout=10)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    return success, response_data
                except:
                    return success, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}...")
                self.failed_tests.append({
                    "test": name,
                    "expected": expected_status,
                    "actual": response.status_code,
                    "response": response.text[:200]
                })
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.failed_tests.append({
                "test": name,
                "error": str(e)
            })
            return False, {}

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test("Root API Endpoint", "GET", "", 200)

    def test_user_login(self):
        """Test user login with demo credentials"""
        success, response = self.run_test(
            "User Login",
            "POST",
            "auth/login",
            200,
            data={"email": "demo@tradinggrow.com", "password": "password123"}
        )
        if success and 'access_token' in response:
            self.token = response['access_token']
            print(f"   User token obtained: {self.token[:20]}...")
            return True
        return False

    def test_admin_login(self):
        """Test admin login"""
        success, response = self.run_test(
            "Admin Login",
            "POST", 
            "auth/login",
            200,
            data={"email": "admin@tradinggrow.com", "password": "admin123"}
        )
        if success and 'access_token' in response:
            self.admin_token = response['access_token']
            print(f"   Admin token obtained: {self.admin_token[:20]}...")
            return True
        return False

    def test_invalid_login(self):
        """Test login with invalid credentials"""
        return self.run_test(
            "Invalid Login",
            "POST",
            "auth/login", 
            401,
            data={"email": "invalid@test.com", "password": "wrongpassword"}
        )

    def test_user_registration(self):
        """Test user registration"""
        timestamp = datetime.now().strftime("%H%M%S")
        return self.run_test(
            "User Registration",
            "POST",
            "auth/register",
            200,
            data={
                "email": f"testuser{timestamp}@test.com",
                "password": "testpass123",
                "first_name": "Test",
                "last_name": "User"
            }
        )

    def test_social_login_google(self):
        """Test Google social login"""
        return self.run_test(
            "Google Social Login",
            "POST",
            "auth/social-login",
            200,
            data={
                "provider": "google",
                "token": "mock-google-token",
                "email": "demo@google.com",
                "first_name": "Demo",
                "last_name": "User"
            }
        )

    def test_social_login_microsoft(self):
        """Test Microsoft social login"""
        return self.run_test(
            "Microsoft Social Login",
            "POST",
            "auth/social-login",
            200,
            data={
                "provider": "microsoft",
                "token": "mock-microsoft-token",
                "email": "demo@microsoft.com",
                "first_name": "Demo",
                "last_name": "User"
            }
        )

    def test_social_login_apple(self):
        """Test Apple social login"""
        return self.run_test(
            "Apple Social Login",
            "POST",
            "auth/social-login",
            200,
            data={
                "provider": "apple",
                "token": "mock-apple-token",
                "email": "demo@apple.com",
                "first_name": "Demo",
                "last_name": "User"
            }
        )

    def test_get_current_user(self):
        """Test getting current user info"""
        if not self.token:
            print("❌ Skipping - No user token available")
            return False
        return self.run_test("Get Current User", "GET", "auth/me", 200)

    def test_user_dashboard_stats(self):
        """Test user dashboard stats"""
        if not self.token:
            print("❌ Skipping - No user token available")
            return False
        return self.run_test("User Dashboard Stats", "GET", "dashboard/stats", 200)

    def test_admin_dashboard_stats(self):
        """Test admin dashboard stats"""
        if not self.admin_token:
            print("❌ Skipping - No admin token available")
            return False
        return self.run_test("Admin Dashboard Stats", "GET", "dashboard/stats", 200, use_admin=True)

    def test_logout(self):
        """Test logout endpoint"""
        return self.run_test("Logout", "POST", "auth/logout", 200)

    def test_unauthorized_access(self):
        """Test accessing protected endpoint without token"""
        return self.run_test(
            "Unauthorized Access",
            "GET",
            "dashboard/stats",
            401,
            headers={'Authorization': 'Bearer invalid-token'}
        )

def main():
    print("🚀 Starting TradingGrow API Testing...")
    print("=" * 50)
    
    tester = TradingGrowAPITester()
    
    # Test sequence
    test_results = []
    
    # Basic API tests
    test_results.append(tester.test_root_endpoint())
    
    # Authentication tests
    test_results.append(tester.test_user_login())
    test_results.append(tester.test_admin_login())
    test_results.append(tester.test_invalid_login())
    test_results.append(tester.test_user_registration())
    
    # Social login tests
    test_results.append(tester.test_social_login_google())
    test_results.append(tester.test_social_login_microsoft())
    test_results.append(tester.test_social_login_apple())
    
    # Protected endpoint tests
    test_results.append(tester.test_get_current_user())
    test_results.append(tester.test_user_dashboard_stats())
    test_results.append(tester.test_admin_dashboard_stats())
    test_results.append(tester.test_logout())
    
    # Security tests
    test_results.append(tester.test_unauthorized_access())
    
    # Print results
    print("\n" + "=" * 50)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 50)
    print(f"Tests Run: {tester.tests_run}")
    print(f"Tests Passed: {tester.tests_passed}")
    print(f"Tests Failed: {tester.tests_run - tester.tests_passed}")
    print(f"Success Rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    if tester.failed_tests:
        print("\n❌ FAILED TESTS:")
        for failure in tester.failed_tests:
            print(f"  - {failure.get('test', 'Unknown')}: {failure.get('error', failure.get('response', 'Unknown error'))}")
    
    return 0 if tester.tests_passed == tester.tests_run else 1

if __name__ == "__main__":
    sys.exit(main())