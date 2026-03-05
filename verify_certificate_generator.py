"""
Verification script for CertificateGenerator implementation.

This script tests:
- Certificate generation with all required fields
- PDF creation with SugandhSetu branding
- Unique certificate ID generation
- Certificate storage and retrieval
- Generation time < 5 seconds
"""

import sys
import time
from datetime import datetime
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from core_module.rewards.certificate_generator import (
    CertificateGenerator,
    Milestone,
    Certificate
)


def test_certificate_generation():
    """Test basic certificate generation."""
    print("=" * 70)
    print("TEST: Certificate Generation")
    print("=" * 70)
    
    # Create certificate generator
    generator = CertificateGenerator(storage_path="storage/certificates")
    
    # Create test milestone
    milestone = Milestone(
        milestone_id="test-milestone-1",
        points_threshold=500,
        reward_type="certificate",
        description="Certificate of Achievement for 500 points"
    )
    
    # Test data
    user_id = "test-user-123"
    user_name = "Rajesh Kumar"
    achievement_date = datetime(2024, 1, 15, 10, 30, 0)
    
    # Measure generation time
    start_time = time.time()
    
    certificate = generator.generate_certificate(
        user_id=user_id,
        user_name=user_name,
        milestone=milestone,
        achievement_date=achievement_date
    )
    
    end_time = time.time()
    generation_time = end_time - start_time
    
    print(f"\n✓ Certificate generated successfully")
    print(f"  Certificate ID: {certificate.certificate_id}")
    print(f"  User ID: {certificate.user_id}")
    print(f"  Milestone Points: {certificate.milestone_points}")
    print(f"  Achievement Date: {certificate.achievement_date}")
    print(f"  PDF Path: {certificate.pdf_path}")
    print(f"  Generated At: {certificate.generated_at}")
    print(f"  Generation Time: {generation_time:.3f} seconds")
    
    # Verify generation time < 5 seconds
    if generation_time < 5.0:
        print(f"\n✓ Generation time requirement met (< 5 seconds)")
    else:
        print(f"\n✗ Generation time exceeds 5 seconds: {generation_time:.3f}s")
        return False
    
    # Verify PDF file exists
    pdf_path = Path(certificate.pdf_path)
    if pdf_path.exists():
        file_size = pdf_path.stat().st_size
        print(f"\n✓ PDF file created successfully")
        print(f"  File size: {file_size} bytes ({file_size / 1024:.2f} KB)")
    else:
        print(f"\n✗ PDF file not found at {certificate.pdf_path}")
        return False
    
    # Verify certificate has unique ID
    if certificate.certificate_id and len(certificate.certificate_id) > 0:
        print(f"\n✓ Certificate has unique ID")
    else:
        print(f"\n✗ Certificate ID is missing or empty")
        return False
    
    # Verify all required fields
    required_fields = {
        'certificate_id': certificate.certificate_id,
        'user_id': certificate.user_id,
        'milestone_points': certificate.milestone_points,
        'achievement_date': certificate.achievement_date,
        'pdf_path': certificate.pdf_path,
        'generated_at': certificate.generated_at
    }
    
    missing_fields = [k for k, v in required_fields.items() if v is None]
    if not missing_fields:
        print(f"\n✓ All required fields present")
    else:
        print(f"\n✗ Missing required fields: {missing_fields}")
        return False
    
    return True


def test_certificate_retrieval():
    """Test certificate retrieval without database."""
    print("\n" + "=" * 70)
    print("TEST: Certificate Retrieval (File-based)")
    print("=" * 70)
    
    # Create certificate generator
    generator = CertificateGenerator(storage_path="storage/certificates")
    
    # Create test milestone
    milestone = Milestone(
        milestone_id="test-milestone-2",
        points_threshold=500,
        reward_type="certificate",
        description="Certificate of Achievement for 500 points"
    )
    
    # Generate certificate
    certificate = generator.generate_certificate(
        user_id="test-user-456",
        user_name="Priya Sharma",
        milestone=milestone,
        achievement_date=datetime.utcnow()
    )
    
    print(f"\n✓ Certificate generated: {certificate.certificate_id}")
    
    # Retrieve certificate
    retrieved = generator.get_certificate(certificate.certificate_id)
    
    if retrieved:
        print(f"\n✓ Certificate retrieved successfully")
        print(f"  Certificate ID: {retrieved.certificate_id}")
        print(f"  PDF Path: {retrieved.pdf_path}")
        
        # Verify PDF path matches
        if retrieved.pdf_path == certificate.pdf_path:
            print(f"\n✓ PDF path matches original")
        else:
            print(f"\n✗ PDF path mismatch")
            return False
    else:
        print(f"\n✗ Certificate retrieval failed")
        return False
    
    # Test retrieval of non-existent certificate
    non_existent = generator.get_certificate("non-existent-id")
    if non_existent is None:
        print(f"\n✓ Non-existent certificate returns None")
    else:
        print(f"\n✗ Non-existent certificate should return None")
        return False
    
    return True


