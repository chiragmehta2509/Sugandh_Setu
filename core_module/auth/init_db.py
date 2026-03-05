"""
Database initialization script for authentication schema.

This script creates the users and sessions tables in PostgreSQL.
"""

import os
import psycopg2
from psycopg2 import sql


def init_auth_schema(connection):
    """
    Initialize authentication schema in the database.
    
    Args:
        connection: psycopg2 connection object
        
    Returns:
        bool: True if successful, False otherwise
    """
    schema_file = os.path.join(os.path.dirname(__file__), 'schema.sql')
    
    try:
        with open(schema_file, 'r') as f:
            schema_sql = f.read()
        
        with connection.cursor() as cursor:
            cursor.execute(schema_sql)
            connection.commit()
            print("Authentication schema initialized successfully")
            return True
            
    except Exception as e:
        connection.rollback()
        print(f"Error initializing authentication schema: {e}")
        return False


def main():
    """
    Main function to initialize the database schema.
    
    Reads database configuration from environment variables:
    - DB_HOST: Database host (default: localhost)
    - DB_PORT: Database port (default: 5432)
    - DB_NAME: Database name (default: sugandhsetu)
    - DB_USER: Database user (default: postgres)
    - DB_PASSWORD: Database password (required)
    """
    db_config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': os.getenv('DB_PORT', '5432'),
        'database': os.getenv('DB_NAME', 'sugandhsetu'),
        'user': os.getenv('DB_USER', 'postgres'),
        'password': os.getenv('DB_PASSWORD', '')
    }
    
    if not db_config['password']:
        print("Warning: DB_PASSWORD environment variable not set")
    
    try:
        print(f"Connecting to database {db_config['database']} at {db_config['host']}:{db_config['port']}")
        connection = psycopg2.connect(**db_config)
        
        success = init_auth_schema(connection)
        
        connection.close()
        
        if success:
            print("Database initialization completed successfully")
        else:
            print("Database initialization failed")
            exit(1)
            
    except psycopg2.Error as e:
        print(f"Database connection error: {e}")
        exit(1)


if __name__ == '__main__':
    main()
