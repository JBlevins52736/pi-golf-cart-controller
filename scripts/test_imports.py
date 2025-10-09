#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Import and Module Test Script
Tests all modules for missing dependencies and import errors
"""

import sys
import os
from pathlib import Path

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        pass

# Add src to path (go up one level from scripts/ directory)
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

# Set dev mode to avoid hardware dependencies
os.environ['DEV_MODE'] = 'True'

print("="*70)
print("GOLF CART AUDIO CONTROLLER - MODULE IMPORT TEST")
print("="*70)
print()

# Track results
results = {
    'success': [],
    'optional_missing': [],
    'failed': [],
    'warnings': []
}

def test_import(module_name, required=True, description=""):
    """Test importing a module."""
    print(f"Testing: {module_name:30s} ", end='')
    try:
        __import__(module_name)
        print(f"✅ OK")
        results['success'].append((module_name, description))
        return True
    except ImportError as e:
        if required:
            print(f"❌ FAILED: {e}")
            results['failed'].append((module_name, str(e), description))
            return False
        else:
            print(f"⚠️  OPTIONAL (not installed)")
            results['optional_missing'].append((module_name, description))
            return False
    except Exception as e:
        print(f"❌ ERROR: {e}")
        results['failed'].append((module_name, str(e), description))
        return False

print("1. STANDARD LIBRARY MODULES")
print("-" * 70)
test_import('os', True, "Operating system interface")
test_import('sys', True, "System-specific parameters")
test_import('logging', True, "Logging facility")
test_import('threading', True, "Thread-based parallelism")
test_import('time', True, "Time access and conversions")
test_import('pathlib', True, "Object-oriented filesystem paths")
test_import('subprocess', True, "Subprocess management")
test_import('signal', True, "Signal handling")
test_import('random', True, "Random number generation")
test_import('collections', True, "Container datatypes")
test_import('enum', True, "Enumeration types")
test_import('dataclasses', True, "Data classes")
print()

print("2. CORE DEPENDENCIES (REQUIRED)")
print("-" * 70)
test_import('pygame', True, "Multi-channel audio (pygame-ce)")
test_import('numpy', True, "Numerical computing")
test_import('flask', True, "Web framework for REST API")
test_import('flask_cors', True, "CORS support for Flask")
print()

print("3. AUDIO PROCESSING (REQUIRED FOR PITCH SHIFTING)")
print("-" * 70)
librosa_ok = test_import('librosa', False, "Audio analysis and pitch shifting")
soundfile_ok = test_import('soundfile', False, "Audio file I/O")
scipy_ok = test_import('scipy', False, "Scientific computing")
print()

print("4. HARDWARE DEPENDENCIES (RASPBERRY PI ONLY)")
print("-" * 70)
test_import('RPi.GPIO', False, "Raspberry Pi GPIO (mocked on non-Pi)")
test_import('pulsectl', False, "PulseAudio control (Linux only)")
test_import('pyalsaaudio', False, "ALSA audio control (Linux only)")
print()

print("5. PROJECT MODULES")
print("-" * 70)

# Install mock GPIO first
try:
    from mock_gpio import install_mock_gpio
    install_mock_gpio()
    print("Mock GPIO installed for testing")
except Exception as e:
    print(f"Warning: Could not install mock GPIO: {e}")

test_import('config', True, "Configuration settings")
test_import('mock_gpio', True, "Mock GPIO for development")
test_import('gpio_controller', True, "GPIO button controller")
test_import('audio_mixer', True, "Audio mixing system")
test_import('surround_controller', True, "5.1 surround sound controller")
test_import('api_server', True, "Flask REST API server")
test_import('ambient_manager', True, "Ambient audio manager")
test_import('bluetooth_audio', True, "Bluetooth audio handler")
test_import('pitch_shifter', True, "Pitch shifting engine")
test_import('main', True, "Main application")
print()

# Summary
print("="*70)
print("SUMMARY")
print("="*70)
print(f"✅ Successful imports: {len(results['success'])}")
print(f"⚠️  Optional (missing):  {len(results['optional_missing'])}")
print(f"❌ Failed imports:     {len(results['failed'])}")
print()

if results['success']:
    print("✅ SUCCESSFUL IMPORTS:")
    for module, desc in results['success']:
        print(f"   • {module:25s} - {desc}")
    print()

if results['optional_missing']:
    print("⚠️  OPTIONAL MODULES (NOT INSTALLED):")
    for module, desc in results['optional_missing']:
        print(f"   • {module:25s} - {desc}")
    print()
    print("   Note: These are optional. Install with:")
    print("   pip install librosa soundfile scipy")
    print()

if results['failed']:
    print("❌ FAILED IMPORTS:")
    for module, error, desc in results['failed']:
        print(f"   • {module:25s} - {desc}")
        print(f"     Error: {error}")
    print()
    print("   Fix by running:")
    print("   pip install -r requirements.txt")
    print()

# Check for specific issues
print("="*70)
print("DIAGNOSTIC CHECKS")
print("="*70)

# Check if pygame-ce is installed vs regular pygame
try:
    import pygame
    print(f"✅ pygame version: {pygame.version.ver}")

    # Check if pygame-ce is installed by checking package metadata
    try:
        import importlib.metadata
        dist_name = importlib.metadata.distribution('pygame-ce')
        print("   ✅ Using pygame-ce (Community Edition) - GOOD!")
    except importlib.metadata.PackageNotFoundError:
        print("   ⚠️  Using standard pygame (not pygame-ce)")
        print("   Recommended: Run scripts/FIX_PYGAME.cmd")
except:
    print("❌ pygame not available")

print()

# Check pitch shifting availability
if librosa_ok and soundfile_ok and scipy_ok:
    print("✅ Pitch shifting AVAILABLE")
    print("   • Engine sounds will pitch-shift with speed")
    print("   • Mario Kart-style effects enabled")
else:
    print("⚠️  Pitch shifting NOT AVAILABLE")
    print("   • Engine sounds will not pitch-shift")
    print("   • Install: pip install librosa soundfile scipy")

print()

# Check for config file
config_path = Path(__file__).parent.parent / 'src' / 'config.py'
if config_path.exists():
    print(f"✅ Config file found: {config_path}")
else:
    print(f"❌ Config file missing: {config_path}")

print()

# Check audio directories
audio_dir = Path(__file__).parent.parent / 'audio'
subdirs = ['music', 'sfx', 'ambient', 'voice']
print("📁 Audio directories:")
for subdir in subdirs:
    path = audio_dir / subdir
    if path.exists():
        file_count = len(list(path.glob('*.*')))
        print(f"   ✅ {subdir:10s} - {file_count} files")
    else:
        print(f"   ⚠️  {subdir:10s} - directory missing")

print()
print("="*70)
print("TEST COMPLETE")
print("="*70)

# Exit with error code if any required modules failed
if results['failed']:
    print("\n❌ Some required modules failed to import!")
    print("Fix issues above before running the application.")
    sys.exit(1)
else:
    print("\n✅ All required modules imported successfully!")
    print("System is ready to run.")
    sys.exit(0)
