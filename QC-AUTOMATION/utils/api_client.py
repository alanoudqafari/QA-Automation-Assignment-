import requests
import json
import logging
from typing import Dict, Any
from utils.config import Config

logger = logging.getLogger(__name__)

class APIClient:
    def __init__(self):
        self.base_url = Config.BASE_URL
        self.session = requests.Session()
        self.token = None
        self.refresh_token = None
        
    def _make_request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}{endpoint}"
        headers = kwargs.get('headers', {})
        headers['Content-Type'] = 'application/json'
        
        if self.token:
            headers['Authorization'] = f"Bearer {self.token}"
            
        kwargs['headers'] = headers
        
        # Include cookies in the request (important for DummyJSON auth)
        kwargs['credentials'] = 'include'
        
        try:
            response = self.session.request(method, url, **kwargs)
            logger.info(f"API Request: {method} {url} - Status: {response.status_code}")
            
            # Log response for debugging
            if response.status_code >= 400:
                logger.error(f"API Error Response: {response.text}")
                
            return response
        except requests.exceptions.RequestException as e:
            logger.error(f"API Request failed: {e}")
            raise
            
    def login(self, username: str, password: str, expires_in_mins: int = 30) -> Dict[str, Any]:
        endpoint = "/auth/login"
        payload = {
            "username": username,
            "password": password,
            "expiresInMins": expires_in_mins
        }
        
        response = self._make_request("POST", endpoint, json=payload)
        
        try:
            data = response.json()
        except json.JSONDecodeError:
            data = {"message": "Invalid JSON response", "raw_response": response.text}
            
        if response.status_code == 200:
            self.token = data.get('accessToken')
            self.refresh_token = data.get('refreshToken')
            
        data['status_code'] = response.status_code
        return data
    
    def get_current_user(self) -> Dict[str, Any]:
        endpoint = "/auth/me"
        response = self._make_request("GET", endpoint)
        
        try:
            data = response.json()
        except json.JSONDecodeError:
            data = {"message": "Invalid JSON response", "raw_response": response.text}
            
        data['status_code'] = response.status_code
        return data
    
    def refresh_token(self, refresh_token: str = None, expires_in_mins: int = 30) -> Dict[str, Any]:
        endpoint = "/auth/refresh"
        token_to_use = refresh_token or self.refresh_token
        
        if not token_to_use:
            return {"message": "No refresh token available", "status_code": 400}
            
        payload = {
            "refreshToken": token_to_use,
            "expiresInMins": expires_in_mins
        }
        
        response = self._make_request("POST", endpoint, json=payload)
        
        try:
            data = response.json()
        except json.JSONDecodeError:
            data = {"message": "Invalid JSON response", "raw_response": response.text}
            
        if response.status_code == 200:
            self.token = data.get('accessToken')
            
        data['status_code'] = response.status_code
        return data