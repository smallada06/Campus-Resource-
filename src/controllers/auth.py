"""
Authentication controller for the Campus Resource Hub application.

This module handles user authentication, registration, login, logout,
and password management routes.

Author: AiDD 2025
Date: October 28, 2025
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from urllib.parse import urlparse
from models.user import User, UserRole
from data_access.user_data_access import UserDataAccess
from utils.security import hash_password, verify_password
from forms import LoginForm, RegistrationForm, ProfileEditForm, ChangePasswordForm, ForgotPasswordForm, ResetPasswordForm
# from forms.auth_forms import LoginForm, RegistrationForm, PasswordResetForm

# Create blueprint
auth_bp = Blueprint('auth', __name__)

# Initialize data access
user_da = UserDataAccess()


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """
    Handle user login.
    
    GET: Display login form
    POST: Process login credentials
    """
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        password = form.password.data
        remember_me = form.remember_me.data
        
        # Authenticate user
        user = user_da.authenticate_user(email, password)
        
        if user:
            login_user(user, remember=remember_me)
            flash(f'Welcome back, {user.name}!', 'success')
            
            # Redirect to next page or dashboard
            next_page = request.args.get('next')
            if not next_page or urlparse(next_page).netloc != '':
                next_page = url_for('dashboard')
            
            return redirect(next_page)
        else:
            flash('Invalid email or password. Please try again.', 'error')
    
    return render_template('auth/login.html', title='Sign In', form=form)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """
    Handle user registration.
    
    GET: Display registration form
    POST: Process new user registration
    """
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegistrationForm()
    
    if form.validate_on_submit():
        name = form.name.data.strip()
        email = form.email.data.lower().strip()
        password = form.password.data
        department = form.department.data.strip() if form.department.data else None
        # Determine role from form
        try:
            role = UserRole(form.role.data)
        except Exception:
            role = UserRole.STUDENT

        # If student role is selected, require student_class
        student_id = form.student_id.data.strip() if form.student_id.data else None
        student_class = form.student_class.data if form.student_class.data else None
        if role == UserRole.STUDENT and not student_class:
            flash('Please select your class when registering as a student.', 'error')
            return render_template('auth/register.html', title='Register', form=form)
        
        # Check if email already exists
        if user_da.find_by_email(email):
            flash('An account with this email already exists.', 'error')
            return render_template('auth/register.html', title='Register', form=form)
        
        # Create new user
        user = user_da.create_user(
            name=name,
            email=email,
            password=password,
            role=role,
            department=department,
            student_id=student_id,
            student_class=student_class
        )
        
        if user:
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash('Registration failed. Please try again.', 'error')
    
    return render_template('auth/register.html', title='Register', form=form)


@auth_bp.route('/logout')
@login_required
def logout():
    """Handle user logout."""
    user_name = current_user.name
    logout_user()
    flash(f'Goodbye, {user_name}! You have been logged out.', 'info')
    return redirect(url_for('index'))


@auth_bp.route('/profile')
@login_required
def profile():
    """Display user profile page."""
    user_stats = {
        'total_bookings': len(current_user.get_active_bookings()),
        'owned_resources': current_user.get_owned_resources_count(),
        'reviews_given': current_user.reviews.count()
    }
    
    return render_template('auth/profile.html', 
                         title='My Profile', 
                         user=current_user,
                         stats=user_stats)


@auth_bp.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    """
    Handle profile editing.
    
    GET: Display profile edit form
    POST: Process profile updates
    """
    form = ProfileEditForm(obj=current_user)
    
    if form.validate_on_submit():
        # Implement profile update logic
        name = form.name.data.strip()
        department = form.department.data.strip() if form.department.data else None
        student_id = form.student_id.data.strip() if form.student_id.data else None
        bio = form.bio.data.strip() if form.bio.data else None
        
        success = user_da.update(current_user.user_id, 
                               name=name, 
                               department=department,
                               student_id=student_id,
                               bio=bio)
        
        if success:
            flash('Profile updated successfully!', 'success')
            return redirect(url_for('auth.profile'))
        else:
            flash('Profile update failed. Please try again.', 'error')
    
    return render_template('auth/edit_profile.html', 
                         title='Edit Profile', 
                         form=form,
                         user=current_user)


@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """
    Handle password change.
    
    GET: Display password change form
    POST: Process password change
    """
    form = ChangePasswordForm()
    
    if form.validate_on_submit():
        current_password = form.current_password.data
        new_password = form.new_password.data
        
        # Validate current password
        if not verify_password(current_password, current_user.password_hash):
            flash('Current password is incorrect.', 'error')
            return render_template('auth/change_password.html', 
                                 title='Change Password', 
                                 form=form)
        
        # Update password
        new_password_hash = hash_password(new_password)
        success = user_da.update(current_user.user_id, password_hash=new_password_hash)
        
        if success:
            flash('Password changed successfully!', 'success')
            return redirect(url_for('auth.profile'))
        else:
            flash('Password change failed. Please try again.', 'error')
            flash('Password must be at least 8 characters long.', 'error')
            return render_template('auth/change_password.html', 
                                 title='Change Password', 
                                 form=form)
        
        # Change password
        success = user_da.change_password(current_user.user_id, new_password)
        
        if success:
            flash('Password changed successfully!', 'success')
            return redirect(url_for('auth.profile'))
        else:
            flash('Password change failed. Please try again.', 'error')
    
    return render_template('auth/change_password.html', 
                         title='Change Password', 
                         form=form)


@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """
    Handle forgotten password requests.
    
    GET: Display forgot password form
    POST: Process password reset request
    """
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = ForgotPasswordForm()
    
    if form.validate_on_submit():
        email = form.email.data.lower().strip()
        user = user_da.find_by_email(email)
        
        if user:
            # Generate password reset token and store it (simplified implementation)
            from utils.security import generate_reset_token
            reset_token = generate_reset_token()
            
            # Store token in session for demo (in production, use database and email)
            session['password_reset_token'] = reset_token
            session['password_reset_email'] = email
            
            flash(f'Password reset token generated: {reset_token}. In production, this would be emailed to you.', 'info')
        else:
            # Don't reveal whether the email exists or not
            flash('If an account with that email exists, you will receive password reset instructions.', 'info')
        
        return redirect(url_for('auth.login'))
    
    return render_template('auth/forgot_password.html', 
                         title='Reset Password', 
                         form=form)


@auth_bp.route('/reset-password/<token>')
def reset_password(token):
    """
    Handle password reset with token.
    
    Args:
        token (str): Password reset token
    """
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    # Implement token validation and password reset
    form = ResetPasswordForm()
    
    # Validate token (simplified - check session)
    stored_token = session.get('password_reset_token')
    stored_email = session.get('password_reset_email')
    
    if not stored_token or stored_token != token:
        flash('Invalid or expired password reset token.', 'error')
        return redirect(url_for('auth.login'))
    
    if form.validate_on_submit():
        # Find user by email
        user = user_da.find_by_email(stored_email)
        if user:
            # Update password
            new_password_hash = hash_password(form.password.data)
            success = user_da.update(user.user_id, password_hash=new_password_hash)
            
            if success:
                # Clear session data
                session.pop('password_reset_token', None)
                session.pop('password_reset_email', None)
                
                flash('Password reset successfully! You can now log in with your new password.', 'success')
                return redirect(url_for('auth.login'))
            else:
                flash('Password reset failed. Please try again.', 'error')
        else:
            flash('User not found.', 'error')
    
    return render_template('auth/reset_password.html', title='Reset Password', form=form, token=token)


# Error handlers for auth blueprint
@auth_bp.errorhandler(404)
def not_found_error(error):
    """Handle 404 errors in auth routes."""
    return render_template('errors/404.html'), 404


@auth_bp.errorhandler(500)
def internal_error(error):
    """Handle 500 errors in auth routes."""
    return render_template('errors/500.html'), 500


# Context processor for auth blueprint
@auth_bp.context_processor
def inject_auth_data():
    """Inject authentication-related data into templates."""
    return {
        'user_roles': UserRole,
        'current_user_role': current_user.role if current_user.is_authenticated else None
    }
