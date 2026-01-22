import json
import os

def load_department_courses():
    """Load general course lists by department"""
    try:
        path = os.path.join('data', 'department_courses.json')
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"departments": {}}
    except:
        return {"departments": {}}

def load_faculty_exams():
    """Load general exam schedules by faculty"""
    try:
        path = os.path.join('data', 'faculty_exams.json')
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"faculties": {}}
    except:
        return {"faculties": {}}

def get_faculty_from_department(department):
    """Map department to faculty"""
    faculty_data = load_faculty_exams()
    for faculty_name, faculty_info in faculty_data.get('faculties', {}).items():
        if department in faculty_info.get('departments', []):
            return faculty_name
    return None

DEPARTMENT_COURSES = load_department_courses()
FACULTY_EXAMS = load_faculty_exams()

def save_department_courses(data):
    """Save department courses to JSON file"""
    global DEPARTMENT_COURSES
    try:
        path = os.path.join('data', 'department_courses.json')
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        # Update in-place to maintain references
        DEPARTMENT_COURSES.clear()
        DEPARTMENT_COURSES.update(data)
        return True
    except Exception as e:
        print(f"Error saving courses: {e}")
        return False
