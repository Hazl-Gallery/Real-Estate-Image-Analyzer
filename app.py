import os
import base64
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import openai
from typing import List, Optional
import logging
from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Real Estate Image Analyzer API",
    description="AI-powered API for generating detailed descriptions and SEO-optimized alt tags for real estate property photos",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

app.mount("/static", StaticFiles(directory="static"), name="static")

UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp', 'heic'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB max
MAX_IMAGES_PER_REQUEST = 5

load_dotenv()
openaiApiKey = os.getenv('OPENAI_API_KEY')
if not openaiApiKey:
    logger.warning("OPENAI_API_KEY not set")
    
openai.api_key = openaiApiKey

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


class HealthResponse(BaseModel):
    status: str
    service: str


class ImageAnalysisResult(BaseModel):
    filename: str
    imageType: Optional[str] = None
    description: Optional[str] = None
    altTag: Optional[str] = None
    status: str
    error: Optional[str] = None


class BatchAnalysisResponse(BaseModel):
    totalImages: int
    processedSuccessfully: int
    results: List[ImageAnalysisResult]


def allowedFile(filename: str) -> bool:
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def serveUi():
    """Serve the demo UI"""
    indexPath = os.path.join("static", "index.html")
    if not os.path.exists(indexPath):
        raise HTTPException(status_code=404, detail="UI not found")
    return FileResponse(indexPath)


def encodeImage(imagePath: str) -> str:
    """Encode image to base64"""
    with open(imagePath, "rb") as imageFile:
        return base64.b64encode(imageFile.read()).decode('utf-8')


async def saveUploadFile(file: UploadFile, filepath: str):
    """Save uploaded file to disk"""
    contents = await file.read()
    with open(filepath, 'wb') as f:
        f.write(contents)


def generateRealEstateDescription(imageBase64: str, imageType: str = "interior") -> Optional[str]:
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
        logger.error(f"Error generating description: {str(e)}")
        return None


def generateSeoAltTag(imageBase64: str, detailedDescription: str) -> Optional[str]:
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
        logger.error(f"Error generating alt tag: {str(e)}")
        return None


def classifyImageType(imageBase64: str) -> str:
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
        logger.error(f"Error classifying image: {str(e)}")
        return 'interior'


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def healthCheck():
    """Health check endpoint"""
    return HealthResponse(status="healthy", service="real-estate-image-analyzer")


@app.post("/analyze-images", response_model=BatchAnalysisResponse, tags=["Image Analysis"])
async def analyzeImages(images: List[UploadFile] = File(..., description="Multiple image files to analyze (max 5)")):
    """
    Analyze batch of real estate images and generate descriptions
    
    - **images**: Upload multiple image files (PNG, JPG, JPEG, WebP, HEIC) - maximum 5 images per request
    - Returns detailed descriptions, SEO alt tags, and interior/exterior classification for each image
    """
    
    if not images or len(images) == 0:
        raise HTTPException(status_code=400, detail="No images provided")
    
    if len(images) > MAX_IMAGES_PER_REQUEST:
        raise HTTPException(status_code=400, detail=f"Maximum {MAX_IMAGES_PER_REQUEST} images allowed per request")
    
    results = []
    
    for idx, file in enumerate(images):
        if file.filename and allowedFile(file.filename):
            try:
                filename = file.filename.replace(" ", "_")
                filepath = os.path.join(UPLOAD_FOLDER, f"{idx}_{filename}")
                
                await saveUploadFile(file, filepath)
                
                logger.info(f"Processing image {idx + 1}/{len(images)}: {filename}")
                
                imageBase64 = encodeImage(filepath)
                
                # Classify image type
                imageType = classifyImageType(imageBase64)
                
                # Generate detailed description
                description = generateRealEstateDescription(imageBase64, imageType)
                
                # Generate SEO alt tag
                altTag = generateSeoAltTag(imageBase64, description)
                
                results.append(ImageAnalysisResult(
                    filename=filename,
                    imageType=imageType,
                    description=description,
                    altTag=altTag,
                    status="success"
                ))
                
                # Clean up uploaded file
                os.remove(filepath)
                
            except Exception as e:
                logger.error(f"Error processing {file.filename}: {str(e)}")
                results.append(ImageAnalysisResult(
                    filename=file.filename,
                    status="error",
                    error=str(e)
                ))
        else:
            results.append(ImageAnalysisResult(
                filename=file.filename or "unknown",
                status="error",
                error="Invalid file type"
            ))
    
    return BatchAnalysisResponse(
        totalImages=len(images),
        processedSuccessfully=sum(1 for r in results if r.status == "success"),
        results=results
    )


@app.post("/analyze-single", response_model=ImageAnalysisResult, tags=["Image Analysis"])
async def analyzeSingle(image: UploadFile = File(..., description="Single image file to analyze")):
    """
    Analyze a single real estate image
    
    - **image**: Upload a single image file (PNG, JPG, JPEG, WebP, HEIC)
    - Returns detailed description, SEO alt tag, and interior/exterior classification
    """
    
    if not image.filename:
        raise HTTPException(status_code=400, detail="No image selected")
    
    if not allowedFile(image.filename):
        raise HTTPException(status_code=400, detail="Invalid file type")
    
    try:
        filename = image.filename.replace(" ", "_")
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        
        await saveUploadFile(image, filepath)
        
        imageBase64 = encodeImage(filepath)
        
        imageType = classifyImageType(imageBase64)
        description = generateRealEstateDescription(imageBase64, imageType)
        altTag = generateSeoAltTag(imageBase64, description)
        
        os.remove(filepath)
        
        return ImageAnalysisResult(
            filename=filename,
            imageType=imageType,
            description=description,
            altTag=altTag,
            status="success"
        )
        
    except Exception as e:
        logger.error(f"Error processing image: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == '__main__':
    import uvicorn
    port = int(os.getenv('PORT', 8000))
    uvicorn.run(app, host='0.0.0.0', port=port)
