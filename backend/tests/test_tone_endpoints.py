"""
Test script for Tone Detection API Endpoints
Tests all tone detection functionality including authentication
"""
import requests
import json
from typing import Dict, Any

BASE_URL = "http://localhost:8000/api/v1"

class ToneDetectionTester:
    def __init__(self):
        self.token = None
        self.user_email = "tone_test@example.com"
        self.user_password = "ToneTest123!"
        
    def print_response(self, title: str, response: requests.Response):
        """Pretty print API response"""
        print(f"\n{'='*60}")
        print(f"TEST: {title}")
        print(f"{'='*60}")
        print(f"Status Code: {response.status_code}")
        print(f"Response Time: {response.elapsed.total_seconds():.2f}s")
        
        try:
            data = response.json()
            print(f"Response:\n{json.dumps(data, indent=2, ensure_ascii=False)}")
        except:
            print(f"Response Text: {response.text[:500]}")
        
        if response.status_code >= 400:
            print(f"❌ FAILED")
        else:
            print(f"✅ PASSED")
        print(f"{'='*60}\n")
        
        return response.status_code < 400
    
    def test_register(self) -> bool:
        """Test user registration"""
        response = requests.post(
            f"{BASE_URL}/auth/register",
            json={
                "email": self.user_email,
                "password": self.user_password,
                "native_language": "en",
                "target_languages": ["zh-CN", "th-TH", "vi-VN"]
            }
        )
        
        # User might already exist, that's ok
        if response.status_code == 400 and "already" in response.text.lower():
            print("\n" + "="*60)
            print("TEST: Register User")
            print("="*60)
            print("✅ User already exists, proceeding to login...")
            print("="*60 + "\n")
            return True
            
        return self.print_response("Register User", response)
    
    def test_login(self) -> bool:
        """Test user login and get auth token"""
        response = requests.post(
            f"{BASE_URL}/auth/login",
            data={
                "username": self.user_email,
                "password": self.user_password
            }
        )
        
        success = self.print_response("Login User", response)
        
        if success:
            data = response.json()
            self.token = data.get("access_token")
            print(f"✅ Token acquired: {self.token[:20]}...")
            
        return success
    
    def get_headers(self) -> Dict[str, str]:
        """Get headers with auth token"""
        return {"Authorization": f"Bearer {self.token}"}
    
    def test_supported_languages(self) -> bool:
        """Test getting list of supported tonal languages"""
        response = requests.get(
            f"{BASE_URL}/tone/supported-languages",
            headers=self.get_headers()
        )
        
        success = self.print_response("Get Supported Tonal Languages", response)
        
        if success:
            data = response.json()
            lexical = len(data.get("lexical_tonal_languages", []))
            pitch = len(data.get("pitch_accent_languages", []))
            print(f"📊 Found {lexical} lexical tonal languages")
            print(f"📊 Found {pitch} pitch accent languages")
            
        return success
    
    def test_tone_system_info(self, language: str = "zh-CN") -> bool:
        """Test getting detailed tone system information"""
        response = requests.get(
            f"{BASE_URL}/tone/system-info/{language}",
            headers=self.get_headers()
        )
        
        return self.print_response(f"Get Tone System Info ({language})", response)
    
    def test_languages_with_sandhi(self) -> bool:
        """Test getting languages with tone sandhi"""
        response = requests.get(
            f"{BASE_URL}/tone/languages-with-sandhi",
            headers=self.get_headers()
        )
        
        success = self.print_response("Get Languages with Tone Sandhi", response)
        
        if success:
            data = response.json()
            count = len(data.get("languages", []))
            print(f"📊 Found {count} languages with tone sandhi")
            
        return success
    
    def test_tone_detection_without_audio(self) -> bool:
        """Test tone detection endpoint (will fail gracefully without audio)"""
        # This will test the endpoint structure but fail due to missing audio
        response = requests.post(
            f"{BASE_URL}/tone/detect",
            headers=self.get_headers(),
            data={
                "language": "zh-CN",
                "reference_text": "你好",
                "expected_tones": "214,214"
            }
        )
        
        # We expect this to fail with 422 (validation error) due to missing audio
        success = self.print_response("Detect Tones (without audio file)", response)
        
        if response.status_code == 422:
            print("✅ Endpoint correctly validates required audio_file parameter")
            return True
        elif response.status_code == 400:
            print("✅ Endpoint correctly handles missing audio file")
            return True
            
        return success
    
    def test_multiple_languages(self) -> bool:
        """Test tone system info for multiple languages"""
        languages = [
            ("zh-CN", "Mandarin Chinese"),
            ("zh-HK", "Cantonese"),
            ("th-TH", "Thai"),
            ("vi-VN", "Vietnamese"),
            ("sv-SE", "Swedish (pitch accent)"),
            ("yo-NG", "Yoruba")
        ]
        
        print(f"\n{'='*60}")
        print("MULTI-LANGUAGE TEST")
        print(f"{'='*60}")
        
        results = []
        for lang_code, lang_name in languages:
            print(f"\nTesting {lang_name} ({lang_code})...")
            response = requests.get(
                f"{BASE_URL}/tone/system-info/{lang_code}",
                headers=self.get_headers()
            )
            
            if response.status_code == 200:
                data = response.json()
                tone_type = data.get("type", "unknown")
                num_tones = data.get("complexity", {}).get("number_of_tones", "N/A")
                print(f"  ✅ Type: {tone_type}, Tones: {num_tones}")
                results.append(True)
            else:
                print(f"  ❌ Failed: {response.status_code}")
                results.append(False)
        
        success_rate = sum(results) / len(results) * 100
        print(f"\n📊 Success Rate: {success_rate:.1f}% ({sum(results)}/{len(results)})")
        
        return all(results)
    
    def run_all_tests(self):
        """Run complete test suite"""
        print("\n" + "="*60)
        print("🧪 TONE DETECTION API TEST SUITE")
        print("="*60)
        
        tests = [
            ("Authentication - Register", self.test_register),
            ("Authentication - Login", self.test_login),
            ("Get Supported Languages", self.test_supported_languages),
            ("Get Tone System Info (Mandarin)", lambda: self.test_tone_system_info("zh-CN")),
            ("Get Tone System Info (Thai)", lambda: self.test_tone_system_info("th-TH")),
            ("Get Languages with Sandhi", self.test_languages_with_sandhi),
            ("Tone Detection Endpoint Validation", self.test_tone_detection_without_audio),
            ("Multi-Language Support", self.test_multiple_languages),
        ]
        
        results = []
        
        for test_name, test_func in tests:
            try:
                if not self.token and test_name not in ["Authentication - Register", "Authentication - Login"]:
                    print(f"\n⚠️ Skipping {test_name} - No auth token")
                    results.append(False)
                    continue
                    
                result = test_func()
                results.append(result)
            except Exception as e:
                print(f"\n❌ ERROR in {test_name}: {str(e)}")
                results.append(False)
        
        # Summary
        print("\n" + "="*60)
        print("📊 TEST SUMMARY")
        print("="*60)
        
        passed = sum(results)
        total = len(results)
        success_rate = (passed / total * 100) if total > 0 else 0
        
        for i, (test_name, _) in enumerate(tests):
            status = "✅ PASSED" if results[i] else "❌ FAILED"
            print(f"{status} - {test_name}")
        
        print(f"\n{'='*60}")
        print(f"Total: {passed}/{total} tests passed ({success_rate:.1f}%)")
        print(f"{'='*60}\n")
        
        return success_rate == 100.0

if __name__ == "__main__":
    print("Starting Tone Detection API Tests...")
    print("Backend URL:", BASE_URL)
    
    tester = ToneDetectionTester()
    
    try:
        success = tester.run_all_tests()
        
        if success:
            print("🎉 ALL TESTS PASSED!")
            exit(0)
        else:
            print("⚠️ SOME TESTS FAILED")
            exit(1)
            
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to backend at", BASE_URL)
        print("Make sure the backend is running: docker-compose up -d")
        exit(1)
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        exit(1)
