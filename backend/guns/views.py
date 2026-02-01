from __future__ import annotations

import csv
import sqlite3
from io import TextIOWrapper
from typing import Any, Dict, List

from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_http_methods
from django.db import connection

from .models import GunUpload


@csrf_exempt
@require_http_methods(["POST"]) 
def upload_gun(request: HttpRequest) -> JsonResponse:
    name = request.POST.get("name")
    file = request.FILES.get("file")

    if not name or not file:
        return JsonResponse({"detail": "'name' and 'file' are required."}, status=400)

    if not file.name.lower().endswith('.csv'):
        return JsonResponse({"detail": "Only CSV files are allowed."}, status=400)

    gun = GunUpload.objects.create(name=name, file=file)
    return JsonResponse({
        "id": gun.id,
        "name": gun.name,
        "file": gun.file.url,
        "uploaded_at": gun.uploaded_at.isoformat(),
    }, status=201)


@require_GET
def list_guns(request: HttpRequest) -> JsonResponse:
    items = [
        {
            "id": g.id,
            "name": g.name,
            "file": g.file.url,
            "uploaded_at": g.uploaded_at.isoformat(),
        }
        for g in GunUpload.objects.order_by('-uploaded_at')
    ]
    return JsonResponse({"results": items})


@require_GET
def gun_coordinates(request: HttpRequest, pk: int) -> JsonResponse:
    gun = get_object_or_404(GunUpload, pk=pk)

    # Open the stored file and read CSV rows as X,Y,Z
    coords: List[Dict[str, float]] = []
    # Ensure proper text decoding for csv
    f = gun.file.open('rb')
    try:
        text_file = TextIOWrapper(f, encoding='utf-8')
        reader = csv.reader(text_file)
        
        # Process all rows directly
        for row in reader:
            if len(row) >= 3:
                try:
                    x, y, z = float(row[0]), float(row[1]), float(row[2])
                    coords.append({"x": x, "y": y, "z": z})
                except (ValueError, IndexError):
                    continue
    finally:
        f.close()

    return JsonResponse({
        "id": gun.id,
        "name": gun.name,
        "coordinates": coords,
    })


@csrf_exempt
@require_http_methods(["POST"])
def execute_sql_query(request: HttpRequest) -> JsonResponse:
    """Execute SQL query on uploaded gun data"""
    query = request.POST.get("query", "").strip()
    
    if not query:
        return JsonResponse({"error": "SQL query is required"}, status=400)
    
    # Security: Only allow SELECT queries
    if not query.upper().startswith("SELECT"):
        return JsonResponse({"error": "Only SELECT queries are allowed"}, status=400)
    
    try:
        # Create temporary tables for each gun's data
        with connection.cursor() as cursor:
            # Get all guns
            guns = GunUpload.objects.all()
            
            if not guns.exists():
                return JsonResponse({
                    "error": "No guns uploaded yet. Please upload some gun data first."
                }, status=400)
            
            print(f"Found {guns.count()} guns to process")
            
            # Create temporary tables for each gun
            for gun in guns:
                try:
                    # Sanitize table name - remove special characters and ensure valid SQL identifier
                    safe_name = ''.join(c if c.isalnum() or c == '_' else '_' for c in gun.name)
                    table_name = f"gun_{gun.id}_{safe_name}"
                    
                    print(f"Processing gun: {gun.name}, table: {table_name}")
                    
                    # Drop table if exists
                    cursor.execute(f"DROP TABLE IF EXISTS {table_name}")
                    
                    # Create table
                    create_sql = f"""
                        CREATE TEMPORARY TABLE {table_name} (
                            id INTEGER PRIMARY KEY,
                            x REAL,
                            y REAL,
                            z REAL
                        )
                    """
                    cursor.execute(create_sql)
                    
                    # Read CSV data and insert
                    coords = []
                    print(f"Opening file: {gun.file.path}")
                    f = gun.file.open('rb')
                    try:
                        text_file = TextIOWrapper(f, encoding='utf-8')
                        reader = csv.reader(text_file)
                        
                        # Process all rows
                        row_count = 0
                        for row in reader:
                            row_count += 1
                            if len(row) >= 3:
                                try:
                                    x, y, z = float(row[0]), float(row[1]), float(row[2])
                                    coords.append([x, y, z])
                                    if row_count <= 5:  # Print first 5 rows for debugging
                                        print(f"Row {row_count}: x={x}, y={y}, z={z}")
                                except (ValueError, IndexError) as e:
                                    print(f"Error parsing row {row_count}: {e}, row: {row}")
                                    continue
                        
                        print(f"Processed {row_count} rows, got {len(coords)} valid coordinates")
                    finally:
                        f.close()
                    
                    # Insert data in batches for better performance
                    if coords:
                        batch_size = 1000
                        for i in range(0, len(coords), batch_size):
                            batch = coords[i:i + batch_size]
                            for j, (x, y, z) in enumerate(batch):
                                insert_sql = f"INSERT INTO {table_name} (id, x, y, z) VALUES (%s, %s, %s, %s)"
                                cursor.execute(insert_sql, [i + j + 1, x, y, z])
                    
                    # Verify table was created and has data
                    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                    count = cursor.fetchone()[0]
                    print(f"Table {table_name} created with {count} rows")
                    
                except Exception as gun_error:
                    print(f"Error processing gun {gun.name}: {str(gun_error)}")
                    continue
            
            # Execute the user's query
            # Use raw SQL execution for user queries
            try:
                # Debug: print the query
                print(f"Executing query: {query}")
                
                # Execute the query directly without any formatting
                cursor.execute(query)
                columns = [desc[0] for desc in cursor.description] if cursor.description else []
                rows = cursor.fetchall()
                
                print(f"Query executed successfully, returned {len(rows)} rows")
            except Exception as query_error:
                print(f"Query execution error: {str(query_error)}")
                return JsonResponse({
                    "error": f"Query execution failed: {str(query_error)}"
                }, status=400)
            
            # Convert rows to list of dictionaries
            results = []
            for row in rows:
                results.append(dict(zip(columns, row)))
            
            return JsonResponse({
                "success": True,
                "columns": columns,
                "data": results,
                "row_count": len(results)
            })
            
    except Exception as e:
        print(f"Main error: {str(e)}")
        return JsonResponse({
            "error": f"SQL execution error: {str(e)}"
        }, status=400)


