import streamlit as st
import re
import random
from datetime import datetime
from sqlalchemy import text
from src.database.connection import get_db
from src.database.models import User, StudentData, UnansweredQuery, ChatHistory
from src.config import DEPARTMENT_COURSES
from src.views.auth import logout_user

def clean_text(text):
    """Basic text preprocessing"""
    text = text.lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def get_student_response(query, user_id, ml_bot):
    """
    Main response function - Uses ML for query understanding.
    """
    original_query = query
    query_clean = clean_text(query)
    
    # ML Check
    ml_intent = None
    ml_confidence = 0.0
    ml_response = None
    
    ML_AVAILABLE = ml_bot is not None and ml_bot.model_trained
    
    if ML_AVAILABLE:
        ml_response, ml_intent, ml_confidence = ml_bot.get_response(original_query, return_confidence=True)
        
        # Check personalization
        personal_intents = ['my_exam_schedule', 'gpa_query', 'my_gpa', 'my_courses', 'my_fees']
        
        if ml_intent in personal_intents and ml_confidence >= 0.50:
            with get_db() as session:
                user = session.query(User).get(user_id)
                if user and not user.is_admin:
                    student = session.query(StudentData).filter_by(student_id=user.student_id).first()
                    if student:
                        if ml_intent in ['gpa_query', 'my_gpa']:
                            response = f"**📊 Your GPA Information**\n\n**Name:** {student.full_name}\n**Student ID:** {student.student_id}\n**Department:** {student.department}\n**Current Year:** {student.current_year}\n\n**GPA:** {student.gpa:.2f}\n\n*Keep up the good work!* 🎓"
                            return response, ml_intent, ml_confidence
                        
                        elif ml_intent == 'my_exam_schedule':
                            current_sem = getattr(student, 'current_semester', 'I') or 'I'
                            query_lower = original_query.lower()
                            show_mid = 'mid' in query_lower or 'midterm' in query_lower
                            show_final = 'final' in query_lower
                            
                            if not show_mid and not show_final:
                                show_mid = show_final = True
                            
                            try:
                                sql = """
                                SELECT course_code, course_name, exam_type, exam_date, exam_time, location
                                FROM exam_schedule
                                WHERE department = :dept AND year = :year AND semester = :sem
                                ORDER BY exam_type, exam_date
                                """
                                # Normalize year format? Database has 'Year 1', student.current_year has 'Year 1'
                                result = session.execute(text(sql), {
                                    'dept': student.department,
                                    'year': student.current_year, 
                                    'sem': current_sem
                                })
                                exams = result.fetchall()
                                
                                if exams:
                                    mid_exams_data = [] # Store tuples/dicts instead of strings
                                    final_exams_data = []
                                    today_date = datetime.today().date()
                                    
                                    for exam in exams:
                                        try:
                                            code = exam.course_code 
                                            name = exam.course_name
                                            etype = exam.exam_type
                                            edate = exam.exam_date
                                            etime = exam.exam_time
                                            eloc = exam.location
                                        except:
                                            code, name, etype, edate, etime, eloc = exam

                                        if edate and edate < today_date:
                                            continue 
                                        
                                        date_str = edate.strftime('%b %d, %Y') if edate else 'TBA'
                                        
                                        # Time formatting
                                        time_str = 'TBA'
                                        if etime:
                                            try:
                                                # If it's a time object
                                                time_str = etime.strftime("%I:%M %p")
                                            except:
                                                # If it's a string, try to parse or leave as is
                                                time_str = str(etime)

                                        loc_str = str(eloc) if eloc else 'TBA'
                                        course_str = f"**{code}** ({name})"
                                        
                                        row = f"| {course_str} | {date_str} | {time_str} | {loc_str} |"
                                        
                                        if str(etype).lower() == 'midterm':
                                            mid_exams_data.append(row)
                                        elif str(etype).lower() == 'final':
                                            final_exams_data.append(row)
                                
                                    response_parts = [f"**📅 Your Exam Schedule**\n"]
                                    response_parts.append(f"**Name:** {student.full_name}")
                                    response_parts.append(f"**Department:** {student.department} ({student.current_year}, Sem {current_sem})\n")
                                    
                                    if show_mid and mid_exams_data:
                                        response_parts.append("### 🔵 MIDTERM EXAMS")
                                        response_parts.append("| Course | Date | Time | Location |")
                                        response_parts.append("| :--- | :--- | :--- | :--- |")
                                        response_parts.extend(mid_exams_data)
                                        response_parts.append("")
                                    
                                    if show_final and final_exams_data:
                                        response_parts.append("### 🔴 FINAL EXAMS")
                                        response_parts.append("| Course | Date | Time | Location |")
                                        response_parts.append("| :--- | :--- | :--- | :--- |")
                                        response_parts.extend(final_exams_data)
                                        response_parts.append("")
                                    
                                    if (show_mid and not mid_exams_data) or (show_final and not final_exams_data):
                                        exam_type_str = []
                                        if show_mid and not mid_exams_data: exam_type_str.append("Midterm")
                                        if show_final and not final_exams_data: exam_type_str.append("Final")
                                        response_parts.append(f"ℹ️ No {' or '.join(exam_type_str)} exams scheduled yet.")
                                    
                                    response_parts.append("*Please bring your student ID to all exams.*")
                                    response = "\n".join(response_parts)
                                else:
                                    response = f"**📅 Your Exam Schedule**\n\n**Name:** {student.full_name}\n\nNo exams found for {student.department} ({student.current_year}, Sem {current_sem}).\nPlease check with your department or try again later."
                            except Exception as db_error:
                                response = f"**📅 Your Exam Schedule**\n\nSorry, I couldn't retrieve your exam schedule at this time. Please try again later. ({db_error})"
                            
                            return response, ml_intent, ml_confidence

                        elif ml_intent == 'my_courses':
                            dept_info = DEPARTMENT_COURSES.get('departments', {}).get(student.department, {})
                            current_sem = getattr(student, 'current_semester', 'I') or 'I'
                            current_year = student.current_year
                            
                            # Decide if user wants current or next semester
                            query_lower = original_query.lower()
                            is_next_sem = 'next' in query_lower
                            
                            target_sem = current_sem
                            target_year = current_year
                            
                            if is_next_sem:
                                if current_sem == 'I':
                                    target_sem = 'II'
                                elif current_sem == 'II':
                                    target_sem = 'I'
                                    # Extract year number and increment
                                    try:
                                        year_num = int(re.search(r'\d+', current_year).group())
                                        target_year = f"Year {year_num + 1}"
                                    except:
                                        pass
                            
                            year_course_info = dept_info.get('years', {}).get(target_year, {})
                            dept_courses = year_course_info.get('semesters', {}).get(target_sem, [])
                            
                            title = "**📚 Next Semester Courses**" if is_next_sem else "**📚 Your Registered Courses**"
                            
                            if dept_courses:
                                courses_list = []
                                total_credits = 0
                                for course in dept_courses:
                                    if isinstance(course, dict):
                                        code = course.get('code', 'N/A')
                                        name = course.get('name', 'N/A')
                                        credits = course.get('credit_hours', 0)
                                        instructor = course.get('instructor', 'TBA')
                                        total_credits += credits
                                        courses_list.append(f"**{code}** - {name}\n   📊 Credits: {credits} | 👨‍🏫 Instructor: {instructor}")
                                    else:
                                        courses_list.append(f"• {course}")
                                
                                courses_text = '\n\n'.join(courses_list)
                                response = f"{title}\n\n**Name:** {student.full_name}\n**Department:** {student.department}\n**Year:** {target_year} | **Sem:** {target_sem}\n\n{courses_text}\n\n**Summary:**\n• Total Courses: {len(dept_courses)}\n• Total Credit Hours: {total_credits}"
                            else:
                                response = f"{title}\n\nCourse list not configured for {student.department} {target_year} {target_sem}."
                            return response, ml_intent, ml_confidence

                        elif ml_intent == 'my_fees':
                            status = "✅ Paid" if student.fees_due == 0 else "⚠️ Balance Due"
                            response = f"**💰 Your Fees Balance**\n\n**Name:** {student.full_name}\n**Department:** {student.department}\n\n**Fees Due:** {student.fees_due:,} Birr\n**Status:** {status}\n\n**Payment Info:**\n• Commercial Bank of Ethiopia\n• Account: DBU Fees Collection"
                            return response, ml_intent, ml_confidence
        
        # ML Response Check
        if ml_response and ml_confidence >= 0.50:
            return ml_response, ml_intent, ml_confidence

    # Fallback
    with get_db() as session:
        try:
            existing = session.query(UnansweredQuery).filter_by(question=original_query).first()
            if existing:
                existing.count += 1
                existing.timestamp = datetime.utcnow()
                existing.resolved = False
            else:
                new_query = UnansweredQuery(question=original_query)
                session.add(new_query)
            # Commit handled by context manager on exit if no exception
        except Exception as e:
            print(f"Logging error: {e}")
    
    fallback_options = [
        "I'm not confident about that answer. Please try asking university-related questions.",
        "I couldn't understand that clearly. Try rephrasing your university-related query."
    ]
    return random.choice(fallback_options), "fallback", ml_confidence


