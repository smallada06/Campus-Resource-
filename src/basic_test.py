"""
Basic functionality test for Campus Resource Hub.

This test verifies that the basic components are working
without requiring database setup.
"""

def test_basic_functionality():
    """Test basic Python functionality and imports."""
    
    print("🧪 Running Basic Functionality Tests")
    print("=" * 50)
    
    # Test 1: Python environment
    print("1. Testing Python environment...")
    import sys
    print(f"   ✅ Python version: {sys.version}")
    
    # Test 2: Flask import
    print("2. Testing Flask import...")
    try:
        import flask
        print(f"   ✅ Flask version: {flask.__version__}")
    except ImportError as e:
        print(f"   ❌ Flask import failed: {e}")
        return False
    
    # Test 3: SQLAlchemy import
    print("3. Testing SQLAlchemy import...")
    try:
        import sqlalchemy
        print(f"   ✅ SQLAlchemy version: {sqlalchemy.__version__}")
    except ImportError as e:
        print(f"   ❌ SQLAlchemy import failed: {e}")
        return False
    
    # Test 4: Flask extensions
    print("4. Testing Flask extensions...")
    try:
        from flask_sqlalchemy import SQLAlchemy
        from flask_login import LoginManager
        from flask_bcrypt import Bcrypt
        print("   ✅ Flask extensions imported successfully")
    except ImportError as e:
        print(f"   ❌ Flask extensions import failed: {e}")
        return False
    
    # Test 5: Configuration
    print("5. Testing configuration...")
    try:
        import os
        import sys
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from config import Config, DevelopmentConfig, TestingConfig
        print("   ✅ Configuration classes imported successfully")
    except ImportError as e:
        print(f"   ❌ Configuration import failed: {e}")
        return False
    
    # Test 6: Basic Flask app creation
    print("6. Testing basic Flask app creation...")
    try:
        from flask import Flask
        app = Flask(__name__)
        app.config['SECRET_KEY'] = 'test-secret-key'
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        
        # Test basic route
        @app.route('/test')
        def test_route():
            return "Hello, Campus Resource Hub!"
        
        # Test app creation
        with app.app_context():
            assert app.config['SECRET_KEY'] == 'test-secret-key'
            print("   ✅ Basic Flask app created successfully")
    except Exception as e:
        print(f"   ❌ Flask app creation failed: {e}")
        return False
    
    # Test 7: Environment variables
    print("7. Testing environment configuration...")
    try:
        from dotenv import load_dotenv
        load_dotenv()
        print("   ✅ Environment configuration working")
    except Exception as e:
        print(f"   ❌ Environment configuration failed: {e}")
        return False
    
    # Test 8: Database connection (without models)
    print("8. Testing database connection...")
    try:
        from flask_sqlalchemy import SQLAlchemy
        db = SQLAlchemy()
        db.init_app(app)
        
        with app.app_context():
            # Test connection with SQLAlchemy 2.0 syntax
            with db.engine.connect() as connection:
                result = connection.execute(db.text("SELECT 1 as test")).fetchone()
                assert result[0] == 1
            print("   ✅ Database connection working")
    except Exception as e:
        print(f"   ❌ Database connection failed: {e}")
        return False
    
    # Test 9: Bcrypt password hashing
    print("9. Testing password hashing...")
    try:
        from flask_bcrypt import Bcrypt
        bcrypt = Bcrypt(app)
        
        password = "testpassword123"
        hashed = bcrypt.generate_password_hash(password).decode('utf-8')
        assert bcrypt.check_password_hash(hashed, password)
        assert not bcrypt.check_password_hash(hashed, "wrongpassword")
        print("   ✅ Password hashing working")
    except Exception as e:
        print(f"   ❌ Password hashing failed: {e}")
        return False
    
    # Test 10: User role enums
    print("10. Testing user roles...")
    try:
        import sys
        import os
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from models.user import UserRole
        
        assert UserRole.STUDENT.value == "student"
        assert UserRole.STAFF.value == "staff"
        assert UserRole.ADMIN.value == "admin"
        print("   ✅ User roles working")
    except Exception as e:
        print(f"   ❌ User roles failed: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 ALL BASIC FUNCTIONALITY TESTS PASSED!")
    print("✅ The Campus Resource Hub environment is ready for development")
    return True


def test_file_structure():
    """Test that all required files and directories exist."""
    
    print("\n🗂️  Testing File Structure")
    print("=" * 50)
    
    import os
    
    required_files = [
        'app.py',
        'config.py',
        'test_app.py',
        'models/__init__.py',
        'models/user.py',
        'models/resource.py',
        'models/booking.py',
        'models/message.py',
        'controllers/__init__.py',
        'controllers/auth.py',
        'controllers/resources.py',
        'data_access/__init__.py',
        'data_access/base.py',
        'data_access/user_data_access.py',
        'views/base.html',
        'views/home.html',
        'static/css/styles.css',
        'static/js/main.js',
        'tests/conftest.py',
        'tests/test_user.py',
        'utils/__init__.py',
        'utils/decorators.py'
    ]
    
    missing_files = []
    existing_files = []
    
    for file_path in required_files:
        if os.path.exists(file_path):
            existing_files.append(file_path)
            print(f"   ✅ {file_path}")
        else:
            missing_files.append(file_path)
            print(f"   ❌ {file_path}")
    
    print(f"\n📊 File Structure Summary:")
    print(f"   ✅ Existing files: {len(existing_files)}")
    print(f"   ❌ Missing files: {len(missing_files)}")
    
    if missing_files:
        print(f"\n⚠️  Missing files that should be created:")
        for file_path in missing_files:
            print(f"      - {file_path}")
    
    return len(missing_files) == 0


if __name__ == "__main__":
    print("🚀 Campus Resource Hub - Basic Functionality Test")
    print("=" * 60)
    
    # Run basic functionality test
    basic_test_passed = test_basic_functionality()
    
    # Run file structure test
    structure_test_passed = test_file_structure()
    
    print("\n" + "=" * 60)
    print("📋 FINAL TEST SUMMARY")
    print("=" * 60)
    
    if basic_test_passed:
        print("✅ Basic Functionality: PASSED")
    else:
        print("❌ Basic Functionality: FAILED")
    
    if structure_test_passed:
        print("✅ File Structure: COMPLETE")
    else:
        print("⚠️  File Structure: SOME FILES MISSING")
    
    if basic_test_passed and structure_test_passed:
        print("\n🎉 OVERALL RESULT: READY FOR DEVELOPMENT!")
        print("💡 You can now:")
        print("   1. Run the development server: python test_app.py")
        print("   2. Start implementing features")
        print("   3. Write more specific tests")
    elif basic_test_passed:
        print("\n✅ OVERALL RESULT: CORE FUNCTIONALITY WORKING!")
        print("💡 The basic setup is functional, but some files need to be created")
    else:
        print("\n❌ OVERALL RESULT: SETUP ISSUES DETECTED")
        print("💡 Please check the error messages above and fix the issues")
