"""
Certificate Generator Demo

This script demonstrates how to use the CertificateGenerator to create
PDF certificates for milestone achievements in the SugandhSetu platform.

Usage:
    python examples/certificate_generator_demo.py
"""

import sys
from pathlib import Path
from datetime import datetime

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core_module.rewards.certificate_generator import (
    CertificateGenerator,
    Milestone,
    Certificate
)


def demo_basic_certificate_generation():
    """Demonstrate basic certificate generation."""
    print("=" * 70)
    print("DEMO: Basic Certificate Generation")
    print("=" * 70)
    
    # Initialize certificate generator
    # In production, you would also pass db_manager for database storage
    generator = CertificateGenerator(storage_path="storage/certificates")
    
    # Create a milestone (typically retrieved from database)
    milestone = Milestone(
        milestone_id="milestone-500",
        points_threshold=500,
        reward_type="certificate",
        description="Certificate of Achievement for 500 points"
    )
    
    # Generate certificate for a user
    certificate = generator.generate_certificate(
        user_id="user-12345",
        user_name="Rajesh Kumar",
        milestone=milestone,
        achievement_date=datetime(2024, 1, 15, 10, 30, 0)
    )
    
    print(f"\n✓ Certificate generated successfully!")
    print(f"\nCertificate Details:")
    print(f"  Certificate ID: {certificate.certificate_id}")
    print(f"  User ID: {certificate.user_id}")
    print(f"  Milestone: {certificate.milestone_points} points")
    print(f"  Achievement Date: {certificate.achievement_date.strftime('%B %d, %Y')}")
    print(f"  PDF Location: {certificate.pdf_path}")
    print(f"  Generated At: {certificate.generated_at.strftime('%Y-%m-%d %H:%M:%S')}")
    
    return certificate


def demo_certificate_retrieval(certificate_id: str):
    """Demonstrate certificate retrieval."""
    print("\n" + "=" * 70)
    print("DEMO: Certificate Retrieval")
    print("=" * 70)
    
    generator = CertificateGenerator(storage_path="storage/certificates")
    
    # Retrieve certificate by ID
    certificate = generator.get_certificate(certificate_id)
    
    if certificate:
        print(f"\n✓ Certificate retrieved successfully!")
        print(f"\nCertificate Details:")
        print(f"  Certificate ID: {certificate.certificate_id}")
        print(f"  PDF Location: {certificate.pdf_path}")
        
        # Check if PDF file exists
        pdf_path = Path(certificate.pdf_path)
        if pdf_path.exists():
            file_size = pdf_path.stat().st_size
            print(f"  PDF File Size: {file_size} bytes ({file_size / 1024:.2f} KB)")
            print(f"\n✓ PDF file is accessible at: {pdf_path.absolute()}")
        else:
            print(f"\n✗ PDF file not found at: {certificate.pdf_path}")
    else:
        print(f"\n✗ Certificate not found with ID: {certificate_id}")


def demo_multiple_users():
    """Demonstrate generating certificates for multiple users."""
    print("\n" + "=" * 70)
    print("DEMO: Multiple User Certificates")
    print("=" * 70)
    
    generator = CertificateGenerator(storage_path="storage/certificates")
    
    milestone = Milestone(
        milestone_id="milestone-500",
        points_threshold=500,
        reward_type="certificate",
        description="Certificate of Achievement for 500 points"
    )
    
    # List of users who achieved the milestone
    users = [
        ("user-001", "Priya Sharma"),
        ("user-002", "Amit Patel"),
        ("user-003", "Sunita Reddy"),
        ("user-004", "Vikram Singh"),
        ("user-005", "Anjali Desai")
    ]
    
    print(f"\nGenerating certificates for {len(users)} users...")
    
    certificates = []
    for user_id, user_name in users:
        cert = generator.generate_certificate(
            user_id=user_id,
            user_name=user_name,
            milestone=milestone,
            achievement_date=datetime.now()
        )
        certificates.append(cert)
        print(f"  ✓ {user_name}: {cert.certificate_id}")
    
    print(f"\n✓ Generated {len(certificates)} certificates successfully!")
    
    return certificates


def demo_with_database():
    """Demonstrate certificate generation with database storage."""
    print("\n" + "=" * 70)
    print("DEMO: Certificate Generation with Database")
    print("=" * 70)
    
    print("\nNote: This demo requires a configured database connection.")
    print("To use database storage, initialize CertificateGenerator with db_manager:")
    print()
    print("  from core_module.database.manager import DatabaseManager")
    print("  db_manager = DatabaseManager(config)")
    print("  generator = CertificateGenerator(")
    print("      storage_path='storage/certificates',")
    print("      db_manager=db_manager")
    print("  )")
    print()
    print("With database storage, certificates are automatically recorded in the")
    print("'certificates' table and can be retrieved using get_certificate().")


def main():
    """Run all demos."""
    print("\n" + "=" * 70)
    print("CERTIFICATE GENERATOR DEMO")
    print("=" * 70)
    print("\nThis demo shows how to use the CertificateGenerator component")
    print("to create PDF certificates for milestone achievements.")
    
    # Demo 1: Basic certificate generation
    certificate = demo_basic_certificate_generation()
    
    # Demo 2: Certificate retrieval
    demo_certificate_retrieval(certificate.certificate_id)
    
    # Demo 3: Multiple users
    demo_multiple_users()
    
    # Demo 4: Database integration
    demo_with_database()
    
    print("\n" + "=" * 70)
    print("DEMO COMPLETE")
    print("=" * 70)
    print("\nKey Features Demonstrated:")
    print("  • PDF certificate generation with SugandhSetu branding")
    print("  • Unique certificate ID for each certificate")
    print("  • Certificate storage in designated directory")
    print("  • Certificate retrieval by ID")
    print("  • Batch certificate generation for multiple users")
    print("  • Database integration (optional)")
    print("\nGenerated certificates are stored in: storage/certificates/")
    print("You can open the PDF files to view the certificates.")


if __name__ == "__main__":
    main()
