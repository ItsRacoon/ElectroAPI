import json
import sqlite3
import os
import io 
import csv
import tempfile
import shutil
from datetime import date, datetime
import requests
import pandas as pd
from flask import Flask, jsonify, request, send_file, Response
from PIL import Image

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'product_data.db')

ELECTRONICS_API_URL = 'http://interview.surya-digital.in/get-electronics'
BRANDS_API_URL = 'http://interview.surya-digital.in/get-electronics-brands'

PRODUCT_MAP_FLAT = {
    'productId': 'product_id', 'productName': 'product_name', 'brandName': 'brand_name',
    'category': 'category_name', 'description': 'description_text', 'price': 'price',
    'currency': 'currency', 'processor': 'processor', 'memory': 'memory',
    'releaseDate': 'release_date', 'averageRating': 'average_rating', 'ratingCount': 'rating_count',
}

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def format_product_data_step1(item):
    if not isinstance(item, dict):
        return None
    formatted_item = {PRODUCT_MAP_FLAT[k]: item.get(k) for k in PRODUCT_MAP_FLAT}
    return formatted_item if formatted_item['product_id'] is not None else None

def format_product_data_step5(product, brand_info):
    if not product or not isinstance(product, dict):
        return None
    year_founded_str = str(brand_info.get('year_founded', str(date.today().year)))
    try:
        company_age = str(date.today().year - int(year_founded_str))
    except ValueError:
        company_age = None
    address_parts = [brand_info.get(k, '') for k in ['street', 'city', 'state', 'postal_code', 'country']]
    full_address = ', '.join(filter(None, address_parts))
    return {
        "product_id": product.get('product_id'), "product_name": product.get('product_name'),
        "brand": {"name": brand_info.get('name'), "year_founded": year_founded_str, 
                  "company_age": company_age, "address": full_address},
        "category_name": product.get('category_name'), "description_text": product.get('description_text'),
        "price": product.get('price'), "currency": product.get('currency'),
        "processor": product.get('processor'), "memory": product.get('memory'),
        "release_date": product.get('release_date'), "average_rating": product.get('average_rating'),
        "rating_count": product.get('rating_count')
    }

def apply_filters(products_list, start_date_str=None, end_date_str=None, brands_str=None):
    filtered_products = []
    start_date, end_date = None, None
    try:
        if start_date_str:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        if end_date_str:
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
    except ValueError:
        raise ValueError("Invalid date format. Dates must be in 'YYYY-MM-DD' format.")
    
    allowed_brands = {b.strip() for b in brands_str.split(',') if b.strip()} if brands_str else set()
    
    for product in products_list:
        is_date_match = True
        product_date_str = product.get('release_date')
        if product_date_str:
            try:
                product_date = datetime.strptime(product_date_str, '%Y-%m-%d').date()
                if start_date and product_date < start_date:
                    is_date_match = False
                if end_date and product_date > end_date:
                    is_date_match = False
            except ValueError:
                if start_date or end_date:
                    is_date_match = False
        elif start_date or end_date:
            is_date_match = False
        
        if not is_date_match:
            continue
        
        is_brand_match = True
        if allowed_brands:
            brand = product.get('brand_name') or product.get('brand', {}).get('name')
            if not brand or brand not in allowed_brands:
                is_brand_match = False
        
        if not is_brand_match:
            continue
        
        filtered_products.append(product)
    
    return filtered_products

def apply_pagination(products_list, page_size_str, page_number_str):
    try:
        page_size = int(page_size_str)
        page_number = int(page_number_str)
    except (ValueError, TypeError):
        raise ValueError("page_size and page_number must be valid integers.")
    if page_size <= 0 or page_number <= 0:
        raise ValueError("page_size and page_number must be positive integers (>= 1).")
    start_index = (page_number - 1) * page_size
    end_index = start_index + page_size
    return [] if start_index >= len(products_list) else products_list[start_index:end_index]

