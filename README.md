# Product APIs Backend Application

A Flask-based REST API application for managing electronics product data with filtering, pagination, database operations, and media generation capabilities.

## Features

- **Step 1-4**: Product listing with date/brand filters and pagination
- **Step 5**: Multi-API data merging
- **Step 6**: SQLite database integration
- **Step 7**: Full CRUD operations
- **Step 8**: Excel export functionality
- **Step 9**: Video generation from product images

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Initialize database
python init_db.py
python populate_db.py

# Run application
python app.py
```

Visit `http://127.0.0.1:5000/` for API documentation.

## Project Structure

```
vishesh-solution/
├── app.py              # Main application (577 lines)
├── init_db.py          # Database initialization
├── populate_db.py      # Database seeding
├── schema.sql          # Database schema
├── seed_data.sql       # Sample data
├── requirements.txt    # Python dependencies
├── SETUP.md           # Detailed setup instructions
└── product_data.db    # SQLite database
```

## Requirements

- Python 3.8+
- FFmpeg (for video generation)
- See `requirements.txt` for Python packages

## Documentation

For detailed setup instructions, see [SETUP.md](SETUP.md)

For API specifications, see the main [README.md](../README.md)