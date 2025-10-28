#!/usr/bin/env python3
from src.database.config import init_database

if __name__ == '__main__':
    ok = init_database()
    print('Database initialized' if ok else 'Database initialization failed')
