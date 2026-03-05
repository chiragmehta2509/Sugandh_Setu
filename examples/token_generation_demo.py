"""
Demonstration of session token generation.

This script shows how to use the generate_session_token() function
to create cryptographically secure session tokens with 256 bits of entropy.
"""

from core_module.auth import generate_session_token


def main():
    """Demonstrate session token generation."""
    print("Session Token Generation Demo")
    print("=" * 60)
    print()
    
    # Generate a single token
    print("1. Generating a single session token:")
    token = generate_session_token()
    print(f"   Token: {token}")
    print(f"   Length: {len(token)} characters")
    print(f"   Entropy: 256 bits (32 bytes)")
    print()
    
    # Generate multiple tokens to show uniqueness
    print("2. Generating 5 unique tokens:")
    tokens = [generate_session_token() for _ in range(5)]
    for i, token in enumerate(tokens, 1):
        print(f"   Token {i}: {token}")
    print()
    
    # Verify uniqueness
    print("3. Verifying uniqueness:")
    print(f"   All tokens unique: {len(set(tokens)) == len(tokens)}")
    print()
    
    # Show URL-safe characters
    print("4. Token characteristics:")
    sample_token = generate_session_token()
    print(f"   Sample token: {sample_token}")
    print(f"   Contains only URL-safe chars: {all(c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_' for c in sample_token)}")
    print(f"   No padding characters: {'=' not in sample_token}")
    print()
    
    # Show usage in session management
    print("5. Example usage in session management:")
    print("   ```python")
    print("   from core_module.auth import generate_session_token")
    print("   from datetime import datetime, timedelta")
    print()
    print("   # Create a new session")
    print("   session_token = generate_session_token()")
    print("   session_data = {")
    print("       'token': session_token,")
    print("       'user_id': 'user-123',")
    print("       'created_at': datetime.utcnow(),")
    print("       'expires_at': datetime.utcnow() + timedelta(hours=24)")
    print("   }")
    print("   ```")
    print()
    
    print("Security Notes:")
    print("  - 256 bits of entropy provides strong security")
    print("  - Collision probability is negligible (2^-256)")
    print("  - Tokens are cryptographically secure (uses secrets module)")
    print("  - Suitable for authentication and session management")
    print("  - Should be transmitted only over HTTPS")
    print("  - Should be stored encrypted in Redis")


if __name__ == "__main__":
    main()
