#!/usr/bin/env python3
"""Example client to test the real estate image analyzer API"""

import requests
import json
import sys

API_URL = "http://localhost:5000"


def analyzeBatchImages(imagePaths):
    """Analyze multiple images"""
    files = [('images', open(path, 'rb')) for path in imagePaths]
    
    try:
        response = requests.post(f"{API_URL}/analyze-images", files=files)
        response.raise_for_status()
        
        result = response.json()
        
        print(f"\n{'='*80}")
        print(f"Batch Analysis Results")
        print(f"{'='*80}")
        print(f"Total Images: {result['totalImages']}")
        print(f"Processed Successfully: {result['processedSuccessfully']}")
        print(f"{'='*80}\n")
        
        for idx, item in enumerate(result['results'], 1):
            print(f"\n{idx}. {item['filename']}")
            print(f"   Type: {item.get('imageType', 'N/A')}")
            print(f"\n   Description:")
            print(f"   {item.get('description', 'N/A')}")
            print(f"\n   Alt Tag:")
            print(f"   {item.get('altTag', 'N/A')}")
            print(f"\n   Status: {item['status']}")
            print(f"   {'-'*76}")
        
        return result
    
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")
        return None
    finally:
        for _, file in files:
            file.close()


def analyzeSingleImage(imagePath):
    """Analyze a single image"""
    with open(imagePath, 'rb') as f:
        files = {'image': f}
        
        try:
            response = requests.post(f"{API_URL}/analyze-single", files=files)
            response.raise_for_status()
            
            result = response.json()
            
            print(f"\n{'='*80}")
            print(f"Single Image Analysis")
            print(f"{'='*80}")
            print(f"Filename: {result['filename']}")
            print(f"Type: {result['imageType']}")
            print(f"\nDescription:")
            print(f"{result['description']}")
            print(f"\nAlt Tag:")
            print(f"{result['altTag']}")
            print(f"{'='*80}\n")
            
            return result
        
        except requests.exceptions.RequestException as e:
            print(f"Error: {e}")
            return None


def checkHealth():
    """Check API health"""
    try:
        response = requests.get(f"{API_URL}/health")
        response.raise_for_status()
        print(f"✓ API is healthy: {response.json()}")
        return True
    except requests.exceptions.RequestException as e:
        print(f"✗ API health check failed: {e}")
        return False


if __name__ == "__main__":
    print("Real Estate Image Analyzer - Example Client\n")
    
    # Check API health
    if not checkHealth():
        print("\nPlease ensure the API is running on port 5000")
        sys.exit(1)
    
    # Example usage
    print("\nExample 1: Batch Analysis")
    print("Usage: python example_client.py batch image1.jpg image2.jpg image3.jpg")
    
    print("\nExample 2: Single Analysis")
    print("Usage: python example_client.py single image.jpg")
    
    if len(sys.argv) > 2:
        mode = sys.argv[1]
        
        if mode == "batch":
            imagePaths = sys.argv[2:]
            analyzeBatchImages(imagePaths)
        elif mode == "single":
            imagePath = sys.argv[2]
            analyzeSingleImage(imagePath)
        else:
            print(f"Unknown mode: {mode}")
    else:
        print("\nNo images provided. Please specify mode and image paths.")


