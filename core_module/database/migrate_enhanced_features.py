"""
Enhanced User Features & Rewards System Database Migration Script

This script applies or rolls back the database schema for the Enhanced User Features
& Rewards System. It creates all necessary tables, indexes, views, functions, and
default data.

Usage:
    python migrate_enhanced_features.py apply    # Apply the migration
    python migrate_enhanced_features.py rollback # Rollback the migration
    python migrate_enhanced_features.py status   # Check migration status
"""

import sys
import os
from pathlib import Path
from typing import Optional
import psycopg2
from psycopg2 import sql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config import Config


class EnhancedFeaturesMigration:
    """Manages database migration for Enhanced User Features & Rewards System"""
    
    def __init__(self):
        """Initialize migration with database configuration"""
        self.config = Config()
        self.schema_file = Path(__file__).parent / "enhanced_features_schema.sql"
        self.rollback_file = Path(__file__).parent / "enhanced_features_rollback.sql"
        
    def get_connection(self):
        """Create database connection"""
        return psycopg2.connect(
            host=self.config.DB_HOST,
            port=self.config.DB_PORT,
            database=self.config.DB_NAME,
            user=self.config.DB_USER,
            password=self.config.DB_PASSWORD
        )
    
    def execute_sql_file(self, filepath: Path) -> tuple[bool, Optional[str]]:
        """
        Execute SQL file
        
        Args:
            filepath: Path to SQL file
            
        Returns:
            Tuple of (success, error_message)
        """
        if not filepath.exists():
            return False, f"SQL file not found: {filepath}"
        
        try:
            conn = self.get_connection()
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            cursor = conn.cursor()
            
            # Read and execute SQL file
            with open(filepath, 'r', encoding='utf-8') as f:
                sql_content = f.read()
            
            print(f"Executing {filepath.name}...")
            cursor.execute(sql_content)
            
            # Fetch any notices or messages
            if conn.notices:
                for notice in conn.notices:
                    print(notice.strip())
            
            cursor.close()
            conn.close()
            
            return True, None
            
        except psycopg2.Error as e:
            return False, f"Database error: {e}"
        except Exception as e:
            return False, f"Unexpected error: {e}"
    
    def check_table_exists(self, table_name: str) -> bool:
        """Check if a table exists in the database"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT EXISTS (
                    SELECT 1 FROM information_schema.tables 
                    WHERE table_name = %s
                )
            """, (table_name,))
            
            exists = cursor.fetchone()[0]
            
            cursor.close()
            conn.close()
            
            return exists
            
        except Exception as e:
            print(f"Error checking table existence: {e}")
            return False
    
    def get_migration_status(self) -> dict:
        """
        Check migration status
        
        Returns:
            Dictionary with table existence status
        """
        required_tables = [
            'points_transactions',
            'milestones',
            'user_milestones',
            'notifications',
            'events',
            'gallery_images',
            'collection_centers',
            'submissions',
            'certificates',
            'product_recommendations'
        ]
        
        status = {}
        for table in required_tables:
            status[table] = self.check_table_exists(table)
        
        return status
    
    def apply(self) -> bool:
        """
        Apply the migration
        
        Returns:
            True if successful, False otherwise
        """
        print("=" * 70)
        print("Enhanced User Features & Rewards System - Database Migration")
        print("=" * 70)
        print()
        
        # Check current status
        print("Checking current migration status...")
        status = self.get_migration_status()
        existing_tables = [table for table, exists in status.items() if exists]
        
        if existing_tables:
            print(f"\nWarning: {len(existing_tables)} tables already exist:")
            for table in existing_tables:
                print(f"  - {table}")
            print("\nThe migration will skip existing tables (using IF NOT EXISTS).")
            response = input("\nContinue with migration? (yes/no): ")
            if response.lower() not in ['yes', 'y']:
                print("Migration cancelled.")
                return False
        
        # Execute migration
        print("\nApplying migration...")
        success, error = self.execute_sql_file(self.schema_file)
        
        if success:
            print("\n" + "=" * 70)
            print("✓ Migration applied successfully!")
            print("=" * 70)
            
            # Show final status
            print("\nVerifying migration...")
            status = self.get_migration_status()
            all_exist = all(status.values())
            
            if all_exist:
                print("✓ All tables created successfully")
            else:
                missing = [table for table, exists in status.items() if not exists]
                print(f"⚠ Warning: {len(missing)} tables missing:")
                for table in missing:
                    print(f"  - {table}")
            
            return True
        else:
            print("\n" + "=" * 70)
            print("✗ Migration failed!")
            print("=" * 70)
            print(f"\nError: {error}")
            return False
    
    def rollback(self) -> bool:
        """
        Rollback the migration
        
        Returns:
            True if successful, False otherwise
        """
        print("=" * 70)
        print("Enhanced User Features & Rewards System - Database Rollback")
        print("=" * 70)
        print()
        
        # Check current status
        print("Checking current migration status...")
        status = self.get_migration_status()
        existing_tables = [table for table, exists in status.items() if exists]
        
        if not existing_tables:
            print("No tables to rollback. Migration has not been applied.")
            return True
        
        print(f"\nWarning: This will permanently delete {len(existing_tables)} tables:")
        for table in existing_tables:
            print(f"  - {table}")
        print("\n⚠ ALL DATA IN THESE TABLES WILL BE LOST!")
        
        response = input("\nAre you sure you want to rollback? (yes/no): ")
        if response.lower() not in ['yes', 'y']:
            print("Rollback cancelled.")
            return False
        
        # Execute rollback
        print("\nRolling back migration...")
        success, error = self.execute_sql_file(self.rollback_file)
        
        if success:
            print("\n" + "=" * 70)
            print("✓ Rollback completed successfully!")
            print("=" * 70)
            
            # Show final status
            print("\nVerifying rollback...")
            status = self.get_migration_status()
            remaining = [table for table, exists in status.items() if exists]
            
            if not remaining:
                print("✓ All tables removed successfully")
            else:
                print(f"⚠ Warning: {len(remaining)} tables still exist:")
                for table in remaining:
                    print(f"  - {table}")
            
            return True
        else:
            print("\n" + "=" * 70)
            print("✗ Rollback failed!")
            print("=" * 70)
            print(f"\nError: {error}")
            return False
    
    def status(self) -> bool:
        """
        Show migration status
        
        Returns:
            True if all tables exist, False otherwise
        """
        print("=" * 70)
        print("Enhanced User Features & Rewards System - Migration Status")
        print("=" * 70)
        print()
        
        status = self.get_migration_status()
        
        print("Table Status:")
        print("-" * 70)
        for table, exists in status.items():
            status_icon = "✓" if exists else "✗"
            status_text = "EXISTS" if exists else "MISSING"
            print(f"  {status_icon} {table:<35} {status_text}")
        
        print("-" * 70)
        
        existing_count = sum(status.values())
        total_count = len(status)
        
        print(f"\nSummary: {existing_count}/{total_count} tables exist")
        
        if existing_count == 0:
            print("Status: Migration not applied")
        elif existing_count == total_count:
            print("Status: Migration fully applied")
        else:
            print("Status: Migration partially applied")
        
        return existing_count == total_count


def main():
    """Main entry point"""
    if len(sys.argv) != 2:
        print("Usage: python migrate_enhanced_features.py [apply|rollback|status]")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command not in ['apply', 'rollback', 'status']:
        print(f"Unknown command: {command}")
        print("Valid commands: apply, rollback, status")
        sys.exit(1)
    
    migration = EnhancedFeaturesMigration()
    
    try:
        if command == 'apply':
            success = migration.apply()
        elif command == 'rollback':
            success = migration.rollback()
        elif command == 'status':
            success = migration.status()
        
        sys.exit(0 if success else 1)
        
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
