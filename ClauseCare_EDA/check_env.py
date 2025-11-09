#!/usr/bin/env python3
"""
Environment validation script for ClauseCare EDA
Tests that all required environment variables are properly configured
"""

import os
from dotenv import load_dotenv

def check_environment():
    """Check if all required environment variables are set"""
    
    # Load environment variables
    load_dotenv()
    
    required_vars = {
        'HF_TOKEN': 'HuggingFace token for dataset access',
        'ILTUR_DATASET': 'IL-TUR dataset identifier',
        'CUAD_DATASET_PATH': 'Path to CUAD dataset JSON file',
        'MILPAC_ACTS_PATH': 'Path to MILPaC Acts dataset',
        'MILPAC_CCI_PATH': 'Path to MILPaC CCI FAQ dataset',
        'MILPAC_IP_PATH': 'Path to MILPaC IP dataset'
    }
    
    print("🔍 Checking environment variables...")
    print("=" * 50)
    
    missing_vars = []
    
    for var, description in required_vars.items():
        value = os.getenv(var)
        if value:
            # Hide sensitive tokens
            if 'TOKEN' in var:
                display_value = f"{value[:8]}...{value[-4:]}" if len(value) > 12 else "***"
            else:
                display_value = value
            print(f"✅ {var}: {display_value}")
        else:
            print(f"❌ {var}: NOT SET")
            print(f"   Description: {description}")
            missing_vars.append(var)
    
    print("\n" + "=" * 50)
    
    if missing_vars:
        print(f"❌ Missing {len(missing_vars)} required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\n💡 Please check your .env file and ensure all variables are set.")
        return False
    else:
        print("✅ All environment variables are properly configured!")
        return True

if __name__ == "__main__":
    success = check_environment()
    exit(0 if success else 1)