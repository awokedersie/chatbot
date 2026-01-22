import streamlit as st
import pandas as pd
import json
import time
from datetime import datetime
from sqlalchemy import text
from src.database.connection import get_db
from src.database.models import User, StudentData, UnansweredQuery, ChatHistory, ExamPeriod
from src.config import DEPARTMENT_COURSES, save_department_courses
from src.views.auth import logout_user

def main_admin_dashboard(ml_bot, cookie_manager):
    """Main College Admin Dashboard"""
    st.sidebar.markdown(f"### 🛡️ Admin: {st.session_state.user_name}")
    
    # Custom Admin CSS for Inputs/Buttons
    st.markdown("""
    <style>
        /* Admin specific dropdowns */
        .stSelectbox div[data-baseweb="select"] > div,
        .stDateInput div[data-baseweb="input"] > div {
            background-color: #f1f5f9 !important;
            border-color: #cbd5e1 !important;
            color: #1e293b !important;
        }
        /* Ensure text inside inputs is dark */
        input {
            color: #1e293b !important;
        }
        /* Admin Buttons */
        div.stButton > button {
            background-color: #e0f2fe !important; 
            border: 1px solid #7dd3fc !important;
            color: #0369a1 !important;
        }
        div.stButton > button:hover {
            background-color: #bae6fd !important;
            border-color: #38bdf8 !important;
        }
        /* Minimize Navigation Tab Font Size */
        /* Minimize Navigation Tab Font Size and Padding */
        .stTabs [data-baseweb="tab"] { 
            font-size: 12px !important; 
            padding-left: 8px !important; 
            padding-right: 8px !important;
            padding-top: 4px !important;
            padding-bottom: 4px !important;
        }
        /* Reduce Sidebar Width for more horizontal space */
        [data-testid="stSidebar"] {
            min-width: 150px !important;
            max-width: 200px !important;
        }
    </style>
    """, unsafe_allow_html=True)
    
    if st.sidebar.button("🚪 Logout", width="stretch"):
        logout_user(cookie_manager)
    
    st.title("🎓 University Admin Portal")
    
    tabs = st.tabs(["📊 Dashboard", "📅 Schedule Management", "📚 Course Catalog", "👥 Student Management", "🧠 AI & Training", "💬 Logs"])

    # TAB 1
    with tabs[0]:
        st.subheader("System Overview")
        with get_db() as session:
            total_students = session.query(User).filter_by(role='student').count()
            total_chats = session.query(ChatHistory).count()
            unanswered = session.query(UnansweredQuery).filter_by(resolved=False).count()
            
            c1, c2, c3 = st.columns(3)
            c1.metric("Students", total_students)
            c2.metric("Conversations", total_chats)
            c3.metric("Pending Queries", unanswered, delta_color="inverse")

    # TAB 2
    with tabs[1]:
        st.header("📅 Schedule Management")
        
        with st.expander("🌐 Global Exam Periods (Start/End Dates)", expanded=True):
            with get_db() as session:
                midterm = session.query(ExamPeriod).filter_by(exam_type='midterm').first()
                final = session.query(ExamPeriod).filter_by(exam_type='final').first()
                
                with st.form("exam_period_form_v2"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.subheader("🔵 Midterm Period")
                        mid_start = st.date_input("Start", value=midterm.start_date if midterm else datetime.today(), key="mid_s_v2")
                        mid_end = st.date_input("End", value=midterm.end_date if midterm else datetime.today(), key="mid_e_v2")
                    with col2:
                        st.subheader("🔴 Final Period")
                        final_start = st.date_input("Start", value=final.start_date if final else datetime.today(), key="final_s_v2")
                        final_end = st.date_input("End", value=final.end_date if final else datetime.today(), key="final_e_v2")
                    
                    if st.form_submit_button("Update Periods"):
                        if not midterm:
                            midterm = ExamPeriod(exam_type='midterm', start_date=mid_start, end_date=mid_end)
                            session.add(midterm)
                        else:
                            midterm.start_date = mid_start
                            midterm.end_date = mid_end
                        
                        if not final:
                            final = ExamPeriod(exam_type='final', start_date=final_start, end_date=final_end)
                            session.add(final)
                        else:
                            final.start_date = final_start
                            final.end_date = final_end
                        
                        session.commit()
                        st.success("Updated Global Periods!")
                        time.sleep(1)
                        st.rerun()

        st.divider()
        st.subheader("📋 Department Course Schedules")
        
        all_depts = ["Computer Science", "Information Technology", "Software Engineering", "Information Systems"]
        sel_dept = st.selectbox("Select Department to Manage:", all_depts)
        
        if sel_dept:
            c_add, c_view = st.columns([1, 2])
            
            with c_add:
                st.markdown("#### Add new Exam")
                
                # Fetch Global Limits
                min_d, max_d = datetime.today().date(), datetime.today().date()
                with get_db() as session:
                    mp = session.query(ExamPeriod).filter_by(exam_type='midterm').first()
                    fp = session.query(ExamPeriod).filter_by(exam_type='final').first()
                    
                    dates = []
                    if mp and mp.start_date: dates.extend([mp.start_date, mp.end_date])
                    if fp and fp.start_date: dates.extend([fp.start_date, fp.end_date])
                    
                    if dates:
                        min_d = min(dates)
                        max_d = max(dates)
                
                with st.form(f"add_ex_{sel_dept}"):
                    c_c1, c_c2 = st.columns([1, 2])
                    with c_c1:
                        new_code = st.text_input("Course Code", placeholder="Enter Course Code (e.g. CS101)")
                    with c_c2:
                        new_crs = st.text_input("Course Name", placeholder="Enter Course Name")
                    
                    c_f1, c_f2 = st.columns(2)
                    new_sem = c_f1.selectbox("Semester", ["I", "II", "Summer"], key=f"ns_{sel_dept}")
                    new_year = c_f2.selectbox("Year", ["Year 1", "Year 2", "Year 3", "Year 4"], key=f"ny_{sel_dept}")
                    
                    new_type = st.selectbox("Type", ["midterm", "final"], key=f"nt_{sel_dept}")
                    
                    # Ensure Default Value is within Range
                    curr_d = datetime.today().date()
                    if curr_d < min_d: curr_d = min_d
                    c_dt1, c_dt2, c_dt3 = st.columns([1.5, 1, 1.5])
                    with c_dt1:
                        new_date = st.date_input("Date", min_value=min_d, max_value=max_d, value=curr_d, key=f"nd_{sel_dept}", help=f"Range: {min_d} to {max_d}")
                    with c_dt2:
                        new_time = st.time_input("Time", value=datetime.strptime("09:00", "%H:%M").time(), key=f"ntime_{sel_dept}") 
                    with c_dt3:
                        new_loc = st.text_input("Location", placeholder="Enter Location", key=f"nloc_{sel_dept}")

                    if st.form_submit_button("Add Schedule"):
                        with get_db() as session:
                            sql = "INSERT INTO exam_schedule (department, semester, year, course_code, course_name, exam_date, exam_time, location, exam_type) VALUES (:dept, :sem, :year, :code, :course, :date, :time, :loc, :etype)"
                            session.execute(text(sql), {"dept": sel_dept, "sem": new_sem, "year": new_year, "code": new_code, "course": new_crs, "date": new_date, "time": new_time, "loc": new_loc, "etype": new_type})
                            # Commit by context
                        st.success("Added!")
                        st.rerun()

            with c_view:
                st.markdown(f"#### Existing Schedule: {sel_dept}")
                with get_db() as session:
                    rows = session.execute(text("SELECT id, semester, year, course_code, course_name, exam_type, exam_date, exam_time, location FROM exam_schedule WHERE department = :dept ORDER BY exam_date"), {"dept": sel_dept}).fetchall()
                    
                    if rows:
                        h1, h2, h3, h4, h5, h6, h7, h8, h9 = st.columns([0.5, 0.8, 1, 1.8, 1, 1.2, 1, 1, 0.5])
                        h1.write("**Sem**"); h2.write("**Year**"); h3.write("**Code**"); h4.write("**Course**"); h5.write("**Type**"); h6.write("**Date**"); h7.write("**Time**"); h8.write("**Loc**"); h9.write("**Del**")
                        
                        for r in rows:
                            with st.container():
                                cc1, cc2, cc3, cc4, cc5, cc6, cc7, cc8, cc9 = st.columns([0.5, 0.8, 1, 1.8, 1, 1.2, 1, 1, 0.5])
                                cc1.write(r[1])
                                cc2.write(r[2]) # Year
                                cc3.write(r[3]) # Code
                                cc4.write(r[4]) # Course
                                cc5.write(r[5]) # Type
                                cc6.write(str(r[6])) # Date
                                # Time Formatting to AM/PM
                                t_val = r[7]
                                t_str = "TBA"
                                if t_val:
                                    try:
                                        if hasattr(t_val, 'strftime'):
                                            t_str = t_val.strftime("%I:%M %p")
                                        else:
                                            # Use the global datetime import
                                            t_str = datetime.strptime(str(t_val), "%H:%M:%S").strftime("%I:%M %p")
                                    except:
                                        t_str = str(t_val)
                                cc7.write(t_str)
                                cc8.write(r[8] if r[8] else "TBA") # Location
                                
                                if cc9.button("🗑️", key=f"d_{r[0]}"):
                                    session.execute(text("DELETE FROM exam_schedule WHERE id=:id"), {"id": r[0]})
                                    session.commit()
                                    st.rerun()
                    else:
                        st.info("No exams found.")

    # TAB 3: Course Catalog
    with tabs[2]:
        st.header("📚 Departmental Course Catalog")
        st.markdown("Manage courses offered by each department per year and semester.")
        
        # Select Department
        available_depts = list(DEPARTMENT_COURSES.get("departments", {}).keys())
        if not available_depts:
            available_depts = ["Computer Science", "Information Technology", "Software Engineering", "Information Systems", "Data Science"]
            
        col_d, col_y, col_s = st.columns(3)
        sel_dept_c = col_d.selectbox("Department", available_depts, key="academic_mgmt_dept")
        sel_year_c = col_y.selectbox("Year", ["Year 1", "Year 2", "Year 3", "Year 4"], key="academic_mgmt_year")
        sel_sem_c = col_s.selectbox("Semester", ["I", "II"], key="academic_mgmt_sem")
        
        # Get existing courses
        dept_data = DEPARTMENT_COURSES.get("departments", {}).get(sel_dept_c, {"years": {}})
        year_data = dept_data.get("years", {}).get(sel_year_c, {"semesters": {}})
        sem_courses = year_data.get("semesters", {}).get(sel_sem_c, [])
        
        st.divider()
        
        c_add_crs, c_view_crs = st.columns([1.2, 2])
        
        with c_add_crs:
            st.subheader("➕ Add New Course")
            with st.form("add_course_form"):
                c_code = st.text_input("Course Code", placeholder="Enter Course Code")
                c_name = st.text_input("Course Name", placeholder="Enter Course Name")
                c_credits = st.number_input("Credit Hours", min_value=1, max_value=7, value=3)
                c_instr = st.text_input("Instructor", placeholder="Enter Instructor Name")
                
                if st.form_submit_button("Add Course to Catalog"):
                    if c_code and c_name:
                        # Prepare data structure if missing
                        new_all_data = json.loads(json.dumps(DEPARTMENT_COURSES)) # Deep copy
                        if "departments" not in new_all_data:
                            new_all_data["departments"] = {}
                            
                        if sel_dept_c not in new_all_data["departments"]:
                            new_all_data["departments"][sel_dept_c] = {"years": {}}
                        
                        if "years" not in new_all_data["departments"][sel_dept_c]:
                            new_all_data["departments"][sel_dept_c]["years"] = {}
                            
                        if sel_year_c not in new_all_data["departments"][sel_dept_c]["years"]:
                            new_all_data["departments"][sel_dept_c]["years"][sel_year_c] = {"semesters": {}}
                            
                        if "semesters" not in new_all_data["departments"][sel_dept_c]["years"][sel_year_c]:
                            new_all_data["departments"][sel_dept_c]["years"][sel_year_c]["semesters"] = {}
                            
                        if sel_sem_c not in new_all_data["departments"][sel_dept_c]["years"][sel_year_c]["semesters"]:
                            new_all_data["departments"][sel_dept_c]["years"][sel_year_c]["semesters"][sel_sem_c] = []
                        
                        new_course = {
                            "code": c_code,
                            "name": c_name,
                            "credit_hours": c_credits,
                            "instructor": c_instr
                        }
                        
                        new_all_data["departments"][sel_dept_c]["years"][sel_year_c]["semesters"][sel_sem_c].append(new_course)
                        
                        if save_department_courses(new_all_data):
                            st.success(f"Successfully added {c_name} to {sel_dept_c}!")
                            time.sleep(1)
                            st.rerun()
                        else:
                            st.error("Failed to save data.")
                    else:
                        st.warning("Please enter at least Course Code and Name.")

        with c_view_crs:
            st.subheader(f"📖 Current Catalog: {sel_dept_c} ({sel_year_c} Sem {sel_sem_c})")
            if sem_courses:
                for idx, crs in enumerate(sem_courses):
                    with st.container():
                        v1, v2, v3 = st.columns([3, 1, 0.5])
                        v1.markdown(f"**{crs.get('code')}**: {crs.get('name')}")
                        v1.caption(f"Instructor: {crs.get('instructor', 'TBA')} | Credits: {crs.get('credit_hours', 0)}")
                        
                        if v3.button("🗑️", key=f"del_crs_{idx}"):
                            new_all_data = json.loads(json.dumps(DEPARTMENT_COURSES))
                            new_all_data["departments"][sel_dept_c]["years"][sel_year_c]["semesters"][sel_sem_c].pop(idx)
                            if save_department_courses(new_all_data):
                                st.success("Course removed.")
                                time.sleep(0.5)
                                st.rerun()
                        st.markdown("---")
            else:
                st.info("No courses assigned to this semester yet.")

    # TAB 4: Student Management
    with tabs[3]:
        st.header("👥 Student Database Management")
        with get_db() as session:
            students = session.query(StudentData).all()
            if students:
                # Prepare data for table
                data = []
                for s in students:
                    u_obj = session.query(User).filter_by(student_id=s.student_id).first()
                    u_name = u_obj.username if u_obj else "N/A"
                    data.append({
                        "ID": s.student_id,
                        "Name": s.full_name,
                        "Department": s.department,
                        "Year": s.current_year,
                        "Username": u_name,
                        "Action_Edit": s.id,   # For buttons
                        "Action_Del": s.id
                    })
                
                # Table Headers
                # Removed Checkbox Column. New layout: Student (Avatar+Name) | ID | Department | Year | Sem | Actions
                h_c1, h_c2, h_c3, h_c4, h_c5, h_c6, h_c7 = st.columns([2.5, 1.2, 2.0, 0.6, 0.6, 0.6, 1.2])
                h_c1.caption("STUDENT NAME")
                h_c2.caption("STUDENT ID")
                h_c3.caption("DEPARTMENT")
                h_c4.caption("YEAR")
                h_c5.caption("SEM")
                h_c6.caption("GPA")
                h_c7.caption("ACTIONS")
                
                # Rows
                for s in students:
                    avatar_url = f"https://ui-avatars.com/api/?name={s.full_name.replace(' ', '+')}&background=random&color=fff&size=128"
                    
                    st.markdown('<div class="student-row">', unsafe_allow_html=True)
                    c1, c2, c3, c4, c5, c6, c7 = st.columns([2.5, 1.2, 2.0, 0.6, 0.6, 0.6, 1.2])
                    
                    # C1: Avatar + Name
                    with c1:
                        st.markdown(f"""
                        <div style="display: flex; align-items: center;">
                            <img src="{avatar_url}" class="row-avatar">
                            <span class="row-main-text" style="margin-left: 10px;">{s.full_name}</span>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    # C2: ID
                    with c2: st.markdown(f'<div class="row-sub-text" style="padding-top: 10px;">{s.student_id}</div>', unsafe_allow_html=True)
                    
                    # C3: Dept
                    with c3: st.markdown(f'<div class="row-sub-text" style="padding-top: 10px;">{s.department}</div>', unsafe_allow_html=True)
                    
                    # C4: Year
                    with c4: st.markdown(f'<div class="row-sub-text" style="padding-top: 10px;">{s.current_year.replace("Year ", "")}</div>', unsafe_allow_html=True)
                    
                    # C5: Sem
                    with c5: st.markdown(f'<div class="row-sub-text" style="padding-top: 10px;">{s.current_semester}</div>', unsafe_allow_html=True)

                    # C6: GPA
                    with c6: st.markdown(f'<div class="row-sub-text" style="padding-top: 10px; font-weight: bold; color: #10b981;">{s.gpa:.2f}</div>', unsafe_allow_html=True)
                    
                    # C7: Actions
                    with c7:
                        ac1, ac2 = st.columns([1, 1])
                        if ac1.button("✏️", key=f"ed_{s.id}"):
                            st.session_state.editing_student = s.id
                            st.rerun()
                        if ac2.button("🗑️", key=f"del_{s.id}"):
                            # Delete Logic
                            u_del = session.query(User).filter_by(student_id=s.student_id).first()
                            if u_del:
                                session.query(ChatHistory).filter_by(user_id=u_del.id).delete()
                                session.delete(u_del)
                            session.delete(s)
                            session.commit()
                            st.rerun()
                    
                    st.markdown('</div>', unsafe_allow_html=True) # End Row

                # Edit Modal (Logic remains same)
                if 'editing_student' in st.session_state:
                    st.divider()
                    s_edit = session.query(StudentData).get(st.session_state.editing_student)
                    # ... [Edit Form logic reuse]
                    st.divider()
                    s_edit = session.query(StudentData).get(st.session_state.editing_student)
                    if s_edit:
                        st.markdown(f"### ✏️ Editing: {s_edit.full_name}")
                        with st.form("edit_student_form"):
                            c1, c2 = st.columns(2)
                            with c1:
                                new_n = st.text_input("Full Name", s_edit.full_name)
                                depts = list(DEPARTMENT_COURSES.get('departments', {}).keys())
                                try: d_idx = depts.index(s_edit.department)
                                except: d_idx = 0
                                new_dept = st.selectbox("Department", depts, index=d_idx)
                                
                                new_age = st.number_input("Age", min_value=16, max_value=60, value=int(s_edit.age or 18))
                            
                            with c2:
                                years = ["Year 1", "Year 2", "Year 3", "Year 4"]
                                try: y_idx = years.index(s_edit.current_year)
                                except: y_idx = 0
                                new_year = st.selectbox("Academic Year", years, index=y_idx)
                                
                                sems = ["I", "II", "Summer"]
                                try: s_idx = sems.index(s_edit.current_semester)
                                except: s_idx = 0
                                new_sem = st.selectbox("Current Semester", sems, index=s_idx)
                                
                                sexes = ["Male", "Female", "Other", "Not Specified"]
                                try: sx_idx = sexes.index(s_edit.sex or "Not Specified")
                                except: sx_idx = 3
                                new_sex = st.selectbox("Sex", sexes, index=sx_idx)
                                new_gpa = st.number_input("GPA Score", min_value=0.0, max_value=4.0, value=float(s_edit.gpa or 0.0), step=0.01)

                            c_submit, c_cancel = st.columns(2)
                            if c_submit.form_submit_button("💾 Save Changes", type="primary"):
                                s_edit.full_name = new_n
                                s_edit.department = new_dept
                                s_edit.current_year = new_year
                                s_edit.current_semester = new_sem
                                s_edit.age = new_age
                                s_edit.sex = new_sex
                                s_edit.gpa = new_gpa
                                
                                # Sync User
                                u = session.query(User).filter_by(student_id=s_edit.student_id).first()
                                if u: 
                                    u.name = new_n
                                    u.department = new_dept
                                    u.year = new_year
                                    u.age = new_age
                                    u.sex = new_sex
                                
                                session.commit()
                                del st.session_state.editing_student
                                st.success("Updated Successfully!")
                                time.sleep(0.5)
                                st.rerun()
                                
                            if c_cancel.form_submit_button("Cancel"):
                                del st.session_state.editing_student
                                st.rerun()
            else:
                st.info("No students found in database.")

    # TAB 5: AI
    with tabs[4]:
        st.header("🧠 Chatbot Brain")
        if ml_bot:
             c1, c2 = st.columns(2)
             c1.metric("Model Accuracy", f"{ml_bot.test_accuracy:.1%}")
             c2.metric("Intelligence Scale", f"{ml_bot.intent_count} Intents")
             
             # --- TEST SECTION ---
             st.subheader("🧪 Test Model")
             st.caption("Try asking something to see how the AI understands it:")
             c_t1, c_t2 = st.columns([3, 1])
             test_q = c_t1.text_input("Label Placeholder", placeholder="e.g. When is the exam?", key="test_query_input", label_visibility="collapsed")
             test_clicked = c_t2.button("🔍 Test Query", use_container_width=True, type="secondary")
             
             if test_q and test_clicked:
                 resp, tag, conf = ml_bot.get_response(test_q, return_confidence=True)
                 st.markdown(f"""
                 <div style="background-color: #f8fafc; padding: 15px; border-radius: 10px; border-left: 5px solid #6366f1;">
                    <b>Predicted Intent:</b> <code style='color: #6366f1;'>{tag}</code><br>
                    <b>Confidence:</b> <span style='color: {'#22c55e' if conf >= 0.5 else '#ef4444'}'>{conf:.1%}</span><br>
                    <b>Response:</b> {resp if resp else '<i>(No response for this confidence level)</i>'}
                 </div>
                 """, unsafe_allow_html=True)
             
             st.divider()
             
             # --- DATA MANAGEMENT ---
             st.subheader("📂 Training & Data Management")
             
             # Upload JSON
             up_file = st.file_uploader("Upload Intent JSON (Add to Existing)", type=['json'], help="Upload a JSON file to add new knowledge to the current brain.")
             
             c_up, c_retrain = st.columns(2)
             
             if up_file and c_up.button("📂 Merge & Train"):
                 try:
                     new_data = json.load(up_file)
                     if 'intents' in new_data:
                         # Load current data
                         with open('data/ml_intents.json', 'r', encoding='utf-8') as f:
                             current_data = json.load(f)
                         
                         # Merger Logic
                         for new_intent in new_data['intents']:
                             found = False
                             for existing in current_data['intents']:
                                 if existing['tag'] == new_intent['tag']:
                                     # Merge patterns (unique only)
                                     existing['patterns'] = list(set(existing['patterns'] + new_intent['patterns']))
                                     # Merge responses (unique only)
                                     existing['responses'] = list(set(existing['responses'] + new_intent['responses']))
                                     found = True
                                     break
                             if not found:
                                 current_data['intents'].append(new_intent)
                         
                         # Save merged data
                         with open('data/ml_intents.json', 'w', encoding='utf-8') as f:
                             json.dump(current_data, f, indent=2, ensure_ascii=False)
                         
                         ml_bot.train_model()
                         st.cache_resource.clear()
                         st.success("✅ Knowledge merged and model retrained!")
                         time.sleep(1)
                         st.rerun()
                     else:
                         st.error("Invalid JSON: 'intents' key missing.")
                 except Exception as e:
                     st.error(f"Merge error: {e}")

             # Final Actions
             if c_retrain.button("🔄 Force Retrain Current"):
                 with st.spinner("Retraining Model..."):
                     ml_bot.train_model()
                     st.cache_resource.clear() # Force clear cache to reload bot everywhere
                     st.success("✅ Model Retrained Successfully!")
                     time.sleep(1)
                     st.rerun()
        
        st.divider()
        
        st.markdown("### Unanswered Queries")
        with get_db() as session:
            unanswered = session.query(UnansweredQuery).filter_by(resolved=False).all()
            if unanswered:
                for u in unanswered:
                    with st.expander(f"🔴 {u.question}"):
                        qc1, qc2 = st.columns(2)
                        new_resp = qc1.text_input("Response", key=f"nr_{u.id}")
                        new_tag = qc2.text_input("Tag", key=f"ntg_{u.id}")
                        
                        c_train, c_dismiss = st.columns([1, 1])
                        
                        if c_train.button("✅ Add to Brain", key=f"atb_{u.id}"):
                            if new_tag:
                                try:
                                    with open('data/ml_intents.json', 'r', encoding='utf-8') as f:
                                        intents = json.load(f)
                                    
                                    found = False
                                    for i in intents['intents']:
                                        if i['tag'] == new_tag:
                                            i['patterns'].append(u.question)
                                            if new_resp: i['responses'].append(new_resp)
                                            found = True
                                            break
                                    if not found:
                                        intents['intents'].append({
                                            "tag": new_tag, "patterns": [u.question], "responses": [new_resp] if new_resp else []
                                        })
                                    
                                    with open('data/ml_intents.json', 'w', encoding='utf-8') as f:
                                        json.dump(intents, f, indent=2, ensure_ascii=False)
                                    
                                    # 3. Train Model
                                    if ml_bot:
                                        ml_bot.train_model()
                                        st.cache_resource.clear()
                                    
                                    # 4. Remove from Unanswered (So it doesn't reappear)
                                    session.delete(u)
                                    session.commit()
                                    
                                    st.success(f"Successfully learned pattern for '{new_tag}'!")
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Error updating intents: {e}")
                            else:
                                st.warning("Please provide a Tag (e.g., 'exam_dates') before adding to brain.")
                                    
                        if c_dismiss.button("🗑️ Dismiss", key=f"dms_{u.id}"):
                            session.delete(u)
                            session.commit()
                            st.rerun()
            else:
                st.success("All queries handled.")


    # TAB 6: Logs
    with tabs[5]:
        with get_db() as session:
            chats = session.query(ChatHistory, User).outerjoin(User, ChatHistory.user_id == User.id).order_by(ChatHistory.timestamp.desc()).limit(20).all()
            if chats:
                data = []
                for c, u in chats:
                    data.append({
                        "Time": c.timestamp.strftime("%H:%M:%S"),
                        "User": u.name if u else "Unknown",
                        "Message": c.message,
                        "Response": c.response
                    })
                st.dataframe(data, width="stretch")

def dept_admin_dashboard(cookie_manager):
    """Department Admin Dashboard"""
    st.title(f"🏫 Department Administration")
    if st.button("🚪 Logout"): logout_user(cookie_manager)
    
    with get_db() as session:
        user = session.query(User).get(st.session_state.user_id)
        dept = user.department if user else "Unknown"
    
    st.info(f"Department: {dept}")
    # ... (Scheduling logic similar to College Admin but filtered by Dept)
    # For brevity, implementing basic placeholder or simplified logic
    st.write("Department scheduling features here...")
