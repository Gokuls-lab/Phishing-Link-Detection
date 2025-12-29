import pandas as pd
import numpy as np
import joblib
from urllib.parse import urlparse
import re

class FeatureExtractor:
    def __init__(self, model_columns_path='model_columns.joblib'):
        if model_columns_path:
            self.model_columns = joblib.load(model_columns_path)
        else:
            self.model_columns = None
        # No medians needed anymore

    def extract_features(self, url):
        # Parse URL
        if not url.startswith(('http://', 'https://')):
            url_to_parse = 'http://' + url
        else:
            url_to_parse = url
            
        try:
            parsed = urlparse(url_to_parse)
            domain = parsed.netloc
            path = parsed.path
            query = parsed.query
        except:
            # Fallback for empty/malformed
            domain = ""
            path = ""
            query = ""

        features = {}
        
        # --- Lexical Features (Calculable) ---
        features['URLLength'] = len(url)
        features['DomainLength'] = len(domain)
        
        # IsDomainIP
        try:
            import socket
            socket.inet_aton(domain)
            features['IsDomainIP'] = 1
        except:
            features['IsDomainIP'] = 0
            
        # TLDLength
        try:
            tld = domain.split('.')[-1]
            features['TLDLength'] = len(tld)
        except:
            features['TLDLength'] = 0
            
        # NoOfSubDomain
        # Standard: sub.example.com -> 1 (sub). example.com -> 0.
        # Simple count of dots - 1?
        # Let's count parts.
        parts = domain.split('.')
        # Heuristic: usually TLD is 1 part, SLD is 1 part. Excess are subdomains.
        # e.g. a.b.com -> 3 parts. 1 subdomain.
        features['NoOfSubDomain'] = max(0, len(parts) - 2)
            
        features['IsHTTPS'] = 1 if url.startswith('https://') else 0
        features['NoOfDegitsInURL'] = sum(c.isdigit() for c in url)
        features['NoOfLettersInURL'] = sum(c.isalpha() for c in url)
        
        # Ratios
        features['DegitRatioInURL'] = features['NoOfDegitsInURL'] / len(url) if len(url) > 0 else 0
        features['LetterRatioInURL'] = features['NoOfLettersInURL'] / len(url) if len(url) > 0 else 0
        
        # Special Character Counts
        features['NoOfEqualsInURL'] = url.count('=')
        features['NoOfQMarkInURL'] = url.count('?')
        features['NoOfAmpersandInURL'] = url.count('&')
        features['NoOfOtherSpecialCharsInURL'] = len(re.findall(r'[^a-zA-Z0-9\s]', url)) 
        
        # Approximate 'SpacialCharRatioInURL'
        features['SpacialCharRatioInURL'] = features['NoOfOtherSpecialCharsInURL'] / len(url) if len(url) > 0 else 0
        
        # Create DataFrame ensuring order matches model_columns
        df_row = pd.DataFrame([features])
        
        # Ensure all columns exist and are ordered correctly IF we have a reference
        if self.model_columns:
            for col in self.model_columns:
                if col not in df_row.columns:
                    df_row[col] = 0 
            df_row = df_row[self.model_columns]
                
        return df_row

if __name__ == "__main__":
    extractor = FeatureExtractor()
    test_url = "http://google.com"
    df = extractor.extract_features(test_url)
    print(f"Features for {test_url}:")
    print(df.T)
