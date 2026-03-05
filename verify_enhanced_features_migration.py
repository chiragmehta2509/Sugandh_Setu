"""
Verification script for Enhanced User Features & Rewards System database migration

This script verifies that:
1. All tables are created correctly
2. All indexes exist
3. All functions work correctly
4. Default data is inserted
5. Constraints are enforced
"""

import sys
from pathlib import Path
import psycopg2
from psycopg2.extras import RealDictCursor

sys.path.insert(0, str(Path(__file__).parent))

from config import Config


class MigrationVerifier:
    """Verifies the Enhanced Features database migration"""
    
    def __init__(self):
        self.config = Config()
        self.errors = []
        self.warnings = []
        self.successes = []
    
    def get_connection(self):
        """Create database connection"""
        return psycopg2.connect(
            host=self.config.DB_HOST,
            port=self.config.DB_PORT,
            database=self.config.DB_NAME,
            user=self.config.DB_USER,
            password=self.config.DB_PASSWORD,
            cursor_factory=RealDictCursor
        )
    
    def verify_tables(self):
        """Verify all required tables exist"""
        print("\n" + "=" * 70)
        print("VERIFYING TABLES")
        print("=" * 70)
        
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
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        for table in required_tables:
            cursor.execute("""
                SELECT EXISTS (
                    SELECT 1 FROM information_schema.tables 
                    WHERE table_name = %s
                )
            """, (table,))
            
            exists = cursor.fetchone()['exists']
            
            if exists:
                self.successes.append(f"✓ Table '{table}' exists")
                print(f"✓ Table '{table}' exists")
            else:
                self.errors.append(f"✗ Table '{table}' missing")
                print(f"✗ Table '{table}' missing")
        
        cursor.close()
        conn.close()
    
    def verify_indexes(self):
        """Verify all required indexes exist"""
        print("\n" + "=" * 70)
        print("VERIFYING INDEXES")
        print("=" * 70)
        
        required_indexes = [
            'idx_points_user_id',
            'idx_points_created_at',
            'idx_user_milestones_user_id',
            'idx_notifications_user_id',
            'idx_notifications_created_at',
            'idx_notifications_unread',
            'idx_events_date',
            'idx_gallery_display_order',
            'idx_collection_centers_location',
            'idx_submissions_user_id',
            'idx_submissions_created_at',
            'idx_submissions_needs_review',
            'idx_certificates_user_id',
            'idx_user_points_balance_user_id'
        ]
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        for index in required_indexes:
            cursor.execute("""
                SELECT EXISTS (
                    SELECT 1 FROM pg_indexes 
                    WHERE indexname = %s
                )
            """, (index,))
            
            exists = cursor.fetchone()['exists']
            
            if exists:
                self.successes.append(f"✓ Index '{index}' exists")
                print(f"✓ Index '{index}' exists")
            else:
                self.errors.append(f"✗ Index '{index}' missing")
                print(f"✗ Index '{index}' missing")
        
        cursor.close()
        conn.close()
    
    def verify_functions(self):
        """Verify all required functions exist and work"""
        print("\n" + "=" * 70)
        print("VERIFYING FUNCTIONS")
        print("=" * 70)
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Check get_user_points_balance function
        cursor.execute("""
            SELECT EXISTS (
                SELECT 1 FROM pg_proc 
                WHERE proname = 'get_user_points_balance'
            )
        """)
        
        if cursor.fetchone()['exists']:
            self.successes.append("✓ Function 'get_user_points_balance' exists")
            print("✓ Function 'get_user_points_balance' exists")
            
            # Test the function
            try:
                cursor.execute("SELECT get_user_points_balance(gen_random_uuid())")
                result = cursor.fetchone()
                if result['get_user_points_balance'] == 0:
                    self.successes.append("  ✓ Function returns 0 for non-existent user")
                    print("  ✓ Function returns 0 for non-existent user")
            except Exception as e:
                self.errors.append(f"  ✗ Function test failed: {e}")
                print(f"  ✗ Function test failed: {e}")
        else:
            self.errors.append("✗ Function 'get_user_points_balance' missing")
            print("✗ Function 'get_user_points_balance' missing")
        
        # Check calculate_distance_km function
        cursor.execute("""
            SELECT EXISTS (
                SELECT 1 FROM pg_proc 
                WHERE proname = 'calculate_distance_km'
            )
        """)
        
        if cursor.fetchone()['exists']:
            self.successes.append("✓ Function 'calculate_distance_km' exists")
            print("✓ Function 'calculate_distance_km' exists")
            
            # Test the function (distance from Mumbai to Delhi ~1150 km)
            try:
                cursor.execute("""
                    SELECT calculate_distance_km(
                        19.0760, 72.8777,  -- Mumbai
                        28.7041, 77.1025   -- Delhi
                    ) as distance
                """)
                result = cursor.fetchone()
                distance = float(result['distance'])
                
                # Distance should be approximately 1150 km (allow 10% margin)
                if 1000 < distance < 1300:
                    self.successes.append(f"  ✓ Function calculates distance correctly (~{distance:.0f} km)")
                    print(f"  ✓ Function calculates distance correctly (~{distance:.0f} km)")
                else:
                    self.warnings.append(f"  ⚠ Distance calculation seems off: {distance:.0f} km (expected ~1150 km)")
                    print(f"  ⚠ Distance calculation seems off: {distance:.0f} km (expected ~1150 km)")
            except Exception as e:
                self.errors.append(f"  ✗ Function test failed: {e}")
                print(f"  ✗ Function test failed: {e}")
        else:
            self.errors.append("✗ Function 'calculate_distance_km' missing")
            print("✗ Function 'calculate_distance_km' missing")
        
        # Check get_nearby_centers function
        cursor.execute("""
            SELECT EXISTS (
                SELECT 1 FROM pg_proc 
                WHERE proname = 'get_nearby_centers'
            )
        """)
        
        if cursor.fetchone()['exists']:
            self.successes.append("✓ Function 'get_nearby_centers' exists")
            print("✓ Function 'get_nearby_centers' exists")
        else:
            self.errors.append("✗ Function 'get_nearby_centers' missing")
            print("✗ Function 'get_nearby_centers' missing")
        
        cursor.close()
        conn.close()
    
    def verify_materialized_view(self):
        """Verify materialized view exists"""
        print("\n" + "=" * 70)
        print("VERIFYING MATERIALIZED VIEW")
        print("=" * 70)
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT EXISTS (
                SELECT 1 FROM pg_matviews 
                WHERE matviewname = 'user_points_balance'
            )
        """)
        
        if cursor.fetchone()['exists']:
            self.successes.append("✓ Materialized view 'user_points_balance' exists")
            print("✓ Materialized view 'user_points_balance' exists")
        else:
            self.errors.append("✗ Materialized view 'user_points_balance' missing")
            print("✗ Materialized view 'user_points_balance' missing")
        
        cursor.close()
        conn.close()
    
    def verify_default_data(self):
        """Verify default data is inserted"""
        print("\n" + "=" * 70)
        print("VERIFYING DEFAULT DATA")
        print("=" * 70)
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Check milestones
        cursor.execute("SELECT COUNT(*) as count FROM milestones")
        milestone_count = cursor.fetchone()['count']
        
        if milestone_count >= 2:
            self.successes.append(f"✓ Milestones table has {milestone_count} records (expected 2)")
            print(f"✓ Milestones table has {milestone_count} records")
            
            # Check specific milestones
            cursor.execute("SELECT points_threshold, reward_type FROM milestones ORDER BY points_threshold")
            milestones = cursor.fetchall()
            
            expected = [(500, 'certificate'), (1000, 'gift_hamper')]
            for i, (threshold, reward_type) in enumerate(expected):
                if i < len(milestones):
                    if milestones[i]['points_threshold'] == threshold and milestones[i]['reward_type'] == reward_type:
                        self.successes.append(f"  ✓ {threshold} points {reward_type} milestone exists")
                        print(f"  ✓ {threshold} points {reward_type} milestone exists")
                    else:
                        self.warnings.append(f"  ⚠ Milestone {i+1} has unexpected values")
                        print(f"  ⚠ Milestone {i+1} has unexpected values")
        else:
            self.errors.append(f"✗ Milestones table has {milestone_count} records (expected 2)")
            print(f"✗ Milestones table has {milestone_count} records (expected 2)")
        
        # Check product recommendations
        cursor.execute("SELECT COUNT(*) as count FROM product_recommendations")
        recommendation_count = cursor.fetchone()['count']
        
        if recommendation_count >= 5:
            self.successes.append(f"✓ Product recommendations table has {recommendation_count} records (expected 5)")
            print(f"✓ Product recommendations table has {recommendation_count} records")
            
            # Check citrus recommendations
            cursor.execute("SELECT COUNT(*) as count FROM product_recommendations WHERE waste_type = 'citrus_fruit'")
            citrus_count = cursor.fetchone()['count']
            
            if citrus_count >= 3:
                self.successes.append(f"  ✓ {citrus_count} citrus fruit recommendations")
                print(f"  ✓ {citrus_count} citrus fruit recommendations")
            else:
                self.warnings.append(f"  ⚠ Only {citrus_count} citrus recommendations (expected 3)")
                print(f"  ⚠ Only {citrus_count} citrus recommendations (expected 3)")
            
            # Check non-citrus recommendations
            cursor.execute("SELECT COUNT(*) as count FROM product_recommendations WHERE waste_type = 'non_citrus_fruit'")
            non_citrus_count = cursor.fetchone()['count']
            
            if non_citrus_count >= 2:
                self.successes.append(f"  ✓ {non_citrus_count} non-citrus fruit recommendations")
                print(f"  ✓ {non_citrus_count} non-citrus fruit recommendations")
            else:
                self.warnings.append(f"  ⚠ Only {non_citrus_count} non-citrus recommendations (expected 2)")
                print(f"  ⚠ Only {non_citrus_count} non-citrus recommendations (expected 2)")
        else:
            self.errors.append(f"✗ Product recommendations table has {recommendation_count} records (expected 5)")
            print(f"✗ Product recommendations table has {recommendation_count} records (expected 5)")
        
        cursor.close()
        conn.close()
    
    def verify_constraints(self):
        """Verify table constraints"""
        print("\n" + "=" * 70)
        print("VERIFYING CONSTRAINTS")
        print("=" * 70)
        
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Test points_awarded >= 0 constraint
        try:
            cursor.execute("""
                INSERT INTO points_transactions (user_id, submission_id, points_awarded, balance_after)
                VALUES (gen_random_uuid(), gen_random_uuid(), -10, 0)
            """)
            conn.rollback()
            self.errors.append("✗ points_awarded constraint not enforced (allowed negative value)")
            print("✗ points_awarded constraint not enforced (allowed negative value)")
        except psycopg2.IntegrityError:
            conn.rollback()
            self.successes.append("✓ points_awarded >= 0 constraint enforced")
            print("✓ points_awarded >= 0 constraint enforced")
        
        # Test India bounds constraint for collection centers
        try:
            cursor.execute("""
                INSERT INTO collection_centers (name, address, contact_number, latitude, longitude, operating_hours)
                VALUES ('Test Center', 'Test Address', '1234567890', 51.5074, -0.1278, '9 AM - 5 PM')
            """)
            conn.rollback()
            self.errors.append("✗ India bounds constraint not enforced (allowed London coordinates)")
            print("✗ India bounds constraint not enforced (allowed London coordinates)")
        except psycopg2.IntegrityError:
            conn.rollback()
            self.successes.append("✓ India bounds constraint enforced")
            print("✓ India bounds constraint enforced")
        
        # Test weight_kg > 0 constraint
        try:
            cursor.execute("""
                INSERT INTO submissions (user_id, image_path, weight_kg)
                VALUES (gen_random_uuid(), '/test/path.jpg', 0)
            """)
            conn.rollback()
            self.errors.append("✗ weight_kg > 0 constraint not enforced (allowed zero)")
            print("✗ weight_kg > 0 constraint not enforced (allowed zero)")
        except psycopg2.IntegrityError:
            conn.rollback()
            self.successes.append("✓ weight_kg > 0 constraint enforced")
            print("✓ weight_kg > 0 constraint enforced")
        
        cursor.close()
        conn.close()
    
    def print_summary(self):
        """Print verification summary"""
        print("\n" + "=" * 70)
        print("VERIFICATION SUMMARY")
        print("=" * 70)
        
        print(f"\n✓ Successes: {len(self.successes)}")
        print(f"⚠ Warnings:  {len(self.warnings)}")
        print(f"✗ Errors:    {len(self.errors)}")
        
        if self.warnings:
            print("\nWarnings:")
            for warning in self.warnings:
                print(f"  {warning}")
        
        if self.errors:
            print("\nErrors:")
            for error in self.errors:
                print(f"  {error}")
        
        print("\n" + "=" * 70)
        
        if self.errors:
            print("VERIFICATION FAILED - Please review errors above")
            return False
        elif self.warnings:
            print("VERIFICATION PASSED WITH WARNINGS")
            return True
        else:
            print("VERIFICATION PASSED - All checks successful!")
            return True
    
    def run(self):
        """Run all verification checks"""
        print("=" * 70)
        print("Enhanced User Features & Rewards System - Migration Verification")
        print("=" * 70)
        
        try:
            self.verify_tables()
            self.verify_indexes()
            self.verify_functions()
            self.verify_materialized_view()
            self.verify_default_data()
            self.verify_constraints()
            
            return self.print_summary()
            
        except Exception as e:
            print(f"\n✗ Verification failed with error: {e}")
            return False


def main():
    """Main entry point"""
    verifier = MigrationVerifier()
    
    try:
        success = verifier.run()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nVerification cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