@app.route('/', methods=['GET'])
def index():
    return jsonify({
        "message": "Product APIs - Backend Application",
        "available_endpoints": [
            "/step1 - Return a list of product data",
            "/step2 - Add release date filters",
            "/step3 - Add brand filters",
            "/step4 - Pagination (requires page_size and page_number)",
            "/step5 - Joining two APIs",
            "/step6 - SQLite database queries",
            "/step7/create - Create a new product (POST)",
            "/step7/update/<product_id> - Update a product (PUT)",
            "/step7/delete/<product_id> - Delete a product (DELETE)",
            "/step8 - Return an Excel file",
            "/step9 - Convert images to video"
        ],
        "status": "running"
    }), 200

@app.route('/step1', methods=['GET'])
def step1():
    try:
        response = requests.get(ELECTRONICS_API_URL)
        response.raise_for_status()
        raw_data = response.json()
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Failed to fetch external API data: {e}"}), 500
    except json.JSONDecodeError:
        return jsonify({"error": "External API returned malformed JSON."}), 500
    products = [format_product_data_step1(item) for item in raw_data if isinstance(raw_data, list) and format_product_data_step1(item)]
    return jsonify(products), 200

@app.route('/step2', methods=['GET'])
def step2():
    try:
        response = requests.get(ELECTRONICS_API_URL)
        response.raise_for_status()
        raw_data = response.json()
        products = [format_product_data_step1(item) for item in raw_data if format_product_data_step1(item)]
        filtered_products = apply_filters(products, start_date_str=request.args.get('release_date_start'), 
                                         end_date_str=request.args.get('release_date_end'))
        return jsonify(filtered_products), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Failed to fetch external API data: {e}"}), 500
    except json.JSONDecodeError:
        return jsonify({"error": "External API returned malformed JSON."}), 500

@app.route('/step3', methods=['GET'])
def step3():
    try:
        response = requests.get(ELECTRONICS_API_URL)
        response.raise_for_status()
        raw_data = response.json()
        products = [format_product_data_step1(item) for item in raw_data if format_product_data_step1(item)]
        filtered_products = apply_filters(products, start_date_str=request.args.get('release_date_start'),
                                         end_date_str=request.args.get('release_date_end'),
                                         brands_str=request.args.get('brands'))
        return jsonify(filtered_products), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Failed to fetch external API data: {e}"}), 500
    except json.JSONDecodeError:
        return jsonify({"error": "External API returned malformed JSON."}), 500

@app.route('/step4', methods=['GET'])
def step4():
    try:
        response = requests.get(ELECTRONICS_API_URL)
        response.raise_for_status()
        raw_data = response.json()
        products = [format_product_data_step1(item) for item in raw_data if format_product_data_step1(item)]
        page_size = request.args.get('page_size')
        page_number = request.args.get('page_number')
        if not page_size or not page_number:
            return jsonify({"error": "Both 'page_size' and 'page_number' are mandatory parameters."}), 400
        filtered_products = apply_filters(products, start_date_str=request.args.get('release_date_start'),
                                         end_date_str=request.args.get('release_date_end'),
                                         brands_str=request.args.get('brands'))
        paginated_products = apply_pagination(filtered_products, page_size, page_number)
        return jsonify(paginated_products), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Failed to fetch external API data: {e}"}), 500
    except json.JSONDecodeError:
        return jsonify({"error": "External API returned malformed JSON."}), 500

