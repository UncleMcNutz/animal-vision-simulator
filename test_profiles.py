"""
Quick test script to verify all animal profiles work correctly.
"""

from animal_profiles import list_animals, get_profile
from vision_processor import VisionProcessor
from PIL import Image
import numpy as np

def test_all_animals():
    """Test that all animal profiles can process a test image."""
    
    # Create a simple test image
    test_img = Image.new('RGB', (100, 100), color='red')
    
    animals = list_animals()
    print(f"Testing {len(animals)} animal profiles...")
    print("=" * 50)
    
    passed = 0
    failed = []
    
    for animal in animals:
        try:
            profile = get_profile(animal.lower())
            processor = VisionProcessor(profile)
            result = processor.process(test_img)
            
            # Verify result is valid
            assert isinstance(result, Image.Image)
            assert result.size == test_img.size
            
            print(f"✓ {animal:15} - OK")
            passed += 1
            
        except Exception as e:
            print(f"✗ {animal:15} - FAILED: {e}")
            failed.append((animal, str(e)))
    
    print("=" * 50)
    print(f"\nResults: {passed}/{len(animals)} passed")
    
    if failed:
        print("\n❌ Failed profiles:")
        for animal, error in failed:
            print(f"  - {animal}: {error}")
        return False
    else:
        print("\n✅ All profiles working correctly!")
        return True

if __name__ == "__main__":
    success = test_all_animals()
    exit(0 if success else 1)
