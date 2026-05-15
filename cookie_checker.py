#!/usr/bin/env python3
"""
Cookie Checker - Multi-platform cookie validator
"""

import requests
import json
import re
from datetime import datetime
from colorama import init, Fore, Style

init(autoreset=True)

class CookieChecker:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
    
    def parse_cookie_string(self, cookie_str):
        """Parse cookie string into dict"""
        cookies = {}
        for item in cookie_str.split(';'):
            item = item.strip()
            if '=' in item:
                key, value = item.split('=', 1)
                cookies[key] = value
        return cookies
    
    def check_google(self, cookies):
        """Check Google/YouTube cookie"""
        try:
            # Try YouTube first
            resp = self.session.get('https://www.youtube.com/', cookies=cookies, timeout=10)
            if 'www.youtube.com' in resp.url and 'consent' not in resp.url:
                # Check for logged-in indicators
                if 'ytm-account-settings' in resp.text or 'account-name' in resp.text:
                    return {
                        'valid': True,
                        'platform': 'Google/YouTube',
                        'username': self._extract_username(resp.text),
                        'response_code': resp.status_code
                    }
            
            # Try Google account
            resp = self.session.get('https://myaccount.google.com/', cookies=cookies, timeout=10)
            if resp.status_code == 200 and 'My Account' in resp.text:
                return {
                    'valid': True,
                    'platform': 'Google',
                    'username': self._extract_google_username(resp.text),
                    'response_code': resp.status_code
                }
            
            return {'valid': False, 'platform': 'Google', 'error': 'Not logged in'}
        except Exception as e:
            return {'valid': False, 'platform': 'Google', 'error': str(e)}
    
    def check_facebook(self, cookies):
        """Check Facebook cookie"""
        try:
            resp = self.session.get('https://www.facebook.com/me', cookies=cookies, timeout=10)
            if resp.status_code == 200 and ('fb://profile' in resp.text or 'user.php' in resp.text):
                return {
                    'valid': True,
                    'platform': 'Facebook',
                    'username': self._extract_fb_username(resp.text),
                    'response_code': resp.status_code
                }
            return {'valid': False, 'platform': 'Facebook', 'error': 'Not logged in'}
        except Exception as e:
            return {'valid': False, 'platform': 'Facebook', 'error': str(e)}
    
    def check_instagram(self, cookies):
        """Check Instagram cookie"""
        try:
            resp = self.session.get('https://www.instagram.com/accounts/edit/', cookies=cookies, timeout=10)
            if resp.status_code == 200 and 'profile_pic_url' in resp.text:
                return {
                    'valid': True,
                    'platform': 'Instagram',
                    'username': self._extract_ig_username(resp.text),
                    'response_code': resp.status_code
                }
            return {'valid': False, 'platform': 'Instagram', 'error': 'Not logged in'}
        except Exception as e:
            return {'valid': False, 'platform': 'Instagram', 'error': str(e)}
    
    def check_twitter(self, cookies):
        """Check Twitter/X cookie"""
        try:
            resp = self.session.get('https://twitter.com/home', cookies=cookies, timeout=10)
            if resp.status_code == 200 and 'data-testid="SideNav_AccountSwitcher_Button"' in resp.text:
                return {
                    'valid': True,
                    'platform': 'Twitter/X',
                    'username': self._extract_twitter_username(resp.text),
                    'response_code': resp.status_code
                }
            return {'valid': False, 'platform': 'Twitter/X', 'error': 'Not logged in'}
        except Exception as e:
            return {'valid': False, 'platform': 'Twitter/X', 'error': str(e)}
    
    def check_tiktok(self, cookies):
        """Check TikTok cookie"""
        try:
            resp = self.session.get('https://www.tiktok.com/', cookies=cookies, timeout=10)
            if resp.status_code == 200 and 'uniqueId' in resp.text:
                return {
                    'valid': True,
                    'platform': 'TikTok',
                    'username': self._extract_tiktok_username(resp.text),
                    'response_code': resp.status_code
                }
            return {'valid': False, 'platform': 'TikTok', 'error': 'Not logged in'}
        except Exception as e:
            return {'valid': False, 'platform': 'TikTok', 'error': str(e)}
    
    def _extract_username(self, html):
        """Extract username from HTML"""
        patterns = [
            r'"username"\s*:\s*"([^"]+)"',
            r'"user"\s*:\s*"([^"]+)"',
            r'@([A-Za-z0-9_]+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, html)
            if match:
                return match.group(1)
        return 'Unknown'
    
    def _extract_google_username(self, html):
        match = re.search(r'"email"\s*:\s*"([^"]+)"', html)
        return match.group(1) if match else 'Unknown'
    
    def _extract_fb_username(self, html):
        match = re.search(r'"USER_ID"\s*:\s*"([^"]+)"', html)
        return match.group(1) if match else 'Unknown'
    
    def _extract_ig_username(self, html):
        match = re.search(r'"username"\s*:\s*"([^"]+)"', html)
        return match.group(1) if match else 'Unknown'
    
    def _extract_twitter_username(self, html):
        match = re.search(r'"screen_name"\s*:\s*"([^"]+)"', html)
        return match.group(1) if match else 'Unknown'
    
    def _extract_tiktok_username(self, html):
        match = re.search(r'"uniqueId"\s*:\s*"([^"]+)"', html)
        return match.group(1) if match else 'Unknown'
    
    def check_all(self, cookie_str):
        """Check cookie across all platforms"""
        cookies = self.parse_cookie_string(cookie_str)
        if not cookies:
            return {'error': 'No valid cookies found in string'}
        
        results = []
        platforms = [
            ('Google', self.check_google),
            ('Facebook', self.check_facebook),
            ('Instagram', self.check_instagram),
            ('Twitter/X', self.check_twitter),
            ('TikTok', self.check_tiktok),
        ]
        
        for name, checker in platforms:
            result = checker(cookies)
            results.append(result)
            
        return {
            'cookie_count': len(cookies),
            'platforms_tested': len(platforms),
            'results': results,
            'timestamp': datetime.now().isoformat()
        }

def main():
    print(Fore.CYAN + "=" * 60)
    print(Fore.YELLOW + "COOKIE CHECKER - Multi-platform Validator")
    print(Fore.CYAN + "=" * 60)
    
    checker = CookieChecker()
    
    while True:
        print(Fore.GREEN + "\n[1] Check single cookie")
        print(Fore.GREEN + "[2] Check from file (cookies.txt)")
        print(Fore.RED + "[3] Exit")
        
        choice = input(Fore.WHITE + "\nSelect option: ").strip()
        
        if choice == "1":
            print(Fore.YELLOW + "\nPaste cookie string (format: name1=value1; name2=value2):")
            print(Fore.WHITE + "(Press Ctrl+D or type 'done' on new line to finish)")
            lines = []
            try:
                while True:
                    line = input()
                    if line.lower() == 'done':
                        break
                    lines.append(line)
            except EOFError:
                pass
            
            cookie_str = ' '.join(lines).strip()
            if not cookie_str:
                print(Fore.RED + "No cookie provided")
                continue
            
            print(Fore.CYAN + "\nChecking...")
            result = checker.check_all(cookie_str)
            
            print(Fore.CYAN + "\n" + "=" * 60)
            print(Fore.YELLOW + f"Results ({result['cookie_count']} cookies):")
            
            for res in result['results']:
                if res['valid']:
                    print(Fore.GREEN + f"✓ {res['platform']}: Valid - User: {res.get('username', 'Unknown')}")
                else:
                    print(Fore.RED + f"✗ {res['platform']}: Invalid - {res.get('error', 'Unknown error')}")
            
            print(Fore.CYAN + "=" * 60)
            
        elif choice == "2":
            try:
                with open('cookies.txt', 'r') as f:
                    cookies = f.read().strip()
                
                if not cookies:
                    print(Fore.RED + "cookies.txt is empty")
                    continue
                
                print(Fore.CYAN + "\nChecking cookies from file...")
                result = checker.check_all(cookies)
                
                print(Fore.CYAN + "\n" + "=" * 60)
                print(Fore.YELLOW + f"Results ({result['cookie_count']} cookies):")
                
                valid_count = sum(1 for r in result['results'] if r['valid'])
                print(Fore.WHITE + f"Valid: {valid_count}/{len(result['results'])}")
                
                for res in result['results']:
                    if res['valid']:
                        print(Fore.GREEN + f"✓ {res['platform']}: Valid - User: {res.get('username', 'Unknown')}")
                    else:
                        print(Fore.RED + f"✗ {res['platform']}: Invalid - {res.get('error', 'Unknown error')}")
                
                print(Fore.CYAN + "=" * 60)
                
            except FileNotFoundError:
                print(Fore.RED + "cookies.txt not found. Create it first.")
                
        elif choice == "3":
            print(Fore.YELLOW + "\nGoodbye!")
            break
        else:
            print(Fore.RED + "Invalid choice")

if __name__ == "__main__":
    main()
