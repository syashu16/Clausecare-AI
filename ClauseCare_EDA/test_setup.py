"""
ClauseCare EDA - Quick Test Script
===================================
Tests dataset loading with your HuggingFace token
"""

import os
import sys

print("="*70)
print("🧪 CLAUSECARE EDA - QUICK TEST")
print("="*70)

# Load environment variables - ensure your .env file has HF_TOKEN set
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✅ Environment variables loaded")
except ImportError:
    print("⚠️ python-dotenv not installed. Please run: pip install python-dotenv")
    print("📝 Or manually set HF_TOKEN environment variable")

# Verify token from environment
hf_token = os.environ.get('HF_TOKEN')
if hf_token:
    print("✅ HuggingFace token loaded from environment")
else:
    print("⚠️ HF_TOKEN not found in environment. Please check your .env file.")
    print("📝 Create .env file with: HF_TOKEN=your_token_here")
    sys.exit(1)

# Test imports
print("\n📦 Testing imports...")
try:
    import pandas as pd
    print("  ✅ pandas:", pd.__version__)
except:
    print("  ❌ pandas not found")

try:
    import numpy as np
    print("  ✅ numpy:", np.__version__)
except:
    print("  ❌ numpy not found")

try:
    import matplotlib.pyplot as plt
    print("  ✅ matplotlib: OK")
except:
    print("  ❌ matplotlib not found")

try:
    import seaborn as sns
    print("  ✅ seaborn: OK")
except:
    print("  ❌ seaborn not found")

try:
    from datasets import load_dataset
    print("  ✅ datasets library: OK")
except Exception as e:
    print(f"  ❌ datasets library error: {e}")
    sys.exit(1)

# Test dataset loading
print("\n🔄 Testing dataset loading...")
token = os.environ.get('HF_TOKEN')

# Test IL-TUR
print("\n1. Testing IL-TUR (bail subset)...")
try:
    ds = load_dataset("Exploration-Lab/IL-TUR", "bail", token=token)
    print(f"  ✅ IL-TUR bail loaded successfully!")
    print(f"     Splits: {list(ds.keys())}")
    if 'train_all' in ds:
        print(f"     train_all: {len(ds['train_all'])} samples")
    if 'train_specific' in ds:
        print(f"     train_specific: {len(ds['train_specific'])} samples")
except Exception as e:
    print(f"  ⚠️ IL-TUR error: {str(e)[:150]}")

# Test CUAD
print("\n2. Testing CUAD...")
try:
    ds = load_dataset("theatticusproject/cuad-qa", trust_remote_code=True, token=token)
    print(f"  ✅ CUAD loaded: {len(ds['train'])} train samples")
except Exception as e:
    print(f"  ⚠️ CUAD error (trying alternative): {str(e)[:100]}")
    try:
        ds = load_dataset("cuad", trust_remote_code=True, token=token)
        print(f"  ✅ CUAD (alternative) loaded: {len(ds['train'])} train samples")
    except Exception as e2:
        print(f"  ❌ CUAD alternative error: {str(e2)[:100]}")

# Test MILPaC (local files)
print("\n3. Testing MILPaC (local Excel files)...")
from pathlib import Path

# Try multiple possible paths
possible_paths = [
    Path('../datsets'),
    Path('../../datsets'),
    Path('../ClauseCare/datsets'),
    Path('../../ClauseCare/datsets')
]

data_path = None
for p in possible_paths:
    if p.exists():
        data_path = p
        break

if data_path and data_path.exists():
    print(f"  ✅ Data folder found: {data_path.absolute()}")
    excel_files = list(data_path.glob('*.xlsx'))
    print(f"  Found {len(excel_files)} Excel files:")
    for f in excel_files:
        print(f"    - {f.name}")
    
    if excel_files:
        try:
            df = pd.read_excel(excel_files[0])
            print(f"  ✅ Successfully loaded {excel_files[0].name}: {df.shape}")
        except Exception as e:
            print(f"  ⚠️ Error loading Excel: {e}")
else:
    print(f"  ⚠️ Data folder 'datsets' not found in any of these locations:")
    for p in possible_paths:
        print(f"    - {p.absolute()}")
    print("  💡 Please ensure Excel files are in the correct folder")

print("\n" + "="*70)
print("✅ TEST COMPLETED!")
print("="*70)
print("\n💡 Next steps:")
print("  1. If all tests passed, run: python comprehensive_eda.py")
print("  2. Then open Jupyter: jupyter notebook")
print("  3. Run the 01_Data_Loading_Overview.ipynb notebook")
print("="*70)