def student_profile_section():
    """Student Profile Management"""
    st.title("👤 Change Password")
    
    with get_db() as session:
        user = session.query(User).get(st.session_state.user_id)
        if not user:
            st.error("User not found.")
            return

        with st.container():
            st.markdown('<div class="profile-section">', unsafe_allow_html=True)
            c1, c2 = st.columns([1, 2])
            with c1:
                st.info(f"**Student ID:** {user.student_id}")
                st.caption(f"Role: {user.role.title()}")
                st.markdown(f"**Name:** {user.name}")
            
            with c2:
                with st.form("update_profile_form"):
                    st.subheader("Update Credentials")
                    current_pass = st.text_input("Current Password", type="password")
                    st.divider()
                    new_pass = st.text_input("New Password", type="password")
                    confirm_pass = st.text_input("Confirm Password", type="password")
                    
                    if st.form_submit_button("💾 Update Password", type="primary"):
                        if not user.check_password(current_pass):
                            st.error("Current Password is incorrect")
                        elif new_pass != confirm_pass:
                            st.error("Passwords do not match")
                        else:
                            user.set_password(new_pass)
                            st.success("Password Updated!")
                            # Session auto-commits


import time

def student_chat_interface(ml_bot, cookie_manager):
    """Main student chat interface"""
    # ... (Sidebar and Chat logic)
    with st.sidebar:
        st.markdown(f"### 👋 Hi, {st.session_state.user_name}")
        page = st.radio("Navigation", ["💬 Chat", "👤 Profile"], label_visibility="collapsed")
        st.divider()
        if st.button("🚪 Logout", width="stretch", type="primary"):
            logout_user(cookie_manager)
    
    if page == "👤 Profile":
        student_profile_section()
    else:
        # Chat Interface
        st.title("🎓 Student Assistant")
        
        if 'chat_loaded' not in st.session_state:
            st.session_state.messages = []
            with get_db() as session:
                # Load persistent history
                history = session.query(ChatHistory).filter_by(user_id=st.session_state.user_id).order_by(ChatHistory.timestamp).limit(50).all()
                for h in history:
                    st.session_state.messages.append({"role": "user", "content": h.message})
                    st.session_state.messages.append({"role": "assistant", "content": h.response})
            st.session_state.chat_loaded = True

        # Display History
        if 'messages' not in st.session_state:
            st.session_state.messages = []
        
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                 st.markdown(f'<div class="user-bubble">{msg["content"]}</div>', unsafe_allow_html=True)
            else:
                 st.markdown(f'<div class="bot-bubble">{msg["content"]}</div>', unsafe_allow_html=True)
        
        # Input
        if prompt := st.chat_input("Ask about exams, courses, or GPA..."):
            st.markdown(f'<div class="user-bubble">{prompt}</div>', unsafe_allow_html=True)
            st.session_state.messages.append({"role": "user", "content": prompt})
            
            # Get response
            response, intent, conf = get_student_response(prompt, st.session_state.user_id, ml_bot)
            
            # Typing Animation
            message_placeholder = st.empty()
            full_response = ""
            for chunk in response.split():
                full_response += chunk + " "
                message_placeholder.markdown(f'<div class="bot-bubble">{full_response}▌</div>', unsafe_allow_html=True)
                time.sleep(0.05)
            
            # Final clean state
            message_placeholder.markdown(f'<div class="bot-bubble">{response}</div>', unsafe_allow_html=True)
            st.session_state.messages.append({"role": "assistant", "content": response})
            
            # Save to DB
            with get_db() as session:
                chat = ChatHistory(
                    user_id=st.session_state.user_id,
                    message=prompt,
                    response=response,
                    intent=intent,
                    confidence=conf
                )
                session.add(chat)
            
            # Auto-scroll using JavaScript (Hack for Streamlit)
            st.markdown("""
            <script>
            var element = window.parent.document.querySelector('.stChatMessage');
            if (element) {
                element.scrollIntoView({behavior: "smooth", block: "end", inline: "nearest"});
            }
            </script>
            """, unsafe_allow_html=True)