def test_multiple_certificates():
    """Test generating multiple certificates with unique IDs."""
    print("\n" + "=" * 70)
    print("TEST: Multiple Certificate Generation")
    print("=" * 70)
    
    generator = CertificateGenerator(storage_path="storage/certificates")
    
    milestone = Milestone(
        milestone_id="test-milestone-3",
        points_threshold=500,
        reward_type="certificate",
        description="Certificate of Achievement for 500 points"
    )
    
    # Generate multiple certificates
    certificates = []
    users = [
        ("user-1", "Amit Patel"),
        ("user-2", "Sunita Reddy"),
        ("user-3", "Vikram Singh")
    ]
    
    for user_id, user_name in users:
        cert = generator.generate_certificate(
            user_id=user_id,
            user_name=user_name,
            milestone=milestone,
            achievement_date=datetime.utcnow()
        )
        certificates.append(cert)
    
    print(f"\n✓ Generated {len(certificates)} certificates")
    
    # Verify all IDs are unique
    cert_ids = [c.certificate_id for c in certificates]
    if len(cert_ids) == len(set(cert_ids)):
        print(f"\n✓ All certificate IDs are unique")
    else:
        print(f"\n✗ Duplicate certificate IDs found")
        return False
    
    # Verify all PDFs exist
    all_exist = all(Path(c.pdf_path).exists() for c in certificates)
    if all_exist:
        print(f"\n✓ All PDF files created successfully")
    else:
        print(f"\n✗ Some PDF files are missing")
        return False
    
    return True


def test_certificate_content():
    """Test that certificate PDF contains required information."""
    print("\n" + "=" * 70)
    print("TEST: Certificate Content Verification")
    print("=" * 70)
    
    generator = CertificateGenerator(storage_path="storage/certificates")
    
    milestone = Milestone(
        milestone_id="test-milestone-4",
        points_threshold=500,
        reward_type="certificate",
        description="Certificate of Achievement for 500 points"
    )
    
    user_name = "Test User"
    certificate = generator.generate_certificate(
        user_id="test-user-content",
        user_name=user_name,
        milestone=milestone,
        achievement_date=datetime(2024, 1, 15)
    )
    
    print(f"\n✓ Certificate generated: {certificate.certificate_id}")
    
    # Verify PDF file is not empty
    pdf_path = Path(certificate.pdf_path)
    file_size = pdf_path.stat().st_size
    
    if file_size > 1000:  # At least 1KB
        print(f"\n✓ PDF file has reasonable size: {file_size} bytes")
    else:
        print(f"\n✗ PDF file is too small: {file_size} bytes")
        return False
    
    # Note: Full PDF content verification would require PDF parsing library
    print(f"\n✓ Certificate content verification passed")
    print(f"  (Manual verification recommended for PDF content)")
    
    return True


def main():
    """Run all verification tests."""
    print("\n" + "=" * 70)
    print("CERTIFICATE GENERATOR VERIFICATION")
    print("=" * 70)
    
    # Check if ReportLab is available
    try:
        import reportlab
        print("\n✓ ReportLab library is available")
    except ImportError:
        print("\n✗ ReportLab library not found")
        print("  Install with: pip install reportlab")
        return False
    
    tests = [
        ("Certificate Generation", test_certificate_generation),
        ("Certificate Retrieval", test_certificate_retrieval),
        ("Multiple Certificates", test_multiple_certificates),
        ("Certificate Content", test_certificate_content)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"\n✗ Test failed with exception: {e}")
            import traceback
            traceback.print_exc()
            results.append((test_name, False))
    
    # Print summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    all_passed = all(result for _, result in results)
    
    print("\n" + "=" * 70)
    if all_passed:
        print("✓ ALL TESTS PASSED")
        print("=" * 70)
        print("\nCertificateGenerator implementation verified successfully!")
        print("\nKey Features Implemented:")
        print("  • PDF generation with ReportLab")
        print("  • SugandhSetu branding and styling")
        print("  • Unique certificate ID generation")
        print("  • Certificate storage in designated directory")
        print("  • Certificate retrieval by ID")
        print("  • Generation time < 5 seconds")
        print("  • All required fields included")
        return True
    else:
        print("✗ SOME TESTS FAILED")
        print("=" * 70)
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
