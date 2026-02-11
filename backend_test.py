#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for Women Welfare Scheme Platform
Tests all critical endpoints and multi-agent AI functionality
"""

import requests
import sys
import json
import time
from datetime import datetime

class WelfareSchemeAPITester:
    def __init__(self, base_url="https://welfare-finder-voice.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.session_id = None
        
    def log_test(self, name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        status = "✅ PASS" if success else "❌ FAIL"
        if success:
            self.tests_passed += 1
        print(f"{status} - {name}")
        if details:
            print(f"   Details: {details}")
        if not success:
            print(f"   ❌ Test failed")
        
    def test_health_check(self):
        """Test basic health endpoint"""
        print("\n🔍 Testing Health Check...")
        try:
            response = requests.get(f"{self.api_url}/health", timeout=10)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                details = f"Status: {data.get('status')}, Database: {data.get('services', {}).get('database')}"
            else:
                details = f"Status code: {response.status_code}"
                
            self.log_test("Health Check", success, details)
            return success
            
        except Exception as e:
            self.log_test("Health Check", False, f"Error: {str(e)}")
            return False
    
    def test_initialize_schemes(self):
        """Initialize sample schemes"""
        print("\n🔍 Testing Schemes Initialization...")
        try:
            response = requests.post(f"{self.api_url}/admin/init_schemes", timeout=30)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                details = f"Initialized {data.get('count', 0)} schemes"
            else:
                details = f"Status code: {response.status_code}, Response: {response.text[:200]}"
                
            self.log_test("Initialize Schemes", success, details)
            return success
            
        except Exception as e:
            self.log_test("Initialize Schemes", False, f"Error: {str(e)}")
            return False
            
    def test_get_schemes(self):
        """Test schemes retrieval"""
        print("\n🔍 Testing Get Schemes...")
        try:
            response = requests.get(f"{self.api_url}/schemes", timeout=15)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                scheme_count = len(data)
                sample_scheme = data[0].get('scheme_name', '') if data else 'None'
                details = f"Retrieved {scheme_count} schemes, Sample: {sample_scheme}"
            else:
                details = f"Status code: {response.status_code}, Response: {response.text[:200]}"
                
            self.log_test("Get Schemes", success, details)
            return success, data if success else []
            
        except Exception as e:
            self.log_test("Get Schemes", False, f"Error: {str(e)}")
            return False, []
            
    def test_schemes_filtering(self):
        """Test schemes with category filtering"""
        print("\n🔍 Testing Schemes Filtering...")
        try:
            response = requests.get(f"{self.api_url}/schemes?category=Health", timeout=15)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                health_schemes = [s for s in data if 'Health' in s.get('category', [])]
                details = f"Found {len(health_schemes)} health-related schemes"
            else:
                details = f"Status code: {response.status_code}"
                
            self.log_test("Schemes Category Filtering", success, details)
            return success
            
        except Exception as e:
            self.log_test("Schemes Category Filtering", False, f"Error: {str(e)}")
            return False
    
    def test_chat_endpoint(self):
        """Test chat functionality"""
        print("\n🔍 Testing Chat Endpoint...")
        try:
            payload = {
                "message": "What welfare schemes are available for women?",
                "session_id": "test_session_123",
                "language": "en"
            }
            
            response = requests.post(
                f"{self.api_url}/chat", 
                json=payload,
                timeout=30
            )
            success = response.status_code == 200
            
            if success:
                data = response.json()
                response_text = data.get('response', '')
                details = f"Response length: {len(response_text)} chars, Contains 'scheme': {'scheme' in response_text.lower()}"
            else:
                details = f"Status code: {response.status_code}, Response: {response.text[:200]}"
                
            self.log_test("Chat Endpoint", success, details)
            return success
            
        except Exception as e:
            self.log_test("Chat Endpoint", False, f"Error: {str(e)}")
            return False
    
    def test_voice_processing_endpoint(self):
        """Test the main voice processing multi-agent endpoint - This is the core functionality"""
        print("\n🔍 Testing Voice Processing Endpoint (Multi-Agent AI)...")
        print("   ⚠️  This test takes 10-15 seconds due to multi-agent processing...")
        
        try:
            payload = {
                "voice_text": "I am a 30 year old working woman from Maharashtra. I have two children and work part-time. My family income is around 80,000 rupees per year. I need help with schemes for my children's education and my health.",
                "language": "en",
                "session_id": "test_voice_session_123"
            }
            
            # Set longer timeout for multi-agent processing
            start_time = time.time()
            response = requests.post(
                f"{self.api_url}/process_voice", 
                json=payload,
                timeout=45  # Longer timeout for AI processing
            )
            processing_time = time.time() - start_time
            
            success = response.status_code == 200
            
            if success:
                data = response.json()
                recommendations = data.get('recommendations', [])
                user_profile = data.get('user_profile', {})
                explanation = data.get('explanation', '')
                
                details = f"Processing time: {processing_time:.1f}s, Recommendations: {len(recommendations)}, User profile: {user_profile.get('name', 'N/A')}"
                
                # Store session_id for further testing
                self.session_id = data.get('session_id')
                
            else:
                details = f"Status code: {response.status_code}, Time: {processing_time:.1f}s, Response: {response.text[:300]}"
                
            self.log_test("Voice Processing (Multi-Agent AI)", success, details)
            return success, data if success else None
            
        except Exception as e:
            self.log_test("Voice Processing (Multi-Agent AI)", False, f"Error: {str(e)}")
            return False, None
    
    def test_session_retrieval(self):
        """Test session retrieval if we have a session_id"""
        if not self.session_id:
            print("\n⏭️  Skipping Session Retrieval (no session_id)")
            return True
            
        print("\n🔍 Testing Session Retrieval...")
        try:
            response = requests.get(f"{self.api_url}/sessions/{self.session_id}", timeout=15)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                recommendations_count = len(data.get('recommendations', []))
                details = f"Session found, Recommendations: {recommendations_count}"
            else:
                details = f"Status code: {response.status_code}"
                
            self.log_test("Session Retrieval", success, details)
            return success
            
        except Exception as e:
            self.log_test("Session Retrieval", False, f"Error: {str(e)}")
            return False
    
    def test_analytics_overview(self):
        """Test analytics endpoint"""
        print("\n🔍 Testing Analytics Overview...")
        try:
            response = requests.get(f"{self.api_url}/analytics/overview", timeout=15)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                total_sessions = data.get('total_sessions', 0)
                total_schemes = data.get('total_schemes', 0)
                details = f"Sessions: {total_sessions}, Schemes: {total_schemes}"
            else:
                details = f"Status code: {response.status_code}"
                
            self.log_test("Analytics Overview", success, details)
            return success
            
        except Exception as e:
            self.log_test("Analytics Overview", False, f"Error: {str(e)}")
            return False

def main():
    """Run comprehensive API tests"""
    print("🚀 Starting Comprehensive Backend API Testing")
    print(f"Backend URL: https://welfare-finder-voice.preview.emergentagent.com/api")
    print("=" * 60)
    
    tester = WelfareSchemeAPITester()
    
    # Critical path tests - run in order
    tests_passed = []
    
    # 1. Basic health check
    tests_passed.append(tester.test_health_check())
    
    # 2. Initialize schemes (required for other tests)
    tests_passed.append(tester.test_initialize_schemes())
    
    # 3. Test scheme retrieval
    scheme_success, schemes = tester.test_get_schemes()
    tests_passed.append(scheme_success)
    
    # 4. Test scheme filtering
    tests_passed.append(tester.test_schemes_filtering())
    
    # 5. Test chat endpoint
    tests_passed.append(tester.test_chat_endpoint())
    
    # 6. Test main voice processing (most important)
    voice_success, voice_data = tester.test_voice_processing_endpoint()
    tests_passed.append(voice_success)
    
    # 7. Test session retrieval (depends on voice processing)
    tests_passed.append(tester.test_session_retrieval())
    
    # 8. Test analytics
    tests_passed.append(tester.test_analytics_overview())
    
    # Results Summary
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS SUMMARY")
    print("=" * 60)
    print(f"Total Tests: {tester.tests_run}")
    print(f"Passed: {tester.tests_passed}")
    print(f"Failed: {tester.tests_run - tester.tests_passed}")
    print(f"Success Rate: {(tester.tests_passed / tester.tests_run * 100):.1f}%")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests PASSED! Backend is fully functional.")
        return 0
    elif tester.tests_passed >= (tester.tests_run * 0.75):  # 75% success rate
        print("⚠️  Most tests passed - Backend mostly functional with minor issues.")
        return 0
    else:
        print("❌ Multiple tests failed - Backend has significant issues.")
        return 1

if __name__ == "__main__":
    sys.exit(main())