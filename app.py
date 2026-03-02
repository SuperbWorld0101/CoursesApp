from flask import Flask, jsonify, request, abort
import json
import os
from datetime import datetime

app = Flask(__name__)

# File to store courses data
COURSES_FILE = 'courses.json'

# Initialize the courses data file if it doesn't exist
def init_courses_file():
    if not os.path.exists(COURSES_FILE):
        with open(COURSES_FILE, 'w') as f:
            json.dump([], f)

# Load courses from the JSON file
def load_courses():
    with open(COURSES_FILE, 'r') as f:
        return json.load(f)

# Save courses to the JSON file
def save_courses(courses):
    with open(COURSES_FILE, 'w') as f:
        json.dump(courses, f, indent=4)

# Initialize the courses file
init_courses_file()

# Get the next available course ID
def get_next_id(courses):
    if not courses:
        return 1
    return max(course['id'] for course in courses) + 1

# Validate course status
def validate_status(status):
    valid_statuses = ["Not Started", "In Progress", "Completed"]
    if status not in valid_statuses:
        abort(400, description=f"Invalid status. Must be one of: {', '.join(valid_statuses)}")

# Create a new course
@app.route('/api/courses', methods=['POST'])
def add_course():
    new_course = request.get_json()
    
    # Check for required fields
    if not all(key in new_course for key in ('name', 'description', 'target_date', 'status')):
        abort(400, description="Missing required fields: name, description, target_date, status")
    
    # Validate status
    validate_status(new_course['status'])

    courses = load_courses()
    course_id = get_next_id(courses)
    
    # Create the new course object
    course = {
        'id': course_id,
        'name': new_course['name'],
        'description': new_course['description'],
        'target_date': new_course['target_date'],
        'status': new_course['status'],
        'created_at': datetime.now().isoformat()
    }
    
    courses.append(course)
    save_courses(courses)
    
    return jsonify(course), 201

# Get all courses
@app.route('/api/courses', methods=['GET'])
def get_courses():
    courses = load_courses()
    return jsonify(courses)

# Get a specific course by ID
@app.route('/api/courses/<int:course_id>', methods=['GET'])
def get_course(course_id):
    courses = load_courses()
    course = next((course for course in courses if course['id'] == course_id), None)
    
    if course is None:
        abort(404, description="Course not found")
    
    return jsonify(course)

# Update a course
@app.route('/api/courses/<int:course_id>', methods=['PUT'])
def update_course(course_id):
    courses = load_courses()
    course = next((course for course in courses if course['id'] == course_id), None)
    
    if course is None:
        abort(404, description="Course not found")
    
    updated_data = request.get_json()
    
    # Check for required fields
    if not all(key in updated_data for key in ('name', 'description', 'target_date', 'status')):
        abort(400, description="Missing required fields: name, description, target_date, status")
    
    # Validate status
    validate_status(updated_data['status'])

    # Update course details
    course['name'] = updated_data['name']
    course['description'] = updated_data['description']
    course['target_date'] = updated_data['target_date']
    course['status'] = updated_data['status']
    
    save_courses(courses)
    
    return jsonify(course)

# Delete a course
@app.route('/api/courses/<int:course_id>', methods=['DELETE'])
def delete_course(course_id):
    courses = load_courses()
    course = next((course for course in courses if course['id'] == course_id), None)
    
    if course is None:
        abort(404, description="Course not found")
    
    courses.remove(course)
    save_courses(courses)
    
    return jsonify({'message': 'Course deleted successfully'}), 204

# Error handling for 404
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': error.description}), 404

# Error handling for 400
@app.errorhandler(400)
def bad_request(error):
    return jsonify({'error': error.description}), 400

if __name__ == '__main__':
    app.run(debug=True)