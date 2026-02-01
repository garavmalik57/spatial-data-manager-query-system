# Gun Coordinate Database Management System

A web-based database management system for storing, visualizing, and querying 3D coordinate data for firearms. This project was developed as part of a DBMS (Database Management Systems) course project.

## Features

- **CSV File Upload**: Upload gun coordinate data in CSV format (X, Y, Z coordinates)
- **3D Visualization**: Interactive 3D point cloud visualization using Three.js
- **SQL Query Interface**: Execute custom SQL queries on uploaded gun data
- **RESTful API**: Django REST API for managing gun data
- **Database Management**: SQLite database with dynamic table creation for each uploaded gun

## Technology Stack

**Backend**: Django 5.2.5, SQLite  
**Frontend**: HTML5/CSS3, JavaScript (ES6+), Three.js

## Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd DBMS_Project
   ```

2. **Create and activate virtual environment** (recommended)
   ```bash
   python -m venv venv
   # Windows: venv\Scripts\activate
   # Linux/Mac: source venv/bin/activate
   ```

3. **Install dependencies and setup**
   ```bash
   cd backend
   pip install django
   python manage.py migrate
   ```

4. **Start the development server**
   ```bash
   python manage.py runserver
   ```

5. **Access the application**
   - Frontend: Open `index.html` in your web browser
   - API: `http://localhost:8000/api/`
   - Admin: `http://localhost:8000/admin/` (optional)

## Usage

### Uploading Gun Data
1. Navigate to the main page (`index.html`)
2. Enter a gun name and select a CSV file (format: X, Y, Z per row)
3. Click "Upload" - the system will create a temporary SQL table for querying

### Viewing Gun Data
1. Click on any gun from the list on the main page
2. View gun information, statistics, and interactive 3D visualization
3. Click the 3D viewer to load the point cloud and use mouse drag to rotate

### SQL Query Interface
1. Scroll to the "SQL Query Interface" section on the main page
2. Click "Load Available Tables" to see all uploaded guns and their table names
3. Enter a SQL SELECT query, for example:
   ```sql
   SELECT * FROM gun_1_AK47 WHERE x > 0 AND y > 0 AND z < 0
   SELECT COUNT(*) FROM gun_2_M44 WHERE x BETWEEN -1 AND 1
   SELECT x, y, z FROM gun_3_870 LIMIT 100
   ```
4. Click "Execute Query" to see results in a formatted table

**Note**: Only SELECT queries are allowed for security reasons.

## API Endpoints

- `GET /api/guns/` - List all uploaded guns
- `POST /api/guns/upload/` - Upload a new gun CSV file
- `GET /api/guns/{id}/coordinates/` - Get coordinates for a specific gun
- `POST /api/sql/query/` - Execute a SQL query
- `GET /api/sql/tables/` - List all available tables
- `GET /api/sql/test/` - Test SQL connection

## CSV File Format

CSV files should contain coordinate data with the following format:

```csv
x,y,z
1.0,2.0,3.0
4.0,5.0,6.0
```

- Columns: X coordinate, Y coordinate, Z coordinate
- Header row is optional (will be skipped if present)

## Database Schema

### GunUpload Model
- `id`: Primary key (auto-increment)
- `name`: Gun name (CharField, max 255 chars)
- `file`: Uploaded CSV file (FileField)
- `uploaded_at`: Timestamp of upload (DateTimeField, auto-created)

### Dynamic Tables
Each uploaded gun creates a temporary SQL table: `gun_{id}_{sanitized_name}`

**Table structure:**
- `id`: INTEGER PRIMARY KEY
- `x`: REAL (X coordinate)
- `y`: REAL (Y coordinate)
- `z`: REAL (Z coordinate)

## Project Structure

```
DBMS_Project/
├── backend/              # Django backend application
│   ├── backend/         # Django project settings
│   ├── guns/            # Guns app (models, views, urls)
│   ├── media/           # Uploaded CSV files
│   ├── db.sqlite3       # SQLite database
│   └── manage.py        # Django management script
├── index.html           # Main landing page
├── gun.html             # Gun details and visualization page
├── style.css            # Stylesheet
└── README.md            # This file
```

## Development

**Running Tests:**
```bash
cd backend
python manage.py test
```

**Creating Migrations:**
```bash
python manage.py makemigrations
python manage.py migrate
```

## Security Notes

- Only SELECT queries are allowed to prevent data modification
- CSRF protection is disabled for API endpoints (consider enabling for production)
- File uploads are restricted to CSV files only
- Table names are sanitized to prevent SQL injection

## License

This project is developed for educational purposes as part of a DBMS course.
