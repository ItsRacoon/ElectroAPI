# Product APIs Backend Application - Setup Guide

## Prerequisites

- **Python 3.8+**
- **pip** (Python package installer)
- **FFmpeg** (Required for Step 9: Video Conversion)
  - Windows: Download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to PATH
  - macOS: `brew install ffmpeg`
  - Linux: `sudo apt install ffmpeg`

## Installation

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd product-apis/vishesh-solution
```

### 2. Create Virtual Environment (Recommended)
```bash
python -m venv venv

# Windows
.\venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Initialize Database
```bash
# Windows (PowerShell)
Get-Content schema.sql | sqlite3 product_data.db
Get-Content seed_data.sql | sqlite3 product_data.db

# macOS/Linux
sqlite3 product_data.db < schema.sql
sqlite3 product_data.db < seed_data.sql
```

Alternatively, use the provided scripts:
```bash
python init_db.py
python populate_db.py
```

## Running the Application

### Start the Flask Server
```bash
python app.py
```

The API will be available at `http://127.0.0.1:5000/`

## API Endpoints

- `GET /` - API information
- `GET /step1` - List all products
- `GET /step2` - Filter by release date
- `GET /step3` - Filter by brand
- `GET /step4` - Pagination support
- `GET /step5` - Merged API data
- `GET /step6` - Database queries
- `POST /step7/create` - Create product
- `PUT /step7/update/<id>` - Update product
- `DELETE /step7/delete/<id>` - Delete product
- `GET /step8` - Export to Excel
- `GET /step9` - Generate video from images

## Testing

Test endpoints using curl, Postman, or your browser:

```bash
# Example: Get all products
curl http://127.0.0.1:5000/step1

# Example: Filter by date and brand
curl "http://127.0.0.1:5000/step3?release_date_start=2024-01-01&brands=Quantum"

# Example: Pagination
curl "http://127.0.0.1:5000/step4?page_size=10&page_number=1"
```

## Notes

- Step 9 requires FFmpeg to be properly installed and accessible
- Database file `product_data.db` is created automatically during setup
- All endpoints return JSON responses except Step 8 (Excel) and Step 9 (Video)