@app.route('/step5', methods=['GET'])
def step5():
    try:
        product_resp = requests.get(ELECTRONICS_API_URL)
        brand_resp = requests.get(BRANDS_API_URL)
        product_resp.raise_for_status()
        brand_resp.raise_for_status()
        raw_products = product_resp.json()
        raw_brands = brand_resp.json()
        
        brand_map = {}
        for b in raw_brands:
            if isinstance(b, dict) and b.get('brandName'):
                address = b.get('address', {})
                brand_map[b['brandName']] = {
                    'name': b.get('brandName'), 'year_founded': b.get('yearFounded'),
                    'street': address.get('street'), 'city': address.get('city'),
                    'state': address.get('state'), 'postal_code': address.get('postalCode'),
                    'country': address.get('country')
                }
        
        merged_products = []
        for p in raw_products:
            product_flat = format_product_data_step1(p)
            if not product_flat:
                continue
            brand_name = product_flat.get('brand_name')
            brand_info = brand_map.get(brand_name, {'name': brand_name})
            formatted = format_product_data_step5(product_flat, brand_info)
            if formatted:
                formatted['brand_name'] = formatted['brand']['name']
                merged_products.append(formatted)
        
        page_size = request.args.get('page_size')
        page_number = request.args.get('page_number')
        if (page_size or page_number) and (not page_size or not page_number):
            return jsonify({"error": "Both 'page_size' and 'page_number' are mandatory parameters if pagination is used."}), 400
        
        filtered_products = apply_filters(merged_products, start_date_str=request.args.get('release_date_start'),
                                         end_date_str=request.args.get('release_date_end'),
                                         brands_str=request.args.get('brands'))
        if page_size and page_number:
            filtered_products = apply_pagination(filtered_products, page_size, page_number)
        
        for p in filtered_products:
            p.pop('brand_name', None)
        return jsonify(filtered_products), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Failed to fetch external API data: {e}"}), 500
    except json.JSONDecodeError:
        return jsonify({"error": "External API returned malformed JSON."}), 500

@app.route('/step6', methods=['GET'])
def step6():
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        start_date = request.args.get('release_date_start')
        end_date = request.args.get('release_date_end')
        brands_str = request.args.get('brands')
        page_size_str = request.args.get('page_size')
        page_number_str = request.args.get('page_number')
        
        if (page_size_str or page_number_str) and (not page_size_str or not page_number_str):
            return jsonify({"error": "Both 'page_size' and 'page_number' are mandatory parameters if pagination is used."}), 400
        
        sql = """SELECT p.product_id, p.product_name, p.category_name, p.description_text, 
                        p.price, p.currency, p.processor, p.memory, p.release_date, 
                        p.average_rating, p.rating_count, b.name AS brand_name, b.year_founded, 
                        b.street, b.city, b.state, b.postal_code, b.country
                 FROM products p JOIN brands b ON p.brand_id = b.brand_id WHERE 1=1"""
        params = []
        
        if start_date:
            datetime.strptime(start_date, '%Y-%m-%d')
            sql += " AND p.release_date >= ?"
            params.append(start_date)
        if end_date:
            datetime.strptime(end_date, '%Y-%m-%d')
            sql += " AND p.release_date <= ?"
            params.append(end_date)
        if brands_str:
            allowed_brands = [b.strip() for b in brands_str.split(',') if b.strip()]
            if allowed_brands:
                placeholders = ','.join(['?'] * len(allowed_brands))
                sql += f" AND b.name IN ({placeholders})"
                params.extend(allowed_brands)
        
        cursor.execute(sql, params)
        raw_products_rows = [dict(row) for row in cursor.fetchall()]
        
        if page_size_str and page_number_str:
            raw_products_rows = apply_pagination(raw_products_rows, page_size_str, page_number_str)
        
        final_response = []
        for row in raw_products_rows:
            product_data = {k: row[k] for k in ['product_id', 'product_name', 'category_name', 'description_text',
                                                 'price', 'currency', 'processor', 'memory', 'release_date',
                                                 'average_rating', 'rating_count']}
            brand_data = {k: row[k] for k in ['street', 'city', 'state', 'postal_code', 'country']}
            brand_data.update({'name': row['brand_name'], 'year_founded': row['year_founded']})
            formatted = format_product_data_step5(product_data, brand_data)
            if formatted:
                final_response.append(formatted)
        return jsonify(final_response), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except sqlite3.Error as e:
        return jsonify({"error": f"Database error: {e}"}), 500
    except Exception as e:
        return jsonify({"error": f"An unexpected error occurred: {e}"}), 500
    finally:
        if conn:
            conn.close()

