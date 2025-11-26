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

## Setup & Deployment

### Local Development

1. **Install Dependencies:**
```bash
pip install -r requirements.txt
```

2. **Set Environment Variables:**

Create a `.env` file in the project root:
```bash
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=your_openai_api_key_here
PORT=8000
```

3. **Run Locally:**
```bash
python app.py
# API will be available at http://localhost:8000
# Swagger UI at http://localhost:8000/docs
```

### Docker Deployment

#### Development Environment

Development mode with hot-reload enabled for code changes:

**Step 1: Create .env file**
```bash
# Copy the example .env file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=your_actual_api_key_here
```

**Step 2: Run with Docker Compose**

Docker Compose will automatically read the `.env` file:

```bash
# Build and run with docker-compose
docker-compose -f docker-compose.dev.yml up --build

# Or run in detached mode
docker-compose -f docker-compose.dev.yml up -d --build

# View logs
docker-compose -f docker-compose.dev.yml logs -f

# Stop the service
docker-compose -f docker-compose.dev.yml down
```

**Features in Dev Mode:**
- Hot-reload: Code changes automatically restart the server
- Volume mounting: Local `app.py` is mounted into container
- Interactive debugging

#### Production Environment

Production mode with optimized settings and multiple workers:

**Step 1: Create .env file**
```bash
# Copy the example .env file
cp .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=your_actual_api_key_here
```

**Step 2: Run with Docker Compose**

Docker Compose will automatically read the `.env` file:

```bash
# Build and run with docker-compose
docker-compose up --build -d

# View logs
docker-compose logs -f

# Stop the service
docker-compose down
```

**Features in Production Mode:**
- Multiple workers (4) for better performance
- Automatic restart on failure
- Health checks enabled
- Optimized for stability

**Note:** Docker Compose automatically reads the `.env` file from the project root. Make sure to create this file before running any docker-compose commands.

#### Manual Docker Build & Run

```bash
# Build the image
docker build -t real-estate-analyzer .

# Run the container
docker run -d \
  --name real-estate-analyzer \
  -p 8000:8000 \
  -e OPENAI_API_KEY=your_key \
  -v $(pwd)/uploads:/app/uploads \
  real-estate-analyzer

# View logs
docker logs -f real-estate-analyzer

# Stop container
docker stop real-estate-analyzer
docker rm real-estate-analyzer
```

## Supported Image Formats

- PNG (.png)
- JPEG (.jpg, .jpeg)
- WebP (.webp)
- HEIC (.heic)

## Configuration

- `MAX_FILE_SIZE`: 50MB per file (adjust in app.py)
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

# View container logs
docker-compose logs -f

# Rebuild after code changes (dev)
docker-compose -f docker-compose.dev.yml up --build

# Rebuild after code changes (prod)
docker-compose up --build

# Stop and remove containers
docker-compose down

# Remove volumes as well
docker-compose down -v

# Check health status
docker inspect --format='{{.State.Health.Status}}' real-estate-analyzer-prod
```