@require_GET
def list_available_tables(request: HttpRequest) -> JsonResponse:
    """List all available gun tables for SQL queries"""
    try:
        with connection.cursor() as cursor:
            # Get all guns and create their table names
            guns = GunUpload.objects.all()
            tables = []
            
            for gun in guns:
                safe_name = ''.join(c if c.isalnum() or c == '_' else '_' for c in gun.name)
                table_name = f"gun_{gun.id}_{safe_name}"
                tables.append({
                    "table_name": table_name,
                    "gun_id": gun.id,
                    "gun_name": gun.name,
                    "columns": ["id", "x", "y", "z"]
                })
            
            return JsonResponse({
                "tables": tables,
                "example_query": f"SELECT * FROM {tables[0]['table_name']} WHERE x > 0 AND y > 0 AND z < 0" if tables else "No tables available"
            })
            
    except Exception as e:
        return JsonResponse({
            "error": f"Error listing tables: {str(e)}"
        }, status=400)


@require_GET
def test_sql_connection(request: HttpRequest) -> JsonResponse:
    """Test SQL connection and basic query"""
    try:
        with connection.cursor() as cursor:
            # Test basic SQL
            cursor.execute("SELECT 1 as test")
            result = cursor.fetchone()
            
            # Test table creation
            cursor.execute("CREATE TEMPORARY TABLE test_table (id INTEGER, name TEXT)")
            cursor.execute("INSERT INTO test_table (id, name) VALUES (1, 'test')")
            cursor.execute("SELECT * FROM test_table")
            table_result = cursor.fetchall()
            
            return JsonResponse({
                "success": True,
                "basic_query": result,
                "table_test": table_result,
                "message": "SQL connection working"
            })
            
    except Exception as e:
        return JsonResponse({
            "error": f"SQL test error: {str(e)}"
        }, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def test_simple_query(request: HttpRequest) -> JsonResponse:
    """Test a simple query execution"""
    try:
        with connection.cursor() as cursor:
            # Create a simple test table
            cursor.execute("DROP TABLE IF EXISTS test_gun")
            cursor.execute("CREATE TEMPORARY TABLE test_gun (id INTEGER, x REAL, y REAL, z REAL)")
            cursor.execute("INSERT INTO test_gun (id, x, y, z) VALUES (1, 1.0, 2.0, 3.0)")
            cursor.execute("INSERT INTO test_gun (id, x, y, z) VALUES (2, 4.0, 5.0, 6.0)")
            
            # Test the query
            cursor.execute("SELECT * FROM test_gun")
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            
            results = []
            for row in rows:
                results.append(dict(zip(columns, row)))
            
            return JsonResponse({
                "success": True,
                "columns": columns,
                "data": results,
                "message": "Simple query test successful"
            })
            
    except Exception as e:
        return JsonResponse({
            "error": f"Simple query test failed: {str(e)}"
        }, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def test_user_query(request: HttpRequest) -> JsonResponse:
    """Test the exact same logic as the main query endpoint but with a hardcoded query"""
    try:
        with connection.cursor() as cursor:
            # Create a simple test table
            cursor.execute("DROP TABLE IF EXISTS test_gun")
            cursor.execute("CREATE TEMPORARY TABLE test_gun (id INTEGER, x REAL, y REAL, z REAL)")
            cursor.execute("INSERT INTO test_gun (id, x, y, z) VALUES (1, 1.0, 2.0, 3.0)")
            cursor.execute("INSERT INTO test_gun (id, x, y, z) VALUES (2, 4.0, 5.0, 6.0)")
            
            # Test the exact same query that's failing
            test_query = "SELECT * FROM test_gun WHERE x > 0 AND y > 0 AND z < 0"
            print(f"Testing query: {test_query}")
            
            cursor.execute(test_query)
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            
            results = []
            for row in rows:
                results.append(dict(zip(columns, row)))
            
            return JsonResponse({
                "success": True,
                "columns": columns,
                "data": results,
                "query": test_query,
                "message": "User query test successful"
            })
            
    except Exception as e:
        return JsonResponse({
            "error": f"User query test failed: {str(e)}"
        }, status=400)

