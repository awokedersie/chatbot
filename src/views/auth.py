import streamlit as st
import time
import re
from datetime import datetime, timedelta
from src.database.connection import get_db
from src.database.models import User, StudentData
from src.config import DEPARTMENT_COURSES

def login_user(email, password, cookie_manager):
    """Authenticate user and create session"""
    with get_db() as session:
        try:
            user = session.query(User).filter_by(email=email.lower().strip()).first()
            
            if user and user.check_password(password):
                # Set session state
                st.session_state.user_id = user.id
                st.session_state.is_admin = user.is_admin
                st.session_state.user_name = user.name
                st.session_state.role = user.role  # Captured role
                st.session_state.logged_out = False
                
                # Set cookie for persistence
                try:
                    expires = datetime.utcnow() + timedelta(days=1)
                    if cookie_manager:
                        cookie_manager.set('user_token', str(user.id), expires_at=expires)
                except Exception as e:
                    print(f"Cookie error: {e}")
                
                time.sleep(0.3)
                st.rerun()
            else:
                st.error("❌ Invalid email or password")
        except Exception as e:
            st.error(f"Login error: {e}")

def logout_user(cookie_manager):
    """Clear session and logout"""
    try:
        if cookie_manager:
            cookie_manager.delete('user_token')
    except:
        pass
    
    st.session_state.logged_out = True
    st.session_state.user_id = None
    st.session_state.is_admin = False
    st.session_state.role = None
    st.session_state.user_name = None
    
    # Clear chat-related session state
    keys_to_clear = ['messages', 'chat_loaded', 'editing_student']
    for k in keys_to_clear:
        if k in st.session_state:
            del st.session_state[k]
    
    time.sleep(0.3)
    st.rerun()

def validate_registration(name, email, password, confirm_password):
    """Validate registration form inputs"""
    errors = []
    
    # Name validation
    if not name.strip():
        errors.append("Full Name is required")
    elif len(name.strip()) < 2:
        errors.append("Full Name must be at least 2 characters")
    
    # Email validation
    if not email.strip():
        errors.append("Email is required")
    else:
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email.strip()):
            errors.append("Please enter a valid email address")
    
    # Password validation
    if not password:
        errors.append("Password is required")
    else:
        if len(password) < 6:
            errors.append("Password must be at least 6 characters")
        if not any(c.isalpha() for c in password):
            errors.append("Password must contain at least one letter")
        if not any(c.isdigit() for c in password):
            errors.append("Password must contain at least one number")
    
    # Confirm password
    if password != confirm_password:
        errors.append("Passwords do not match")
    
    return errors

