#!/usr/bin/env python3
"""Batch process images in the examples folder"""

import os
import base64
import json
import glob
from pathlib import Path
import openai

openaiApiKey = os.getenv('OPENAI_API_KEY')
if not openaiApiKey:
    print("Error: OPENAI_API_KEY environment variable not set")
    print("Please set it: export OPENAI_API_KEY='your-key-here'")
    exit(1)

openai.api_key = openaiApiKey


def encodeImage(imagePath):
    """Encode image to base64"""
    with open(imagePath, "rb") as imageFile:
        return base64.b64encode(imageFile.read()).decode('utf-8')


def classifyImageType(imageBase64):
    """Classify if image is interior or exterior"""
    classifyPrompt = """Analyze this property image and classify it as either 'interior' or 'exterior'.
    Respond with ONLY one word: either 'interior' or 'exterior'."""
    
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": classifyPrompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{imageBase64}",
                                "detail": "low"
                            }
                        }
                    ]
                }
            ],
            max_tokens=10
        )
        
        imageType = response.choices[0].message.content.strip().lower()
        return imageType if imageType in ['interior', 'exterior'] else 'interior'
    
    except Exception as e:
        print(f"Error classifying image: {str(e)}")
        return 'interior'


def generateRealEstateDescription(imageBase64, imageType="interior"):
    """Generate detailed real estate description using GPT-4 Vision"""
    
    realEstatePrompt = f"""You are a professional real estate photographer and copywriter with 15+ years of experience. 
    Analyze this {imageType} property image and provide a detailed, engaging description.
    
    Focus on:
    - Architectural features and design elements
    - Materials, finishes, and quality indicators
    - Spatial characteristics (e.g., high ceilings, open concept, natural light)
    - Color palette and ambiance
    - Notable amenities or unique selling points
    - Condition and maintenance level
    - Style (modern, traditional, contemporary, etc.)
    
    Write in a professional yet inviting tone that appeals to potential buyers.
    Be specific and descriptive - avoid generic phrases like "nice home" or "beautiful property".
    Aim for 3-4 detailed sentences that paint a vivid picture.
    """
    
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": realEstatePrompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{imageBase64}",
                                "detail": "high"
                            }
                        }
                    ]
                }
            ],
            max_tokens=500
        )
        
        return response.choices[0].message.content.strip()
    
    except Exception as e:
        print(f"Error generating description: {str(e)}")
        return None


def generateSeoAltTag(imageBase64, detailedDescription):
    """Generate SEO-optimized alt tag following best practices"""
    
    altTagPrompt = f"""Based on this image and its detailed description, create an SEO-optimized alt tag.

    Detailed Description: {detailedDescription}

    Alt Tag Best Practices:
    - Keep it under 125 characters
    - Be descriptive and specific
    - Include key features but avoid keyword stuffing
    - Use natural language
    - Focus on what's actually visible in the image
    - Include room type, style, and 1-2 standout features
    - Omit phrases like "image of" or "picture of"
    
    Examples of good alt tags:
    - "Modern kitchen with white quartz countertops and stainless steel appliances"
    - "Spacious master bedroom featuring hardwood floors and vaulted ceilings"
    - "Contemporary living room with floor-to-ceiling windows and city views"
    
    Provide ONLY the alt tag text, no additional explanation.
    """
    
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": altTagPrompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{imageBase64}",
                                "detail": "low"
                            }
                        }
                    ]
                }
            ],
            max_tokens=100
        )
        
        altTag = response.choices[0].message.content.strip()
        
        # Ensure alt tag doesn't exceed 125 characters
        if len(altTag) > 125:
            altTag = altTag[:122] + "..."
            
        return altTag
    
    except Exception as e:
        print(f"Error generating alt tag: {str(e)}")
        return None


def processImages(folderPath):
    """Process all images in the folder"""
    imageFiles = glob.glob(os.path.join(folderPath, "*.jpg")) + \
                 glob.glob(os.path.join(folderPath, "*.jpeg")) + \
                 glob.glob(os.path.join(folderPath, "*.png"))
    
    if not imageFiles:
        print(f"No images found in {folderPath}")
        return
    
    print(f"\n{'='*100}")
    print(f"Real Estate Image Batch Analysis")
    print(f"{'='*100}")
    print(f"Processing {len(imageFiles)} image(s) from: {folderPath}\n")
    
    results = []
    
    for idx, imagePath in enumerate(imageFiles, 1):
        filename = os.path.basename(imagePath)
        print(f"\n[{idx}/{len(imageFiles)}] Processing: {filename}")
        print(f"{'-'*100}")
        
        try:
            # Encode image
            imageBase64 = encodeImage(imagePath)
            
            # Classify image type
            print("  → Classifying image type...")
            imageType = classifyImageType(imageBase64)
            print(f"  ✓ Type: {imageType.upper()}")
            
            # Generate description
            print("  → Generating detailed description...")
            description = generateRealEstateDescription(imageBase64, imageType)
            
            # Generate alt tag
            print("  → Creating SEO alt tag...")
            altTag = generateSeoAltTag(imageBase64, description)
            
            result = {
                "filename": filename,
                "imageType": imageType,
                "description": description,
                "altTag": altTag
            }
            
            results.append(result)
            
            # Display results
            print(f"\n  📝 DESCRIPTION:")
            print(f"  {description}\n")
            print(f"  🏷️  ALT TAG:")
            print(f"  {altTag}\n")
            
        except Exception as e:
            print(f"  ✗ Error: {str(e)}")
            results.append({
                "filename": filename,
                "error": str(e)
            })
    
    # Save results to JSON
    outputFile = os.path.join(folderPath, "analysis_results.json")
    with open(outputFile, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n{'='*100}")
    print(f"✓ Batch processing complete!")
    print(f"  Total processed: {len(results)}")
    print(f"  Results saved to: {outputFile}")
    print(f"{'='*100}\n")
    
    return results


if __name__ == "__main__":
    examplesFolder = os.path.join(os.path.dirname(__file__), "examples")
    
    if not os.path.exists(examplesFolder):
        print(f"Error: Examples folder not found at {examplesFolder}")
        exit(1)
    
    processImages(examplesFolder)

