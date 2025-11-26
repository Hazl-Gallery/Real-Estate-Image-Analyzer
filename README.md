# Real Estate Image Analyzer API

FastAPI backend API with Swagger UI that uses AI to generate detailed descriptions and SEO-optimized alt tags for real estate property photos.

## Features

- **Batch Processing**: Analyze multiple images in one request
- **AI-Powered Descriptions**: Detailed, professional property descriptions using GPT-4 Vision
- **Real Estate Expertise**: Specialized prompts for interior and exterior property analysis
- **SEO Alt Tags**: Generates optimized alt tags following best practices (under 125 characters)
- **Auto Classification**: Automatically detects interior vs exterior shots
- **Interactive API Documentation**: Built-in Swagger UI for easy testing and integration
- **FastAPI Framework**: High performance async API with automatic validation

## API Endpoints

All endpoints are documented with interactive examples in Swagger UI at `/docs`

### 1. Health Check
```
GET /health
```

Returns the health status of the API.

**Response:**
```json
{
  "status": "healthy",
  "service": "real-estate-image-analyzer"
}
```

### 2. Analyze Single Image
```
POST /analyze-single
Content-Type: multipart/form-data
```

**Parameters:**
- `image`: Single image file (PNG, JPG, JPEG, WebP, HEIC)

**Response:**
```json
{
  "filename": "kitchen.jpg",
  "imageType": "interior",
  "description": "This stunning modern kitchen showcases premium white quartz countertops paired with custom shaker-style cabinetry in a soft dove gray finish. The space features top-of-the-line stainless steel appliances, including a professional-grade gas range, and is bathed in natural light from large windows.",
  "altTag": "Modern kitchen with white quartz countertops, gray cabinets, and stainless appliances",
  "status": "success"
}
```

### 3. Analyze Batch Images
```
POST /analyze-images
Content-Type: multipart/form-data
```

**Parameters:**
- `images`: Multiple image files

**Response:**
```json
{
  "totalImages": 3,
  "processedSuccessfully": 3,
  "results": [
    {
      "filename": "kitchen.jpg",
      "imageType": "interior",
      "description": "This stunning modern kitchen showcases premium white quartz countertops...",
      "altTag": "Modern kitchen with white quartz countertops, gray cabinets, and stainless appliances",
      "status": "success"
    },
    {
      "filename": "bedroom.jpg",
      "imageType": "interior",
      "description": "A spacious master bedroom with vaulted ceilings...",
      "altTag": "Spacious master bedroom featuring hardwood floors and vaulted ceilings",
      "status": "success"
    }
  ]
}
```

## Quick Start

### Access API Documentation

Once the server is running, access the interactive Swagger UI documentation at:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

### Web UI

A modern drag-and-drop web interface is available at the root URL for easy testing:

- **URL**: `http://localhost:8000/`
- Upload property images via drag-and-drop or file browser
- Analyze batch images and view results in a gallery
- Click any processed image to see full details (type, description, alt tag)
- No CORS configuration needed - UI and API share the same origin

## Setup & Deployment

### Development

For local development, run directly with Python:

1. **Install Dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set Environment Variables:**

Create a `.env` file in the project root:
```bash
OPENAI_API_KEY=your_openai_api_key_here
PORT=8000
```

3. **Start Server:**
```bash
python app.py
```

**Access:**
- Web UI: `http://localhost:8000/`
- API Docs: `http://localhost:8000/docs`

### Production Deployment (Docker)

#### Prerequisites

Create a `.env` file in the project root:
```bash
OPENAI_API_KEY=your_actual_api_key_here
PORT=8000
```

#### Using Docker Compose (Recommended)

```bash
# Build and start
docker-compose up --build -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

**Features:**
- 4 workers for concurrent request handling
- Health checks with auto-restart
- Optimized uvicorn configuration
- Persistent uploads volume

#### Manual Docker Build

```bash
# Build image
docker build -t real-estate-analyzer .

# Run container
docker run -d \
  --name real-estate-analyzer \
  -p 8000:8000 \
  -e OPENAI_API_KEY=your_key \
  -v $(pwd)/uploads:/app/uploads \
  real-estate-analyzer

# View logs
docker logs -f real-estate-analyzer

# Stop and remove
docker stop real-estate-analyzer && docker rm real-estate-analyzer
```

**Access:**
- Web UI: `http://localhost:8000/`
- API Docs: `http://localhost:8000/docs`

### API Usage Examples

- **Health check:**
  ```bash
  curl http://localhost:8000/health
  ```
- **Analyze single image:**
  ```bash
  curl -X POST http://localhost:8000/analyze-single \
    -F "image=@/path/to/image.jpg"
  ```
- **Analyze multiple images:**
  ```bash
  curl -X POST http://localhost:8000/analyze-images \
    -F "images=@/path/to/image1.jpg" \
    -F "images=@/path/to/image2.jpg"
  ```

## Supported Image Formats

- PNG (.png)
- JPEG (.jpg, .jpeg)
- WebP (.webp)
- HEIC (.heic)

## Configuration

- `MAX_FILE_SIZE`: 50MB per file (adjust in app.py)
- `MAX_IMAGES_PER_REQUEST`: 5 images maximum per API call (adjust in app.py)
- `PORT`: 8000 (configurable via environment variable)
- `WORKERS`: 4 workers in production (adjust in Dockerfile)
- `OPENAI_API_KEY`: Required environment variable

## Example Usage

### Using Swagger UI (Recommended)

1. Navigate to `http://localhost:8000/docs`
2. Click on any endpoint to expand it
3. Click "Try it out"
4. Upload your images and click "Execute"
5. View the response below

### Using cURL

**Analyze Multiple Images:**
```bash
curl -X POST http://localhost:8000/analyze-images \
  -F "images=@kitchen.jpg" \
  -F "images=@bedroom.jpg" \
  -F "images=@exterior.jpg"
```

**Analyze Single Image:**
```bash
curl -X POST http://localhost:8000/analyze-single \
  -F "image=@kitchen.jpg"
```

**Health Check:**
```bash
curl http://localhost:8000/health
```

### Using Python

```python
import requests

# Batch analysis
files = [
    ('images', open('kitchen.jpg', 'rb')),
    ('images', open('bedroom.jpg', 'rb'))
]
response = requests.post('http://localhost:8000/analyze-images', files=files)
print(response.json())

# Single image analysis
with open('kitchen.jpg', 'rb') as f:
    files = {'image': f}
    response = requests.post('http://localhost:8000/analyze-single', files=files)
    print(response.json())
```

## Docker Management

### Useful Commands

```bash
# Check running containers
docker ps

# View logs
docker-compose logs -f

# Rebuild after code changes
docker-compose up --build -d

# Stop and remove containers
docker-compose down

# Remove volumes
docker-compose down -v

# Check health status
docker inspect --format='{{.State.Health.Status}}' real-estate-analyzer-prod

# Restart container
docker-compose restart
```

