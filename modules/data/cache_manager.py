"""
Cache management for financial data
"""
import os
import pandas as pd
import sqlite3
from datetime import datetime, timedelta
import pickle
import hashlib
from typing import Optional, Any, Dict
import logging

from config import Config

class CacheManager:
    """Manages local caching of financial data"""
    
    def __init__(self):
        self.cache_dir = Config.CACHE_DIR
        self.cache_duration = timedelta(days=Config.CACHE_DURATION_DAYS)
        self.db_path = os.path.join(self.cache_dir, 'cache.db')
        self._init_database()
        
        # Setup logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
    
    def _init_database(self):
        """Initialize SQLite database for cache metadata"""
        os.makedirs(self.cache_dir, exist_ok=True)
        
        with sqlite3.connect(self.db_path) as conn:
            conn.execute('''
                CREATE TABLE IF NOT EXISTS cache_metadata (
                    cache_key TEXT PRIMARY KEY,
                    file_path TEXT NOT NULL,
                    created_at TIMESTAMP NOT NULL,
                    expires_at TIMESTAMP NOT NULL,
                    data_type TEXT NOT NULL,
                    symbol TEXT,
                    metadata TEXT
                )
            ''')
            conn.commit()
    
    def _generate_cache_key(self, data_type: str, symbol: str = None, **kwargs) -> str:
        """Generate a unique cache key"""
        key_parts = [data_type]
        if symbol:
            key_parts.append(symbol)
        
        # Add sorted kwargs to ensure consistent keys
        for k, v in sorted(kwargs.items()):
            key_parts.append(f"{k}={v}")
        
        key_string = "_".join(key_parts)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def _get_cache_file_path(self, cache_key: str, data_type: str) -> str:
        """Get the file path for cached data"""
        if data_type in ['prices', 'fundamentals']:
            extension = '.csv'
        else:
            extension = '.pkl'
        
        return os.path.join(self.cache_dir, f"{cache_key}{extension}")
    
    def is_cached(self, data_type: str, symbol: str = None, **kwargs) -> bool:
        """Check if data is cached and not expired"""
        cache_key = self._generate_cache_key(data_type, symbol, **kwargs)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                'SELECT expires_at FROM cache_metadata WHERE cache_key = ?',
                (cache_key,)
            )
            result = cursor.fetchone()
            
            if result:
                expires_at = datetime.fromisoformat(result[0])
                return datetime.now() < expires_at
            
            return False
    
    def get_cached_data(self, data_type: str, symbol: str = None, **kwargs) -> Optional[Any]:
        """Retrieve cached data if available and not expired"""
        if not self.is_cached(data_type, symbol, **kwargs):
            return None
        
        cache_key = self._generate_cache_key(data_type, symbol, **kwargs)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                'SELECT file_path, data_type FROM cache_metadata WHERE cache_key = ?',
                (cache_key,)
            )
            result = cursor.fetchone()
            
            if result:
                file_path, cached_data_type = result
                
                try:
                    if cached_data_type in ['prices', 'fundamentals']:
                        return pd.read_csv(file_path, index_col=0, parse_dates=True)
                    else:
                        with open(file_path, 'rb') as f:
                            return pickle.load(f)
                except Exception as e:
                    self.logger.warning(f"Failed to load cached data: {e}")
                    self.invalidate_cache(data_type, symbol, **kwargs)
                    return None
        
        return None
    
    def cache_data(self, data: Any, data_type: str, symbol: str = None, **kwargs) -> bool:
        """Cache data with expiration"""
        cache_key = self._generate_cache_key(data_type, symbol, **kwargs)
        file_path = self._get_cache_file_path(cache_key, data_type)
        
        try:
            # Save data to file
            if data_type in ['prices', 'fundamentals'] and isinstance(data, pd.DataFrame):
                data.to_csv(file_path)
            else:
                with open(file_path, 'wb') as f:
                    pickle.dump(data, f)
            
            # Update metadata
            created_at = datetime.now()
            expires_at = created_at + self.cache_duration
            
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('''
                    INSERT OR REPLACE INTO cache_metadata 
                    (cache_key, file_path, created_at, expires_at, data_type, symbol, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (
                    cache_key,
                    file_path,
                    created_at.isoformat(),
                    expires_at.isoformat(),
                    data_type,
                    symbol,
                    str(kwargs)
                ))
                conn.commit()
            
            self.logger.info(f"Cached {data_type} data for {symbol or 'general'}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to cache data: {e}")
            return False
    
    def invalidate_cache(self, data_type: str, symbol: str = None, **kwargs):
        """Remove specific cached data"""
        cache_key = self._generate_cache_key(data_type, symbol, **kwargs)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                'SELECT file_path FROM cache_metadata WHERE cache_key = ?',
                (cache_key,)
            )
            result = cursor.fetchone()
            
            if result:
                file_path = result[0]
                
                # Remove file
                try:
                    if os.path.exists(file_path):
                        os.remove(file_path)
                except Exception as e:
                    self.logger.warning(f"Failed to remove cache file: {e}")
                
                # Remove metadata
                conn.execute(
                    'DELETE FROM cache_metadata WHERE cache_key = ?',
                    (cache_key,)
                )
                conn.commit()
                
                self.logger.info(f"Invalidated cache for {data_type} - {symbol or 'general'}")
    
    def clear_expired_cache(self):
        """Remove all expired cache entries"""
        current_time = datetime.now()
        
        with sqlite3.connect(self.db_path) as conn:
            # Get expired entries
            cursor = conn.execute(
                'SELECT cache_key, file_path FROM cache_metadata WHERE expires_at < ?',
                (current_time.isoformat(),)
            )
            expired_entries = cursor.fetchall()
            
            # Remove files and metadata
            for cache_key, file_path in expired_entries:
                try:
                    if os.path.exists(file_path):
                        os.remove(file_path)
                except Exception as e:
                    self.logger.warning(f"Failed to remove expired cache file: {e}")
            
            # Remove metadata
            conn.execute(
                'DELETE FROM cache_metadata WHERE expires_at < ?',
                (current_time.isoformat(),)
            )
            conn.commit()
            
            if expired_entries:
                self.logger.info(f"Cleared {len(expired_entries)} expired cache entries")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute('''
                SELECT 
                    COUNT(*) as total_entries,
                    COUNT(CASE WHEN expires_at > ? THEN 1 END) as valid_entries,
                    COUNT(CASE WHEN expires_at <= ? THEN 1 END) as expired_entries
                FROM cache_metadata
            ''', (datetime.now().isoformat(), datetime.now().isoformat()))
            
            total, valid, expired = cursor.fetchone()
            
            # Calculate cache size
            cache_size = 0
            for root, dirs, files in os.walk(self.cache_dir):
                for file in files:
                    if file != 'cache.db':
                        cache_size += os.path.getsize(os.path.join(root, file))
            
            return {
                'total_entries': total,
                'valid_entries': valid,
                'expired_entries': expired,
                'cache_size_mb': round(cache_size / (1024 * 1024), 2)
            }
