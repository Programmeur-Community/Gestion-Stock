import os
import datetime

class Config:
  SECRET_KEY = os.getenv("FLASK_SECRET_KEY")

  SECURITY_PASSWORD_SALT = os.getenv("SECURITY_PASSWORD_SALT")

  # Register
  SECURITY_REGISTERABLE = False

  # Login
  SECURITY_LOGIN_USER_TEMPLATE = "security/login_user.html"
  SECURITY_VERIFY_TEMPLATE = "security/verify.html"
  SECURITY_TRACKABLE = True

  # Logout
  SECURITY_LOGOUT_METHODS = None

  # 2FA
  SECURITY_TWO_FACTOR = False
  SECURITY_TWO_FACTOR_ENABLED_METHODS = ["email"]
  # SECURITY_TWO_FACTOR_SETUP_TEMPLATE = "security/two_factor_setup.html"

  # Reset/Forgot password
  SECURITY_RECOVERABLE = True
  # SECURITY_RESET_PASSWORD_TEMPLATE = "security/reset_password.html"
  SECURITY_FORGOT_PASSWORD_TEMPLATE = "security/forgot_password.html"

  # Change email
  SECURITY_CHANGE_EMAIL = True
  SECURITY_CHANGE_EMAIL_TEMPLATE = "security/change_email.html"
  SECURITY_POST_CHANGE_EMAIL_VIEW = "main.manage_account"

  # Change password
  SECURITY_CHANGEABLE = True
  SECURITY_CHANGE_URL = "/change-password"
  SECURITY_CHANGE_PASSWORD_TEMPLATE = "security/change_password.html"
  SECURITY_SEND_PASSWORD_CHANGE_EMAIL = False
  SECURITY_POST_CHANGE_VIEW = "main.manage_account"

  # Cookies
  SECURITY_REMEMBER_EXPIRATION = datetime.timedelta(days=14)
  PERMANENT_SESSION_LIFETIME = datetime.timedelta(days=3)
  REMEMBER_COOKIE_SAMESITE = "lax"
  SESSION_COOKIE_SAMESITE = "lax"
  SESSION_COOKIE_SECURE = True

  # DB
  SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URI")
  SQLALCHEMY_TRACK_MODIFICATIONS = False