def login_page(cookie_manager):
    """Login and registration page (Modern UI)"""
    # Centering Layout
    c1, c2, c3 = st.columns([1, 1.2, 1])
    
    with c2:
        st.markdown("<br><br>", unsafe_allow_html=True) # Top spacer
        
        st.markdown(
            """
            <style>
            /* Force Login Container Styling */
            [data-testid="stVerticalBlockBorderWrapper"] {
                border: 2px solid #4f46e5 !important; /* Deep Indigo Border */
                background-color: white !important;
                box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1) !important;
            }
            </style>
            """,
            unsafe_allow_html=True
        )
        
        # Glass Card Container
        with st.container(border=True):
            st.markdown('<h2 style="text-align: center; margin-bottom: 0.5rem; background: -webkit-linear-gradient(45deg, #1e293b, #475569); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">🎓 University Portal</h2>', unsafe_allow_html=True)
            st.markdown('<p style="text-align: center; color: #64748b; margin-bottom: 2rem;">Student & Staff Access</p>', unsafe_allow_html=True)
            
            if 'show_register' not in st.session_state:
                st.session_state.show_register = False
            
            if st.session_state.show_register:
                # ... (register code omitted for brevity in search match, but context needed)
                # Actually I should only match the blocks I change.
                pass
            
            # ...
            # I will use separate chunks.
            
            if 'show_register' not in st.session_state: st.session_state.show_register = False
            if 'show_forgot' not in st.session_state: st.session_state.show_forgot = False
            
            if st.session_state.show_register:
                # --- REGISTER MODE ---
                st.caption("📝 Create New Account")
                new_name = st.text_input("Full Name", placeholder="Enter your full name")
                new_email = st.text_input("Email", placeholder="Enter your student email") 
                new_username = st.text_input("Username", placeholder="Enter your username")
                
                c_p1, c_p2 = st.columns(2)
                new_pass = c_p1.text_input("Password", type="password")
                new_pass_confirm = c_p2.text_input("Confirm", type="password")
                
                # Departments & Info
                dept_options = list(DEPARTMENT_COURSES.get('departments', {}).keys())
                if not dept_options: dept_options = ["Computer Science", "Information Technology", "Software Engineering", "Information Systems"]
                
                c_d1, c_d2 = st.columns(2)
                new_department = c_d1.selectbox("Department", dept_options)
                new_year = c_d2.selectbox("Year", ["Year 1", "Year 2", "Year 3", "Year 4"])
                
                c_x1, c_x2 = st.columns(2)
                new_sex = c_x1.selectbox("Sex", ["Male", "Female"])
                new_age = c_x2.number_input("Age", min_value=16, max_value=60, value=18)
                
                st.markdown("###")
                if st.button("Create Account", type="primary", width="stretch"):
                    errors = validate_registration(new_name, new_email, new_pass, new_pass_confirm)
                    if not new_username: errors.append("Username is required")
                    
                    if errors:
                        for e in errors: st.error(f"❌ {e}")
                    else:
                        reg_success = False
                        with get_db() as session:
                            try:
                                if session.query(User).filter((User.email==new_email.strip().lower()) | (User.username==new_username.strip())).first():
                                    st.error("❌ Email or Username already exists")
                                else:
                                    last_u = session.query(User).filter(User.student_id.like('DBU%')).order_by(User.id.desc()).first()
                                    next_num = int(last_u.student_id[3:]) + 1 if (last_u and last_u.student_id) else 1
                                    student_id = f"DBU{str(next_num).zfill(3)}"
                                    
                                    user = User(
                                        student_id=student_id, name=new_name.strip(), 
                                        email=new_email.strip().lower(),
                                        department=new_department, year=new_year, 
                                        username=new_username.strip(), sex=new_sex, age=new_age
                                    )
                                    user.set_password(new_pass)
                                    
                                    s_data = StudentData(
                                        student_id=student_id, full_name=new_name.strip(), 
                                        email=new_email.strip().lower(),
                                        department=new_department, current_year=new_year, current_semester='I'
                                    )
                                    session.add(user)
                                    session.add(s_data)
                                    session.commit() # Explicit commit
                                    reg_success = True
                            except Exception as e:
                                st.error(f"Error: {e}")
                        
                        if reg_success:
                            st.success(f"✅ Created! ID: {student_id}")
                            time.sleep(1.5)
                            st.session_state.show_register = False
                            st.rerun()
                
                if st.button("⬅️ Back to Login", width="stretch"):
                    st.session_state.show_register = False
                    st.rerun()

            elif st.session_state.show_forgot:
                 st.caption("🔒 Reset Your Password")
                 st.markdown('<div style="background-color: #f1f5f9; padding: 15px; border-radius: 8px; margin-bottom: 20px;">'
                             'Enter your <b>Student ID</b> and <b>registered Email</b> to verify your identity.'
                             '</div>', unsafe_allow_html=True)
                 
                 f_id = st.text_input("Student ID", placeholder="e.g. DBU001")
                 f_email = st.text_input("Registered Email", placeholder="Enter your email")
                 
                 if 'reset_verified' not in st.session_state:
                     st.session_state.reset_verified = False

                 if st.button("Verify Identity", type="primary", width="stretch"):
                     with get_db() as session:
                         user = session.query(User).filter(
                             User.student_id == f_id.strip(),
                             User.email == f_email.strip().lower()
                         ).first()
                         
                         if user:
                             st.session_state.reset_verified = True
                             st.session_state.reset_user_id = user.id
                             st.success("✅ Identity Verified! You can now set a new password.")
                         else:
                             st.error("❌ Student ID and Email do not match our records.")

                 if st.session_state.reset_verified:
                     st.divider()
                     new_p = st.text_input("New Password", type="password")
                     confirm_p = st.text_input("Confirm New Password", type="password")
                     
                     if st.button("💾 Set New Password", type="primary"):
                         if len(new_p) < 6:
                             st.error("❌ Password must be at least 6 characters")
                         elif new_p != confirm_p:
                             st.error("❌ Passwords do not match")
                         else:
                             with get_db() as session:
                                 user = session.query(User).get(st.session_state.reset_user_id)
                                 if user:
                                     user.set_password(new_p)
                                     session.commit()
                                     st.success("🎉 Password reset successful! You can now log in.")
                                     time.sleep(1.5)
                                     st.session_state.show_forgot = False
                                     st.session_state.reset_verified = False
                                     st.rerun()
                 
                 if st.button("⬅️ Back to Login", key="back_login_forgot"):
                     st.session_state.show_forgot = False
                     st.session_state.reset_verified = False
                     st.rerun()

            else:
                # --- LOGIN MODE ---
                email = st.text_input("Email", placeholder="Enter your email", key="login_email")
                password = st.text_input("Password", type="password", key="login_password")
                
                st.markdown("###")
                
                # Custom layout: [Sign In]  [Text]  [Sign Up]
                c_sign_in, c_text, c_sign_up = st.columns([1, 1.2, 0.8])
                
                with c_sign_in:
                    if st.button("Sign In", type="primary", width="stretch"):
                        email_val = st.session_state.get("login_email", "").strip()
                        pass_val = st.session_state.get("login_password", "") # Passwords should rarely be trimmed automatically
                        
                        if email_val and pass_val:
                            login_user(email_val, pass_val, cookie_manager)
                        else:
                            st.error(f"❌ Please enter both email and password")

                with c_text:
                     st.markdown("<div style='text-align: right; font-size: 1.0em; font-weight: 500; margin-top: 8px; color: #64748b;'>Don't have an account?</div>", unsafe_allow_html=True)
                
                with c_sign_up:
                    if st.button("Sign Up", width="stretch"):
                        st.session_state.show_register = True
                        st.rerun()

                # --- FORGOT PASSWORD LINK ---
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("Forgot Password?", key="forgot_btn", help="Reset your password using Student ID and Email"):
                    st.session_state.show_forgot = True
                    st.rerun()


                