def validate_product_input(data, is_update=False):
    required_fields = ['product_name', 'category_name', 'price', 'currency', 'release_date']
    if not isinstance(data, dict):
        return False, "Input must be a JSON object."
    if not is_update:
        for field in required_fields:
            if field not in data:
                return False, f"Missing required field for creation: {field}"
        brand_data = data.get('brand', {})
        if 'name' not in brand_data:
            return False, "Missing required brand field: brand.name"
    try:
        if data.get('price') is not None:
            float(data['price'])
        if data.get('release_date') is not None:
            datetime.strptime(data['release_date'], '%Y-%m-%d')
        brand_data = data.get('brand')
        if brand_data and isinstance(brand_data, dict):
            if brand_data.get('year_founded') is not None:
                int(brand_data['year_founded'])
    except ValueError as e:
        return False, f"Invalid data type or format for field: {e}"
    return True, None

@app.route('/step7/create', methods=['POST'])
def step7_create():
    data = request.get_json()
    is_valid, error = validate_product_input(data, is_update=False)
    if not is_valid:
        return jsonify({"error": error}), 400
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        brand_data = data['brand']
        cursor.execute("SELECT brand_id FROM brands WHERE name = ?", (brand_data['name'],))
        brand_row = cursor.fetchone()
        if brand_row:
            brand_id = brand_row['brand_id']
        else:
            address = brand_data.get('address', '')
            address_parts = [p.strip() for p in address.split(',')]
            street, city, state, postal_code, country = (address_parts + [None] * 5)[:5]
            cursor.execute("INSERT INTO brands (name, year_founded, street, city, state, postal_code, country) VALUES (?, ?, ?, ?, ?, ?, ?)",
                          (brand_data['name'], brand_data.get('year_founded'), street, city, state, postal_code, country))
            brand_id = cursor.lastrowid
        cursor.execute("""INSERT INTO products (brand_id, product_name, category_name, description_text, 
                          price, currency, processor, memory, release_date, average_rating, rating_count)
                          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                      (brand_id, data['product_name'], data.get('category_name'), data.get('description_text'),
                       data.get('price'), data.get('currency'), data.get('processor'), data.get('memory'),
                       data.get('release_date'), data.get('average_rating'), data.get('rating_count')))
        new_product_id = cursor.lastrowid
        conn.commit()
        return jsonify({"message": "Product created successfully", "product_id": new_product_id}), 201
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        return jsonify({"error": f"Database operation failed: {e}"}), 500
    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify({"error": f"An unexpected error occurred during creation: {e}"}), 500
    finally:
        if conn:
            conn.close()

@app.route('/step7/update/<int:product_id>', methods=['PUT'])
def step7_update(product_id):
    data = request.get_json()
    is_valid, error = validate_product_input(data, is_update=True)
    if not is_valid:
        return jsonify({"error": error}), 400
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT brand_id FROM products WHERE product_id = ?", (product_id,))
        product_row = cursor.fetchone()
        if not product_row:
            return jsonify({"error": f"Product with ID {product_id} not found."}), 404
        brand_data = data.get('brand', {})
        product_update_params = []
        product_update_clauses = []
        if 'name' in brand_data:
            new_brand_name = brand_data['name']
            cursor.execute("SELECT brand_id FROM brands WHERE name = ?", (new_brand_name,))
            brand_row_update = cursor.fetchone()
            if brand_row_update:
                new_brand_id = brand_row_update['brand_id']
                product_update_clauses.append("brand_id = ?")
                product_update_params.append(new_brand_id)
                brand_id_to_update = new_brand_id
                if brand_data.get('address') is not None:
                    address = brand_data['address']
                    address_parts = [p.strip() for p in address.split(',')]
                    street, city, state, postal_code, country = (address_parts + [None] * 5)[:5]
                    cursor.execute("UPDATE brands SET street=?, city=?, state=?, postal_code=?, country=? WHERE brand_id=?",
                                  (street, city, state, postal_code, country, brand_id_to_update))
                if brand_data.get('year_founded') is not None:
                    cursor.execute("UPDATE brands SET year_founded=? WHERE brand_id=?",
                                  (brand_data['year_founded'], brand_id_to_update))
            else:
                return jsonify({"error": f"Brand '{new_brand_name}' not found. Please create it first."}), 400
        field_map = {'product_name': 'product_name', 'category_name': 'category_name', 'description_text': 'description_text',
                     'price': 'price', 'currency': 'currency', 'processor': 'processor', 'memory': 'memory',
                     'release_date': 'release_date', 'average_rating': 'average_rating', 'rating_count': 'rating_count'}
        for json_key, db_col in field_map.items():
            if json_key in data:
                product_update_clauses.append(f"{db_col} = ?")
                product_update_params.append(data[json_key])
        if len(product_update_clauses) == 0 and 'name' not in brand_data:
            return jsonify({"message": "No fields provided for update."}), 200
        if len(product_update_clauses) > 0:
            update_sql = "UPDATE products SET " + ", ".join(product_update_clauses) + " WHERE product_id = ?"
            product_update_params.append(product_id)
            cursor.execute(update_sql, product_update_params)
        conn.commit()
        return jsonify({"message": f"Product {product_id} updated successfully"}), 200
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        return jsonify({"error": f"Database operation failed: {e}"}), 500
    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify({"error": f"An unexpected error occurred during update: {e}"}), 500
    finally:
        if conn:
            conn.close()

@app.route('/step7/delete/<int:product_id>', methods=['DELETE'])
def step7_delete(product_id):
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM products WHERE product_id = ?", (product_id,))
        if cursor.rowcount == 0:
            return jsonify({"error": f"Product with ID {product_id} not found."}), 404
        conn.commit()
        return '', 204
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        return jsonify({"error": f"Database operation failed: {e}"}), 500
    except Exception as e:
        if conn:
            conn.rollback()
        return jsonify({"error": f"An unexpected error occurred during deletion: {e}"}), 500
    finally:
        if conn:
            conn.close()

@app.route('/step8', methods=['GET'])
def step8():
    try:
        product_resp = requests.get(ELECTRONICS_API_URL)
        brand_resp = requests.get(BRANDS_API_URL)
        product_resp.raise_for_status()
        brand_resp.raise_for_status()
        raw_products = product_resp.json()
        raw_brands = brand_resp.json()
        df_electronics = pd.DataFrame([p for p in raw_products if isinstance(p, dict)])
        brands_data_list = []
        for brand in raw_brands:
            flat_brand = {}
            if not isinstance(brand, dict):
                continue
            for key, value in brand.items():
                if isinstance(value, dict):
                    for sub_key, sub_value in value.items():
                        flat_brand[f"{key}.{sub_key}"] = sub_value
                else:
                    flat_brand[key] = value
            brands_data_list.append(flat_brand)
        df_brands = pd.DataFrame(brands_data_list)
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df_electronics.to_excel(writer, sheet_name='Electronics', index=False)
            df_brands.to_excel(writer, sheet_name='Brands', index=False)
        output.seek(0)
        return send_file(output, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                        as_attachment=True, download_name='products_data.xlsx')
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Failed to fetch external API data for Excel creation: {e}"}), 500
    except Exception as e:
        return jsonify({"error": f"Error generating Excel file: {e}"}), 500

@app.route('/favicon.ico')
def favicon():
    return Response(status=204)

if __name__ == '__main__':
    app.run(debug=True)