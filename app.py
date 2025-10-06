
# =============================================================================
# ระบบโฮงเกือหมา มหาวิทยาลัยอุบลราชธานี
# ไฟล์หลัก: app.py - ระบบจัดการสุนัขและหมาจร
# =============================================================================

# 📦 1. การ Import และ Configuration
# =============================================================================
# Import ไลบรารีที่จำเป็นสำหรับการทำงานของระบบ
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, render_template_string
from werkzeug.utils import secure_filename  # ระบบความปลอดภัยไฟล์
from functools import wraps  # สำหรับ decorators
import re  # Regular expressions
from flask_sqlalchemy import SQLAlchemy  # ORM สำหรับฐานข้อมูล
from flask_migrate import Migrate  # จัดการการเปลี่ยนแปลงฐานข้อมูล
from datetime import datetime  # จัดการวันที่และเวลา
import locale  # ตั้งค่าภาษา
import os  # จัดการระบบไฟล์
import time  # จัดการเวลา

# สร้าง Flask Application
app = Flask(__name__)

# ตั้งค่าความปลอดภัย
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-here-change-in-production')  # เปลี่ยนใน production

# ตั้งค่าโฟลเดอร์อัปโหลดไฟล์
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB - ขนาดไฟล์สูงสุด

# ตั้งค่าฐานข้อมูล SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# เริ่มต้นฐานข้อมูล
db = SQLAlchemy(app)
migrate = Migrate(app, db)


# =============================================================================
# 🗃️ 2. Database Models - โครงสร้างฐานข้อมูล
# =============================================================================

# 📊 ตารางข้อมูลพื้นฐาน (Lookup Tables)
# =============================================================================

class Breed(db.Model):
    """ข้อมูลพันธุ์หมาจร - เก็บข้อมูลพันธุ์สุนัขต่างๆ"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    care_level = db.Column(db.String(50))

class Size(db.Model):
    """ข้อมูลขนาดหมาจร - เก็บข้อมูลขนาดสุนัข (เล็ก, กลาง, ใหญ่)"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(20), unique=True, nullable=False)  # เล็ก, กลาง, ใหญ่
    description = db.Column(db.Text)  # คำอธิบายขนาด
    created_at = db.Column(db.DateTime, default=datetime.now)

class Color(db.Model):
    """ข้อมูลสีหมาจร - เก็บข้อมูลสีสุนัข (ขาว, น้ำตาล, ดำ, สีผสม)"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)  # ขาว, น้ำตาล, ดำ, สีผสม
    description = db.Column(db.Text)  # คำอธิบายสี
    created_at = db.Column(db.DateTime, default=datetime.now)

class Status(db.Model):
    """ข้อมูลสถานะต่างๆ - เก็บข้อมูลสถานะของระบบ (รออนุมัติ, อนุมัติแล้ว, ปฏิเสธ)"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)  # คำอธิบายสถานะ
    created_at = db.Column(db.DateTime, default=datetime.now)

class DonationType(db.Model):
    """ข้อมูลประเภทการบริจาค - เก็บข้อมูลประเภทการบริจาค (เงิน, อาหาร, ยา)"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)  # คำอธิบายประเภท
    unit = db.Column(db.String(20))  # หน่วย (บาท, ชิ้น, กิโลกรัม)
    is_monetary = db.Column(db.Boolean, default=False)  # เป็นการบริจาคเงินหรือไม่
    is_physical = db.Column(db.Boolean, default=True)  # เป็นสิ่งของหรือไม่
    created_at = db.Column(db.DateTime, default=datetime.now)

class PaymentMethod(db.Model):
    """ข้อมูลวิธีการชำระเงิน - เก็บข้อมูลวิธีการชำระเงิน (เงินสด, โอนเงิน, บัตรเครดิต)"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    description = db.Column(db.Text)  # คำอธิบายวิธีการ
    is_online = db.Column(db.Boolean, default=False)  # เป็นการชำระออนไลน์หรือไม่
    is_cash = db.Column(db.Boolean, default=False)  # เป็นเงินสดหรือไม่
    is_bank_transfer = db.Column(db.Boolean, default=False)  # เป็นโอนเงินหรือไม่
    fee_percentage = db.Column(db.Float, default=0.0)  # ค่าธรรมเนียม (%)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.now)

# 👥 ตารางข้อมูลผู้ใช้และสิทธิ์
# =============================================================================

class UserRole(db.Model):
    """ข้อมูลบทบาทผู้ใช้ - เก็บข้อมูลบทบาทและสิทธิ์ของผู้ใช้ (สมาชิก, เจ้าหน้าที่)"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(30), unique=True, nullable=False)  # user, officer, admin
    display_name = db.Column(db.String(50), nullable=False)  # ผู้ใช้, เจ้าหน้าที่, ผู้ดูแลระบบ
    description = db.Column(db.Text)  # คำอธิบายบทบาท
    permissions = db.Column(db.Text)  # สิทธิ์ (JSON)
    level = db.Column(db.Integer, default=1)  # ระดับ (1=ผู้ใช้, 2=เจ้าหน้าที่, 3=ผู้ดูแล)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.now)


class User(db.Model):
    """ข้อมูลผู้ใช้ - เก็บข้อมูลผู้ใช้ในระบบ (สมาชิก, เจ้าหน้าที่)"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    # ใช้ Foreign Key แทน String
    role_id = db.Column(db.Integer, db.ForeignKey('user_role.id'), default=1)
    role = db.relationship('UserRole', backref='users')
    status_id = db.Column(db.Integer, db.ForeignKey('status.id'), default=1)
    status = db.relationship('Status', backref='users_status')
    
    profile_image = db.Column(db.String(255))
    living_environment = db.Column(db.Text)
    has_other_pets = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)

# 🐕 ตารางข้อมูลสุนัขและระบบหลัก
# =============================================================================

class Dog(db.Model):
    """ข้อมูลสุนัข - เก็บข้อมูลสุนัขในระบบ (ข้อมูลหลักของระบบ)"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    breed_id = db.Column(db.Integer, db.ForeignKey('breed.id'))
    breed = db.relationship('Breed', backref='dogs')
    gender = db.Column(db.String(10), nullable=False, default='male')  # 'male', 'female'
    age = db.Column(db.Integer, nullable=False)
    age_unit = db.Column(db.String(10), default='ปี')  # 'ปี' หรือ 'เดือน'
    color_id = db.Column(db.Integer, db.ForeignKey('color.id'))
    color = db.relationship('Color', backref='dogs')
    size_id = db.Column(db.Integer, db.ForeignKey('size.id'))
    size = db.relationship('Size', backref='dogs')
    
    
    # ข้อมูลพื้นฐาน
    weight = db.Column(db.Float)  # น้ำหนัก (กิโลกรัม)
    height = db.Column(db.Float)  # ความสูง (เซนติเมตร)
    personality = db.Column(db.Text)  # บุคลิกภาพ
    temperament = db.Column(db.String(100))  # อารมณ์ (สงบ, กระตือรือร้น, เป็นมิตร)
    health_status = db.Column(db.String(50), default='สุขภาพดี')  # สุขภาพดี, ป่วย, บาดเจ็บ
    general_health = db.Column(db.String(50))  # สุขภาพทั่วไป
    status_id = db.Column(db.Integer, db.ForeignKey('status.id'), default=1)
    status = db.relationship('Status', foreign_keys=[status_id], backref='dogs_status')
    description = db.Column(db.Text, nullable=False)
    
    # ข้อมูลวัคซีน
    vaccine_shot = db.Column(db.Integer, default=0)  # เข็มที่ฉีดล่าสุด
    vaccine_name = db.Column(db.String(100))  # ชื่อวัคซีนล่าสุด
    vaccine_type = db.Column(db.String(100))  # ประเภทวัคซีนล่าสุด
    vaccine_date = db.Column(db.Date)  # วันฉีดวัคซีนล่าสุด
    next_vaccine_date = db.Column(db.Date)  # วันฉีดวัคซีนครั้งถัดไป
    vaccine_notes = db.Column(db.Text)  # หมายเหตุวัคซีน
    
    # ข้อมูลการพบหมอ
    vet_visit = db.Column(db.Date)  # วันพบหมอล่าสุด
    last_vet_visit_date = db.Column(db.Date)  # วันพบหมอล่าสุด (ฟิลด์ใหม่)
    visit_type = db.Column(db.String(100))  # ประเภทการพบหมอ
    visit_status = db.Column(db.String(100))  # สถานะการพบหมอ
    next_visit_date = db.Column(db.Date)  # วันพบหมอครั้งถัดไป (ฟิลด์ใหม่)
    vet_visit_reason = db.Column(db.String(200))  # เหตุผลการพบหมอ
    
    # ข้อมูลการทำหมัน
    is_spayed_neutered = db.Column(db.Boolean, default=False)  # สถานะการทำหมัน
    spay_neuter_date = db.Column(db.Date)  # วันที่ทำหมัน
    
    # ข้อมูลสถานที่ (เก็บไว้เพื่อความเข้ากันได้)
    found_location = db.Column(db.String(200))  # สถานที่พบ
    found_date = db.Column(db.Date)  # วันที่พบ
    intake_date = db.Column(db.Date, nullable=False)  # วันที่รับเข้ามา
    image = db.Column(db.String(200), default='default_dog.jpg')
    additional_images = db.Column(db.Text)  # รูปภาพเพิ่มเติม (JSON)
    
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Adoption(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id', ondelete='CASCADE'), nullable=False)
    dog_id = db.Column(db.Integer, db.ForeignKey('dog.id', ondelete='CASCADE'), nullable=False)
    application_date = db.Column(db.DateTime, nullable=False)
    preferred_adoption_date = db.Column(db.Date)
    status_id = db.Column(db.Integer, db.ForeignKey('status.id'), default=1)
    status = db.relationship('Status', foreign_keys=[status_id], backref='adoptions_status')
    reason = db.Column(db.Text)  # เหตุผลการรับเลี้ยง
    rejection_reason = db.Column(db.Text)  # เหตุผลการปฏิเสธ
    admin_notes = db.Column(db.Text)  # หมายเหตุจากเจ้าหน้าที่
    
    # ข้อมูลเพิ่มเติมจากฟอร์ม
    fullname = db.Column(db.String(200))  # ชื่อ-นามสกุล
    phone = db.Column(db.String(20))  # เบอร์โทรศัพท์
    email = db.Column(db.String(120))  # อีเมล
    address = db.Column(db.Text)  # ที่อยู่
    house_photo = db.Column(db.String(255))  # รูปภาพบ้าน
    delivery_method = db.Column(db.String(50))  # วิธีการรับหมาจร (pickup/delivery)
    experience_with_dogs = db.Column(db.String(50))  # ประสบการณ์กับสุนัข
    
    # ข้อมูลผู้อนุมัติ
    approved_by_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)  # ผู้อนุมัติ
    approved_by = db.relationship('User', foreign_keys=[approved_by_id], backref='approved_adoptions')
    
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user = db.relationship('User', foreign_keys=[user_id], backref='adoptions')
    dog = db.relationship('Dog', backref='adoptions')

class Donation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    # เชื่อมโยงกับ User (เพิ่มใหม่)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)  # nullable=True เพื่อรองรับการบริจาคแบบไม่ระบุตัวตน
    user = db.relationship('User', foreign_keys=[user_id], backref='donations')
    
    # ข้อมูลผู้บริจาค (เก็บไว้เพื่อรองรับการบริจาคแบบไม่ระบุตัวตน)
    donor_name = db.Column(db.String(100), nullable=False)
    donor_phone = db.Column(db.String(20), nullable=False)
    donor_email = db.Column(db.String(120))
    
    donation_type_id = db.Column(db.Integer, db.ForeignKey('donation_type.id'), nullable=False)
    donation_type = db.relationship('DonationType', backref='donations')
    
    # เชื่อมโยงกับ PaymentMethod (เพิ่มใหม่)
    payment_method_id = db.Column(db.Integer, db.ForeignKey('payment_method.id'), nullable=True)
    payment_method = db.relationship('PaymentMethod', backref='donations')
    
    amount = db.Column(db.Float)  # สำหรับการบริจาคเงิน
    item_name = db.Column(db.String(200))  # ชื่อสิ่งของที่บริจาค
    item_description = db.Column(db.Text)  # รายละเอียดสิ่งของ
    quantity = db.Column(db.Integer)  # จำนวนสิ่งของ
    donation_date = db.Column(db.Date, nullable=False)
    delivery_method = db.Column(db.String(50))  # ส่งทางไปรษณีย์, นำมาส่งเอง, รับที่บ้าน
    delivery_address = db.Column(db.Text)  # ที่อยู่สำหรับจัดส่ง
    special_instructions = db.Column(db.Text)  # คำแนะนำพิเศษ
    image = db.Column(db.String(255))  # รูปภาพหลักฐานการบริจาค
    status_id = db.Column(db.Integer, db.ForeignKey('status.id'), default=1)
    status = db.relationship('Status', foreign_keys=[status_id], backref='donations_status')
    admin_notes = db.Column(db.Text)  # หมายเหตุจากเจ้าหน้าที่
    
    # ข้อมูลผู้อนุมัติ
    approved_by_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)  # ผู้อนุมัติ
    approved_by = db.relationship('User', foreign_keys=[approved_by_id], backref='approved_donations')
    approved_at = db.Column(db.DateTime)  # วันที่อนุมัติ
    
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# ตาราง DogRequest ถูกลบออกแล้ว - ใช้ระบบค้นหาและกรองแทน

class DogFoundReport(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    reporter_name = db.Column(db.String(100), nullable=False)
    reporter_phone = db.Column(db.String(20), nullable=False)
    reporter_email = db.Column(db.String(120))
    found_location = db.Column(db.String(200), nullable=False)
    found_date = db.Column(db.Date, nullable=False)
    dog_description = db.Column(db.Text, nullable=False)
    dog_size = db.Column(db.String(20))  # เล็ก, กลาง, ใหญ่
    dog_color = db.Column(db.String(100))
    dog_condition = db.Column(db.String(50))  # สุขภาพดี, บาดเจ็บ, ป่วย
    additional_info = db.Column(db.Text)
    image = db.Column(db.String(255))
    status_id = db.Column(db.Integer, db.ForeignKey('status.id'), default=1)
    status = db.relationship('Status', foreign_keys=[status_id], backref='dog_found_reports_status')
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # ข้อมูลเจ้าหน้าที่ที่รับรายงาน
    received_by_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    received_by = db.relationship('User', foreign_keys=[received_by_id], backref='received_dog_found_reports')



# ===== ตารางความสัมพันธ์ Many-to-Many =====



class HealthRecord(db.Model):
    """ประวัติสุขภาพของหมาจร"""
    id = db.Column(db.Integer, primary_key=True)
    dog_id = db.Column(db.Integer, db.ForeignKey('dog.id'), nullable=False)
    dog = db.relationship('Dog', backref='health_records')
    
    
    # ข้อมูลการตรวจสุขภาพ
    record_date = db.Column(db.Date, nullable=False)  # วันที่ตรวจ
    record_type = db.Column(db.String(50), nullable=False)  # ประเภทการตรวจ (วัคซีน, ตรวจสุขภาพ, รักษา, ฉีดยา)
    
    # ผลการตรวจ
    diagnosis = db.Column(db.Text)  # การวินิจฉัย
    treatment = db.Column(db.Text)  # การรักษา
    medication = db.Column(db.Text)  # ยาที่ให้
    dosage = db.Column(db.String(100))  # ขนาดยา
    duration = db.Column(db.String(100))  # ระยะเวลาการรักษา
    
    # ข้อมูลวัคซีน
    vaccine_type = db.Column(db.String(100))  # ประเภทวัคซีน
    vaccine_batch = db.Column(db.String(50))  # เลขที่ล็อตวัคซีน
    next_vaccine_date = db.Column(db.Date)  # วันฉีดวัคซีนครั้งถัดไป
    
    # ข้อมูลการทำหมัน
    is_spay_neuter = db.Column(db.Boolean, default=False)  # ทำหมันหรือไม่
    spay_neuter_type = db.Column(db.String(50))  # ประเภทการทำหมัน (ทำหมันตัวผู้, ทำหมันตัวเมีย)
    
    # หมายเหตุและเอกสาร
    notes = db.Column(db.Text)  # หมายเหตุเพิ่มเติม
    
    created_at = db.Column(db.DateTime, default=datetime.now)



# =============================================================================
# 🔧 3. Helper Functions - ฟังก์ชันช่วยเหลือ
# =============================================================================

# ฟังก์ชันแปลงวันที่สำหรับ Jinja2
# ตั้งค่าภาษาไทยสำหรับการแสดงวันที่
try:
    locale.setlocale(locale.LC_TIME, 'th_TH.UTF-8')  # ตั้งค่าภาษาไทย
except:
    locale.setlocale(locale.LC_TIME, '')  # fallback - ใช้ภาษาเริ่มต้น

def datetimeformat(value, format='%d %B %Y'):
    """แปลงวันที่เป็นรูปแบบภาษาไทย
    Args:
        value: ค่าวันที่ที่จะแปลง
        format: รูปแบบการแสดงผล (default: '%d %B %Y')
    Returns:
        str: วันที่ในรูปแบบภาษาไทย
    """
    if isinstance(value, str):  # ตรวจสอบว่าเป็น string หรือไม่
        try:
            value = datetime.fromisoformat(value)  # แปลง string เป็น datetime
        except Exception:
            return value  # ถ้าแปลงไม่ได้ให้คืนค่าเดิม
    return value.strftime('%d-%m-%Y')  # แปลงเป็นรูปแบบ dd-mm-yyyy

# Register Jinja2 filter - ลงทะเบียนฟังก์ชันสำหรับใช้ใน template
app.jinja_env.filters['datetimeformat'] = datetimeformat

# =============================================================================
# 🔐 4. Security Decorators - ระบบความปลอดภัย
# =============================================================================

# ------------------ ฟังก์ชันการยืนยันตัวตน ------------------
def officer_required(f):
    """Decorator สำหรับตรวจสอบสิทธิ์เจ้าหน้าที่
    Args:
        f: ฟังก์ชันที่จะตรวจสอบสิทธิ์
    Returns:
        function: ฟังก์ชันที่ถูกตรวจสอบสิทธิ์แล้ว
    """
    @wraps(f)  # เก็บข้อมูลของฟังก์ชันเดิม
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:  # ตรวจสอบว่าผู้ใช้เข้าสู่ระบบแล้วหรือไม่
            flash('กรุณาเข้าสู่ระบบก่อน', 'error')  # แสดงข้อความแจ้งเตือน
            return redirect(url_for('login'))  # เปลี่ยนไปหน้าเข้าสู่ระบบ
        user = User.query.get(session['user_id'])  # ดึงข้อมูลผู้ใช้จากฐานข้อมูล
        if not user or not user.role or user.role.name != 'officer':  # ตรวจสอบสิทธิ์เจ้าหน้าที่
            flash('คุณไม่มีสิทธิ์เข้าถึงหน้านี้ เฉพาะเจ้าหน้าที่เท่านั้น', 'error')  # แสดงข้อความแจ้งเตือน
            return redirect(url_for('home'))  # เปลี่ยนไปหน้าแรก
        return f(*args, **kwargs)  # เรียกใช้ฟังก์ชันเดิม
    return decorated_function  # คืนค่า decorated function

# admin_required decorator ถูกลบออกแล้ว - เจ้าหน้าที่ใช้สิทธิ์เดียวกับแอดมิน

def login_required(f):
    """Decorator สำหรับตรวจสอบการเข้าสู่ระบบ
    Args:
        f: ฟังก์ชันที่จะตรวจสอบการเข้าสู่ระบบ
    Returns:
        function: ฟังก์ชันที่ถูกตรวจสอบการเข้าสู่ระบบแล้ว
    """
    @wraps(f)  # เก็บข้อมูลของฟังก์ชันเดิม
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:  # ตรวจสอบว่าผู้ใช้เข้าสู่ระบบแล้วหรือไม่
            flash('กรุณาเข้าสู่ระบบก่อน', 'error')  # แสดงข้อความแจ้งเตือน
            return redirect(url_for('login'))  # เปลี่ยนไปหน้าเข้าสู่ระบบ
        return f(*args, **kwargs)  # เรียกใช้ฟังก์ชันเดิม
    return decorated_function

# =============================================================================
# 🏗️ 5. Database Initialization - การเริ่มต้นฐานข้อมูล
# =============================================================================

# ------------------ เริ่มต้นฐานข้อมูล ------------------
# การสร้างฐานข้อมูลจะถูกเรียกใช้ในฟังก์ชันแยก

def create_initial_data():
    """สร้างข้อมูลเริ่มต้นในฐานข้อมูล
    สร้างข้อมูลพื้นฐานที่จำเป็นสำหรับการทำงานของระบบ
    รวมถึงข้อมูลสถานะ, สี, ขนาด, พันธุ์, บทบาทผู้ใช้
    """
    try:
        # สร้างตารางทั้งหมดก่อน
        db.create_all()  # สร้างตารางทั้งหมดในฐานข้อมูล
        print(" สร้างตารางฐานข้อมูลสำเร็จ")
        
        # สร้างข้อมูลเริ่มต้นสำหรับตารางต่างๆ
        # เพิ่มสถานะต่างๆ
        if not Status.query.first():
            statuses_data = [
                # สถานะผู้ใช้
                {'name': 'รออนุมัติ', 'description': 'ผู้ใช้รอการอนุมัติ'},
                {'name': 'อนุมัติแล้ว', 'description': 'ผู้ใช้ได้รับการอนุมัติ'},
                {'name': 'ปฏิเสธแล้ว', 'description': 'ผู้ใช้ถูกปฏิเสธ'},
                
                
                # สถานะหมา
                {'name': 'available', 'description': 'พร้อมรับเลี้ยง'},
                {'name': 'รอรับเลี้ยง', 'description': 'รอรับเลี้ยง'},
                {'name': 'รับเลี้ยงแล้ว', 'description': 'รับเลี้ยงแล้ว'},
                {'name': 'กำลังรักษา', 'description': 'กำลังรักษา'},
                {'name': 'ไม่พร้อมรับเลี้ยง', 'description': 'ไม่พร้อมรับเลี้ยง'},
                
                # สถานะการรับเลี้ยง
                {'name': 'pending', 'description': 'รอดำเนินการ'},
                {'name': 'รอดำเนินการ', 'description': 'รอดำเนินการ'},
                {'name': 'approved', 'description': 'อนุมัติแล้ว'},
                {'name': 'rejected', 'description': 'ปฏิเสธแล้ว'},
                
                # สถานะคำขอหมาจร
                {'name': 'รอดำเนินการ-คำขอหมาจร', 'description': 'คำขอหมาจรรอดำเนินการ'},
                {'name': 'ดำเนินการเสร็จสิ้น-คำขอหมาจร', 'description': 'คำขอหมาจรดำเนินการเสร็จสิ้น'},
                
                # สถานะการบริจาค
                {'name': 'pending', 'description': 'รอดำเนินการ'},
                {'name': 'รอดำเนินการ', 'description': 'รอดำเนินการ'},
                {'name': 'approved', 'description': 'อนุมัติแล้ว'},
                {'name': 'rejected', 'description': 'ปฏิเสธแล้ว'},
                
                # สถานะรายงานหมาที่พบ
                {'name': 'รอดำเนินการ-รายงาน', 'description': 'รายงานรอดำเนินการ'},
                {'name': 'รับแล้ว', 'description': 'รับรายงานแล้ว'},
                {'name': 'กำลังช่วยเหลือ', 'description': 'กำลังช่วยเหลือ'},
                {'name': 'ช่วยสำเร็จ', 'description': 'ช่วยเหลือสำเร็จ'},
                {'name': 'ช่วยไม่สำเร็จ', 'description': 'ช่วยเหลือไม่สำเร็จ'},
                {'name': 'เสร็จสิ้น', 'description': 'เสร็จสิ้น'}
            ]
            for status_data in statuses_data:
                # ตรวจสอบว่ามี status นี้อยู่แล้วหรือไม่
                existing_status = Status.query.filter_by(name=status_data['name']).first()
                if not existing_status:
                    status = Status(**status_data)
                    db.session.add(status)
            db.session.commit()
            print(" สร้างข้อมูล Status สำเร็จ")
        
        # เพิ่มข้อมูลพันธุ์
        if not Breed.query.first():
            breeds_data = [
                # พันธุ์ไทย
                {'name': 'พันธุ์ไทย', 'description': 'สุนัขพันธุ์ไทยแท้ มีความแข็งแรงและปรับตัวได้ดีกับสภาพอากาศร้อน', 'care_level': 'ง่าย'},
                {'name': 'ไทยหลังสัน', 'description': 'สุนัขพันธุ์ไทยหลังสัน มีขนสั้นและหลังมีสันโดดเด่น', 'care_level': 'ปานกลาง'},
                {'name': 'ไทยบางแก้ว', 'description': 'สุนัขพันธุ์ไทยบางแก้ว มีขนยาวและหูตั้ง', 'care_level': 'ปานกลาง'},
                
                # พันธุ์เล็ก
                {'name': 'ชิสุ', 'description': 'สุนัขพันธุ์ชิสุ มีขนยาวสวยงาม น่ารักและเป็นมิตร', 'care_level': 'ปานกลาง'},
                {'name': 'ปอมเมอเรเนียน', 'description': 'สุนัขพันธุ์ปอมเมอเรเนียน มีขนฟูและหางโค้ง', 'care_level': 'ปานกลาง'},
                {'name': 'ยอร์คเชียร์ เทอร์เรีย', 'description': 'สุนัขพันธุ์ยอร์คเชียร์ เทอร์เรีย มีขนยาวและสีสวยงาม', 'care_level': 'ปานกลาง'},
                {'name': 'ชิวาวา', 'description': 'สุนัขพันธุ์ชิวาวา เป็นสุนัขพันธุ์เล็กที่สุดในโลก', 'care_level': 'ง่าย'},
                {'name': 'มอลทีส', 'description': 'สุนัขพันธุ์มอลทีส มีขนสีขาวยาวสวยงาม', 'care_level': 'ปานกลาง'},
                {'name': 'พุดเดิล (เล็ก)', 'description': 'สุนัขพันธุ์พุดเดิลขนาดเล็ก มีขนหยิกและฉลาด', 'care_level': 'ปานกลาง'},
                
                # พันธุ์กลาง
                {'name': 'บีเกิล', 'description': 'สุนัขพันธุ์บีเกิล มีหูยาวและเป็นมิตรกับเด็ก', 'care_level': 'ง่าย'},
                {'name': 'ค็อกเกอร์ สแปเนียล', 'description': 'สุนัขพันธุ์ค็อกเกอร์ สแปเนียล มีขนยาวและหูยาว', 'care_level': 'ปานกลาง'},
                {'name': 'บอร์เดอร์ คอลลี่', 'description': 'สุนัขพันธุ์บอร์เดอร์ คอลลี่ ฉลาดมากและเหมาะกับการฝึก', 'care_level': 'ยาก'},
                {'name': 'ออสเตรเลียน เชพเพิร์ด', 'description': 'สุนัขพันธุ์ออสเตรเลียน เชพเพิร์ด ฉลาดและกระตือรือร้น', 'care_level': 'ยาก'},
                {'name': 'ไซบีเรียน ฮัสกี้', 'description': 'สุนัขพันธุ์ไซบีเรียน ฮัสกี้ มีขนหนาและตาสีฟ้า', 'care_level': 'ยาก'},
                
                # พันธุ์ใหญ่
                {'name': 'ลาบราดอร์ รีทรีฟเวอร์', 'description': 'สุนัขพันธุ์ลาบราดอร์ รีทรีฟเวอร์ เป็นมิตรและเหมาะกับครอบครัว', 'care_level': 'ง่าย'},
                {'name': 'โกลเด้น รีทรีฟเวอร์', 'description': 'สุนัขพันธุ์โกลเด้น รีทรีฟเวอร์ มีขนสีทองและเป็นมิตร', 'care_level': 'ง่าย'},
                {'name': 'เยอรมัน เชพเพิร์ด', 'description': 'สุนัขพันธุ์เยอรมัน เชพเพิร์ด ฉลาดและซื่อสัตย์', 'care_level': 'ยาก'},
                {'name': 'ร็อตไวเลอร์', 'description': 'สุนัขพันธุ์ร็อตไวเลอร์ แข็งแรงและต้องการการฝึกฝน', 'care_level': 'ยาก'},
                {'name': 'ด็อบเบอร์แมน', 'description': 'สุนัขพันธุ์ด็อบเบอร์แมน แข็งแรงและฉลาด', 'care_level': 'ยาก'},
                {'name': 'เกรท เดน', 'description': 'สุนัขพันธุ์เกรท เดน เป็นสุนัขพันธุ์ใหญ่ที่สุดในโลก', 'care_level': 'ยาก'},
                
                # พันธุ์พิเศษ
                {'name': 'พันธุ์ผสม', 'description': 'สุนัขพันธุ์ผสม มีลักษณะหลากหลายและแข็งแรง', 'care_level': 'ง่าย'},
                {'name': 'ไม่ทราบพันธุ์', 'description': 'สุนัขที่ไม่ทราบพันธุ์แน่ชัด', 'care_level': 'ง่าย'},
                {'name': 'หมาจร', 'description': 'หมาจรหรือสุนัขเร่ร่อนที่ถูกช่วยเหลือ', 'care_level': 'ง่าย'},
                {'name': 'สุนัขกู้ภัย', 'description': 'สุนัขที่ได้รับการช่วยเหลือจากสถานการณ์ต่างๆ', 'care_level': 'ปานกลาง'}
            ]
            for breed_data in breeds_data:
                existing_breed = Breed.query.filter_by(name=breed_data['name']).first()
                if not existing_breed:
                    breed = Breed(**breed_data)
                    db.session.add(breed)
            db.session.commit()
            print(" สร้างข้อมูล Breed สำเร็จ")
    
        # เพิ่มข้อมูลขนาด
        if not Size.query.first():
            sizes_data = [
                {'name': 'เล็ก', 'min_weight': 0, 'max_weight': 10, 'min_height': 0, 'max_height': 30, 'description': 'น้ำหนักน้อยกว่า 10 กก.'},
                {'name': 'กลาง', 'min_weight': 10, 'max_weight': 25, 'min_height': 30, 'max_height': 50, 'description': 'น้ำหนัก 10-25 กก.'},
                {'name': 'ใหญ่', 'min_weight': 25, 'max_weight': 100, 'min_height': 50, 'max_height': 100, 'description': 'น้ำหนักมากกว่า 25 กก.'}
            ]
            for size_data in sizes_data:
                existing_size = Size.query.filter_by(name=size_data['name']).first()
                if not existing_size:
                    size = Size(**size_data)
                    db.session.add(size)
            db.session.commit()
            print(" สร้างข้อมูล Size สำเร็จ")
    
        # เพิ่มข้อมูลสี
        if not Color.query.first():
            colors_data = [
                {'name': 'ขาว', 'hex_code': '#FFFFFF', 'description': 'สีขาวบริสุทธิ์', 'rarity': 'ธรรมดา'},
                {'name': 'ดำ', 'hex_code': '#000000', 'description': 'สีดำเข้ม', 'rarity': 'ธรรมดา'},
                {'name': 'น้ำตาล', 'hex_code': '#8B4513', 'description': 'สีน้ำตาลอ่อน', 'rarity': 'ธรรมดา'},
                {'name': 'น้ำตาลเข้ม', 'hex_code': '#654321', 'description': 'สีน้ำตาลเข้ม', 'rarity': 'ธรรมดา'},
                {'name': 'ทอง', 'hex_code': '#FFD700', 'description': 'สีทองอ่อน', 'rarity': 'ธรรมดา'},
                {'name': 'เทา', 'hex_code': '#808080', 'description': 'สีเทาธรรมดา', 'rarity': 'ธรรมดา'},
                {'name': 'ดำแดง', 'hex_code': '#800000', 'description': 'สีดำปนแดง', 'rarity': 'ธรรมดา'},
                {'name': 'ลายจุด', 'hex_code': '#F5DEB3', 'description': 'มีลายจุดหรือลาย', 'rarity': 'ธรรมดา'},
                {'name': 'สีผสม', 'hex_code': '#DEB887', 'description': 'หลายสีผสมกัน', 'rarity': 'ธรรมดา'},
                {'name': 'ครีม', 'hex_code': '#F5F5DC', 'description': 'สีครีมอ่อน', 'rarity': 'ธรรมดา'},
                {'name': 'แดง', 'hex_code': '#B22222', 'description': 'สีแดงอ่อน', 'rarity': 'หายาก'},
                {'name': 'เหลือง', 'hex_code': '#FFFF00', 'description': 'สีเหลืองสด', 'rarity': 'หายาก'}
            ]
            for color_data in colors_data:
                existing_color = Color.query.filter_by(name=color_data['name']).first()
                if not existing_color:
                    color = Color(**color_data)
                    db.session.add(color)
            db.session.commit()
            print("สร้างข้อมูล Color สำเร็จ")
    
        # เพิ่มบทบาทผู้ใช้
        if not UserRole.query.first():
            user_roles_data = [
                {'name': 'member', 'display_name': 'สมาชิก', 'description': 'สมาชิกที่ลงทะเบียนแล้ว', 'permissions': '["view_dogs", "request_adoption", "make_donation", "report_dogs", "request_dogs"]', 'level': 1},
                {'name': 'officer', 'display_name': 'เจ้าหน้าที่', 'description': 'เจ้าหน้าที่ดูแลระบบ (แอดมิน)', 'permissions': '["all_permissions"]', 'level': 2}
            ]
            for ur_data in user_roles_data:
                user_role = UserRole(**ur_data)
                db.session.add(user_role)
            db.session.commit()
            print(" สร้างข้อมูล UserRole สำเร็จ")
        
        # สร้างบัญชีเจ้าหน้าที่เริ่มต้น
        officer_exists = False
        try:
            officer_exists = User.query.filter_by(username='officer').first() is not None
        except Exception as e:
            print(f"Warning: Could not check officer user: {e}")
            officer_exists = False
        
        if not officer_exists:
            # หา role_id และ status_id จากตารางใหม่
            officer_role = UserRole.query.filter_by(name='officer').first()
            approved_status = Status.query.filter_by(name='อนุมัติแล้ว').first()
            
            officer_user = User(
                username='officer',
                password='officerpassword12345',
                email='officer@example.com',
                full_name='เจ้าหน้าที่ดูแลระบบ',
                phone='081-234-5678',
                role_id=officer_role.id if officer_role else 2,
                status_id=approved_status.id if approved_status else 1
            )
            db.session.add(officer_user)
            db.session.commit()
            print("สร้างบัญชีเจ้าหน้าที่เริ่มต้นสำเร็จ")
    
        # ไม่สร้างข้อมูลสุนัขตัวอย่าง เพื่อให้ระบบพร้อมสำหรับข้อมูลจริง
        # ข้อมูลสุนัขจะถูกเพิ่มผ่านระบบจัดการข้อมูลสุนัข
        
    except Exception as e:
        print(f"Error in create_initial_data: {e}")
        db.session.rollback()

# ------------------ เส้นทาง (Routes) ------------------
@app.route('/')
def home():
    return render_template('public/home.html')

@app.route('/test-email-reminders')
@officer_required
def test_email_reminders():
    """ทดสอบระบบอีเมลแจ้งเตือน (ระบบอีเมลถูกลบออกแล้ว)"""
    try:
        # ระบบอีเมลแจ้งเตือนถูกลบออกแล้ว - ไม่ได้ใช้งานจริง
        flash('ระบบอีเมลแจ้งเตือนถูกลบออกแล้ว - ไม่ได้ใช้งานจริง', 'info')
        return redirect(url_for('dashboard'))
        
    except Exception as e:
        flash(f'เกิดข้อผิดพลาด: {str(e)}', 'error')
        return redirect(url_for('dashboard'))

@app.route('/about')
def about():
    return render_template('public/about.html')

@app.route('/contact')
def contact():
    return render_template('public/contact.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # ตรวจสอบทั้ง plain text และ hashed password
        import hashlib
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        
        # ลองหา user ด้วย plain text password ก่อน
        user = User.query.filter_by(username=username, password=password).first()
        
        # ถ้าไม่เจอ ลองหา user ด้วย hashed password
        if not user:
            user = User.query.filter_by(username=username, password=hashed_password).first()
        if user:
            # ตรวจสอบสถานะการอนุมัติ
            pending_status = Status.query.filter_by(name='รออนุมัติ').first()
            if user.status_id == (pending_status.id if pending_status else 1):
                flash('บัญชีของคุณยังไม่ได้รับการอนุมัติจากเจ้าหน้าที่ กรุณารอการอนุมัติ', 'warning')
                return render_template('auth/login.html')
            else:
                rejected_status = Status.query.filter_by(name='ปฏิเสธแล้ว').first()
                if user.status_id == (rejected_status.id if rejected_status else 3):
                    flash('บัญชีของคุณไม่ได้รับการอนุมัติ กรุณาติดต่อเจ้าหน้าที่', 'error')
                    return render_template('auth/login.html')
            
            # ถ้าสถานะเป็น approved หรือ admin/officer ให้เข้าสู่ระบบได้
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role.name if user.role else 'member'
            flash('เข้าสู่ระบบสำเร็จ', 'success')
            # Redirect ตาม role
            if user.role and user.role.name == 'officer':  # Officer
                return redirect(url_for('dashboard'))
            else:  # Member
                return redirect(url_for('home'))
        else:
            flash('ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง', 'error')
    return render_template('auth/login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('ออกจากระบบเรียบร้อยแล้ว', 'error')
    return redirect(url_for('home'))

@app.route('/forgot_password')
def forgot_password():
    return render_template('auth/forgot_password.html')

@app.route('/dog')
def dog():
    # รับ parameters สำหรับข้อความแจ้งเตือน
    message = request.args.get('message', '')
    dog_id = request.args.get('dog_id', '')
    
    # ถ้ามี dog_id ให้ redirect ไปยัง view_dog
    if dog_id:
        return redirect(url_for('view_dog', dog_id=dog_id, message=message))
    else:
        # ถ้าไม่มี dog_id ให้ redirect ไปยัง dogs_list
        return redirect(url_for('dogs_list', message=message))

@app.route('/dogs_list')
def dogs_list():
    # รับพารามิเตอร์การค้นหาและกรอง
    search = request.args.get('search', '')
    breed_name = request.args.get('breed', '')
    gender_name = request.args.get('gender', '')
    age = request.args.get('age', '')
    status = request.args.get('status', '')
    color = request.args.get('color', '')
    size = request.args.get('size', '')
    sort_by = request.args.get('sort', 'name')
    sort_order = request.args.get('order', 'asc')
    
    # เพิ่ม pagination
    page = request.args.get('page', 1, type=int)
    per_page = 12  # แสดง 12 ตัวต่อหน้า

    breeds = Breed.query.all()
    # ไม่ต้องหา genders จาก Status แล้ว เพราะใช้ String ธรรมดา
    genders = [{'id': 'ผู้', 'name': 'ผู้'}, {'id': 'เมีย', 'name': 'เมีย'}]  # Mock data สำหรับ template
    colors = Color.query.all()
    sizes = Size.query.all()
    # ใช้ eager loading เพื่อแก้ N+1 query problem
    filtered_dogs = Dog.query.options(
        db.joinedload(Dog.breed),
        db.joinedload(Dog.color),
        db.joinedload(Dog.size),
        db.joinedload(Dog.status)
    )

    # กรองเริ่มต้นให้แสดงเฉพาะหมาที่รอรับเลี้ยง
    waiting_status = Status.query.filter_by(name='รอรับเลี้ยง').first()
    if waiting_status:
        filtered_dogs = filtered_dogs.filter_by(status_id=waiting_status.id)

    # เพิ่มการค้นหาข้อความ
    if search:
        filtered_dogs = filtered_dogs.filter(
            db.or_(
                Dog.name.contains(search),
                Dog.description.contains(search),
                Dog.personality.contains(search),
                Dog.temperament.contains(search)
            )
        )

    # Filter by breed name (from dropdown)
    if breed_name and breed_name != 'ทั้งหมด':
        breed_obj = Breed.query.filter_by(name=breed_name).first()
        if breed_obj:
            filtered_dogs = filtered_dogs.filter_by(breed_id=breed_obj.id)
    
    # Filter by gender name (from dropdown)
    if gender_name and gender_name != 'ทั้งหมด':
        if gender_name == 'ผู้':
            filtered_dogs = filtered_dogs.filter_by(gender='ผู้')
        elif gender_name == 'เมีย':
            filtered_dogs = filtered_dogs.filter_by(gender='เมีย')
    
    # ไม่ต้องกรองสถานะอื่น เพราะแสดงเฉพาะหมาที่รอรับเลี้ยงเท่านั้น
    
    # Filter by color
    if color and color != 'ทั้งหมด':
        color_obj = Color.query.filter_by(name=color).first()
        if color_obj:
            filtered_dogs = filtered_dogs.filter_by(color_id=color_obj.id)
    
    # Filter by size
    if size and size != 'ทั้งหมด':
        size_obj = Size.query.filter_by(name=size).first()
        if size_obj:
            filtered_dogs = filtered_dogs.filter_by(size_id=size_obj.id)
    
    # เพิ่มการเรียงลำดับ
    if sort_by == 'name':
        if sort_order == 'desc':
            filtered_dogs = filtered_dogs.order_by(Dog.name.desc())
        else:
            filtered_dogs = filtered_dogs.order_by(Dog.name.asc())
    elif sort_by == 'age':
        if sort_order == 'desc':
            filtered_dogs = filtered_dogs.order_by(Dog.age.desc())
        else:
            filtered_dogs = filtered_dogs.order_by(Dog.age.asc())
    elif sort_by == 'created':
        if sort_order == 'desc':
            filtered_dogs = filtered_dogs.order_by(Dog.created_at.desc())
        else:
            filtered_dogs = filtered_dogs.order_by(Dog.created_at.asc())
    
    filtered_dogs = filtered_dogs.all()
    
    # Filter by age (หลังจาก query แล้ว)
    if age and age != 'ทั้งหมด' and age != '':
        def get_dog_age_category(dog):
            """กำหนดหมวดหมู่อายุเหมือนในระบบแมช"""
            if not dog.age:
                return 'adult'
            
            try:
                # ลองแปลงเป็น int ก่อน
                age = int(dog.age)
            except (ValueError, TypeError):
                # ถ้าแปลงไม่ได้ (เช่น '1-2') ให้ลองแยกตัวเลขออกมา
                try:
                    # ลบตัวอักษรที่ไม่ใช่ตัวเลขและเครื่องหมาย -
                    import re
                    numbers = re.findall(r'\d+', str(dog.age))
                    if numbers:
                        # ใช้ตัวเลขแรก
                        age = int(numbers[0])
                    else:
                        return 'adult'  # ค่าเริ่มต้น
                except:
                    return 'adult'  # ค่าเริ่มต้น
            
            # กำหนดหมวดหมู่อายุ
            if age < 1:
                return 'puppy'  # ลูกหมา
            elif age <= 3:
                return 'young'  # วัยรุ่น
            elif age <= 7:
                return 'adult'  # วัยผู้ใหญ่
            else:
                return 'senior'  # วัยชรا
        
        # กรองตามหมวดหมู่อายุ
        filtered_dogs = [d for d in filtered_dogs if get_dog_age_category(d) == age]

    # ใช้ pagination
    pagination = None
    if hasattr(filtered_dogs, 'paginate'):
        # ถ้าเป็น SQLAlchemy query object
        pagination = filtered_dogs.paginate(
            page=page, per_page=per_page, error_out=False
        )
        dogs = pagination.items
    else:
        # ถ้าเป็น list (หลังจาก filter แล้ว)
        start = (page - 1) * per_page
        end = start + per_page
        dogs = filtered_dogs[start:end]
        
        # สร้าง pagination object แบบง่าย
        total = len(filtered_dogs)
        pagination = type('Pagination', (), {
            'items': dogs,
            'page': page,
            'per_page': per_page,
            'total': total,
            'pages': (total + per_page - 1) // per_page,
            'has_prev': page > 1,
            'has_next': end < total,
            'prev_num': page - 1 if page > 1 else None,
            'next_num': page + 1 if end < total else None
        })()

    # รับ parameters สำหรับข้อความแจ้งเตือน
    message = request.args.get('message', '')
    dog_id = request.args.get('dog_id', '')
    
    return render_template('dog_management/dogs_list.html', 
                         dogs=dogs,
                         pagination=pagination,
                         breeds=breeds, 
                         genders=genders,
                         colors=colors,
                         sizes=sizes,
                         search=search,
                         breed_name=breed_name,
                         gender_name=gender_name,
                         age=age,
                         status=status,
                         color=color,
                         size=size,
                         sort_by=sort_by,
                         sort_order=sort_order,
                         message=message,
                         dog_id=dog_id)

# Image Gallery route ถูกลบออกแล้ว

# Export Reports routes
@app.route('/export/dogs')
@officer_required
def export_dogs():
    """Export ข้อมูลหมาจรเป็น CSV"""
    import csv
    import io
    
    dogs = Dog.query.all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # เขียน header
    writer.writerow([
        'ID', 'ชื่อ', 'พันธุ์', 'เพศ', 'อายุ', 'สี', 'ขนาด', 'น้ำหนัก', 'ส่วนสูง',
        'บุคลิกภาพ', 'อารมณ์', 'สถานะสุขภาพ', 'โรคประจำตัว', 'ความต้องการพิเศษ',
        'เรื่องราว', 'สถานที่พบ', 'วันที่พบ', 'วันที่รับเข้ามา', 'ทำหมัน', 'ไมโครชิป',
        'สถานะ', 'วันที่สร้าง', 'วันที่อัปเดต'
    ])
    
    # เขียนข้อมูล
    for dog in dogs:
        writer.writerow([
            dog.id,
            dog.name,
            dog.breed.name if dog.breed else 'ไม่ระบุ',
            dog.gender if dog.gender else 'ไม่ระบุ',
            dog.age,
            dog.color or 'ไม่ระบุ',
            dog.size or 'ไม่ระบุ',
            dog.weight or 'ไม่ระบุ',
            dog.height or 'ไม่ระบุ',
            dog.personality or 'ไม่ระบุ',
            dog.temperament or 'ไม่ระบุ',
            dog.health_status or 'ไม่ระบุ',
            dog.found_location or 'ไม่ระบุ',
            dog.found_date.strftime('%d/%m/%Y') if dog.found_date else 'ไม่ระบุ',
            dog.intake_date.strftime('%d/%m/%Y') if dog.intake_date else 'ไม่ระบุ',
            dog.status,
            dog.created_at.strftime('%d/%m/%Y %H:%M') if dog.created_at else 'ไม่ระบุ',
            dog.updated_at.strftime('%d/%m/%Y %H:%M') if dog.updated_at else 'ไม่ระบุ'
        ])
    
    output.seek(0)
    
    from flask import Response
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=dogs_export.csv'}
    )

@app.route('/export/adoptions')
@officer_required
def export_adoptions():
    """Export ข้อมูลการรับเลี้ยงเป็น CSV"""
    import csv
    import io
    
    adoptions = Adoption.query.all()
    
    # กรองข้อมูลที่เสียหายออก (None values)
    valid_adoptions = [adoption for adoption in adoptions if adoption is not None]
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # เขียน header
    writer.writerow([
        'ID', 'ผู้สมัคร', 'หมาจร', 'วันที่สมัคร', 'วันที่ต้องการรับเลี้ยง',
        'สถานะ', 'เหตุผลการปฏิเสธ', 'หมายเหตุเจ้าหน้าที่', 'วันที่เยี่ยมบ้าน',
        'หมายเหตุการเยี่ยมบ้าน', 'ค่าธรรมเนียม', 'ลงนามสัญญา', 'วันที่ลงนาม',
        'วันที่ติดตาม', 'หมายเหตุการติดตาม', 'วันที่สร้าง', 'วันที่อัปเดต'
    ])
    
    # เขียนข้อมูล
    for adoption in valid_adoptions:
        writer.writerow([
            adoption.id,
            adoption.user.full_name if adoption.user else 'ไม่ระบุ',
            adoption.dog.name if adoption.dog else 'ไม่ระบุ',
            adoption.application_date.strftime('%d/%m/%Y') if adoption.application_date else 'ไม่ระบุ',
            adoption.preferred_adoption_date.strftime('%d/%m/%Y') if adoption.preferred_adoption_date else 'ไม่ระบุ',
            adoption.status,
            adoption.rejection_reason or 'ไม่มี',
            adoption.admin_notes or 'ไม่มี',
            adoption.home_visit_date.strftime('%d/%m/%Y') if adoption.home_visit_date else 'ไม่ระบุ',
            adoption.home_visit_notes or 'ไม่มี',
            adoption.adoption_fee or 'ไม่ระบุ',
            'ใช่' if adoption.adoption_agreement_signed else 'ไม่',
            adoption.adoption_agreement_date.strftime('%d/%m/%Y') if adoption.adoption_agreement_date else 'ไม่ระบุ',
            'ไม่ระบุ',
            'ไม่มี',
            adoption.created_at.strftime('%d/%m/%Y %H:%M') if adoption.created_at else 'ไม่ระบุ',
            adoption.updated_at.strftime('%d/%m/%Y %H:%M') if adoption.updated_at else 'ไม่ระบุ'
        ])
    
    output.seek(0)
    
    from flask import Response
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=adoptions_export.csv'}
    )

@app.route('/export/donations')
@officer_required
def export_donations():
    """Export ข้อมูลการบริจาคเป็น CSV"""
    import csv
    import io
    
    donations = Donation.query.all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # เขียน header
    writer.writerow([
        'ID', 'ชื่อผู้บริจาค', 'เบอร์โทร', 'อีเมล', 'ประเภทการบริจาค',
        'จำนวนเงิน', 'ชื่อรายการ', 'รายละเอียดรายการ', 'จำนวน',
        'วันที่บริจาค', 'วิธีการจัดส่ง', 'ที่อยู่จัดส่ง', 'หมายเหตุพิเศษ',
        'สถานะ', 'หมายเหตุเจ้าหน้าที่', 'วันที่สร้าง', 'วันที่อัปเดต'
    ])
    
    # เขียนข้อมูล
    for donation in donations:
        writer.writerow([
            donation.id,
            donation.donor_name or 'ไม่ระบุ',
            donation.donor_phone or 'ไม่ระบุ',
            donation.donor_email or 'ไม่ระบุ',
            donation.donation_type or 'ไม่ระบุ',
            donation.amount or 'ไม่ระบุ',
            donation.item_name or 'ไม่ระบุ',
            donation.item_description or 'ไม่ระบุ',
            donation.quantity or 'ไม่ระบุ',
            donation.donation_date.strftime('%d/%m/%Y') if donation.donation_date else 'ไม่ระบุ',
            donation.delivery_method or 'ไม่ระบุ',
            donation.delivery_address or 'ไม่ระบุ',
            donation.special_instructions or 'ไม่มี',
            donation.status,
            donation.admin_notes or 'ไม่มี',
            donation.created_at.strftime('%d/%m/%Y %H:%M') if donation.created_at else 'ไม่ระบุ',
            donation.updated_at.strftime('%d/%m/%Y %H:%M') if donation.updated_at else 'ไม่ระบุ'
        ])
    
    output.seek(0)
    
    from flask import Response
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=donations_export.csv'}
    )

@app.route('/export/users')
@officer_required
def export_users():
    """Export ข้อมูลผู้ใช้เป็น CSV"""
    import csv
    import io
    
    users = User.query.all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # เขียน header
    writer.writerow([
        'ID', 'ชื่อผู้ใช้', 'ชื่อเต็ม', 'อีเมล', 'เบอร์โทร', 'ที่อยู่',
        'วันเกิด', 'เพศ', 'อาชีพ', 'ชื่อผู้ติดต่อฉุกเฉิน', 'เบอร์โทรฉุกเฉิน',
        'ประสบการณ์กับหมาหมา', 'สภาพแวดล้อมการอยู่อาศัย', 'มีสัตว์เลี้ยงอื่น',
        'รายละเอียดสัตว์เลี้ยงอื่น', 'สถานะ', 'บทบาท', 'วันที่สร้าง', 'วันที่อัปเดต'
    ])
    
    # เขียนข้อมูล
    for user in users:
        writer.writerow([
            user.id,
            user.username,
            user.full_name or 'ไม่ระบุ',
            user.email or 'ไม่ระบุ',
            user.phone or 'ไม่ระบุ',
            user.address or 'ไม่ระบุ',
            user.date_of_birth.strftime('%d/%m/%Y') if user.date_of_birth else 'ไม่ระบุ',
            'ไม่ระบุ',  # User ไม่มี gender field
            user.occupation or 'ไม่ระบุ',
            'ไม่ระบุ',
            'ไม่ระบุ',
            'ไม่ระบุ',
            user.living_environment or 'ไม่ระบุ',
            'ใช่' if user.has_other_pets else 'ไม่',
            'ไม่มี',
            user.status.name if user.status else 'ไม่ระบุ',
            user.role.name if user.role else 'ไม่ระบุ',
            user.created_at.strftime('%d/%m/%Y %H:%M') if user.created_at else 'ไม่ระบุ',
            user.updated_at.strftime('%d/%m/%Y %H:%M') if user.updated_at else 'ไม่ระบุ'
        ])
    
    output.seek(0)
    
    from flask import Response
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=users_export.csv'}
    )

# เส้นทางสำหรับการบริจาค
@app.route('/donation_form', methods=['GET', 'POST'])
def donation_form():
    # ดึงข้อมูลผู้ใช้ปัจจุบัน
    user_id = session.get('user_id')
    user = User.query.get(user_id) if user_id else None
    
    if request.method == 'POST':
        # ตรวจสอบว่าผู้ใช้เข้าสู่ระบบแล้วหรือไม่
        if not user:
            flash('กรุณาสมัครสมาชิกและเข้าสู่ระบบก่อนทำการบริจาค', 'error')
            return redirect(url_for('donation_form'))
        # รับข้อมูลจากฟอร์ม (เฉพาะข้อมูลที่ยังคงมีในฟอร์ม)
        donation_type = request.form.get('donation_type')
        payment_method = request.form.get('payment_method')
        amount = request.form.get('amount')
        item_name = request.form.get('item_name')
        item_description = request.form.get('item_description')
        quantity = request.form.get('quantity')
        donation_date_str = request.form.get('donation_date')
        delivery_method = request.form.get('delivery_method')
        delivery_address = request.form.get('delivery_address')
        special_instructions = request.form.get('special_instructions')
        
        # แปลงวันที่
        donation_date = None
        if donation_date_str:
            try:
                donation_date = datetime.strptime(donation_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('รูปแบบวันที่ไม่ถูกต้อง', 'error')
                return redirect(url_for('donation_form'))
        
        # ตรวจสอบข้อมูลที่จำเป็น
        if not donation_type:
            flash('กรุณาเลือกประเภทการบริจาค', 'error')
            return redirect(url_for('donation_form'))
        
        # ตรวจสอบข้อมูลตามประเภทการบริจาค
        if donation_type == 'เงิน' and not amount:
            flash('กรุณาระบุจำนวนเงินที่บริจาค', 'error')
            return redirect(url_for('donation_form'))
        
        if donation_type == 'เงิน' and not payment_method:
            flash('กรุณาเลือกวิธีการชำระเงิน', 'error')
            return redirect(url_for('donation_form'))
        
        if donation_type in ['อาหารสัตว์', 'ของใช้', 'อื่นๆ'] and not item_name:
            flash('กรุณาระบุชื่อสิ่งของที่บริจาค', 'error')
            return redirect(url_for('donation_form'))
        
        # จัดการไฟล์รูปภาพ
        image_file = request.files.get('image')
        filename = ''
        if image_file and image_file.filename != '':
            allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
            if '.' in image_file.filename and \
               image_file.filename.rsplit('.', 1)[1].lower() in allowed_extensions:
                # ตรวจสอบขนาดไฟล์ (5MB)
                image_file.seek(0, 2)  # ไปที่ท้ายไฟล์
                file_size = image_file.tell()
                image_file.seek(0)  # กลับไปที่ต้นไฟล์
                
                if file_size > 5 * 1024 * 1024:  # 5MB
                    flash('ไฟล์รูปภาพใหญ่เกินไป กรุณาใช้ไฟล์ขนาดไม่เกิน 5MB', 'error')
                    return redirect(url_for('donation_form'))
                
                filename = secure_filename(image_file.filename)
                image_file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            else:
                flash('ไฟล์รูปภาพไม่ถูกต้อง กรุณาใช้ไฟล์ .png, .jpg, .jpeg, หรือ .gif', 'error')
                return redirect(url_for('donation_form'))

        # หา donation_type object
        donation_type_obj = DonationType.query.filter_by(name=donation_type).first()
        if not donation_type_obj:
            # สร้าง donation_type ใหม่ถ้าไม่มี
            donation_type_obj = DonationType(name=donation_type, description=f"ประเภทการบริจาค: {donation_type}")
            db.session.add(donation_type_obj)
            db.session.flush()  # เพื่อให้ได้ ID
        
        # หา payment_method object
        payment_method_obj = None
        if payment_method:
            payment_method_obj = PaymentMethod.query.filter_by(name=payment_method).first()
            if not payment_method_obj:
                # สร้าง payment_method ใหม่ถ้าไม่มี
                payment_method_obj = PaymentMethod(
                    name=payment_method, 
                    description=f"วิธีการชำระเงิน: {payment_method}",
                    is_cash=(payment_method == 'เงินสด'),
                    is_bank_transfer=(payment_method == 'โอนเงิน'),
                    is_online=(payment_method in ['บัตรเครดิต', 'พร้อมเพย์', 'ทรูวอลเล็ต'])
                )
                db.session.add(payment_method_obj)
                db.session.flush()  # เพื่อให้ได้ ID
        
        # หา status สำหรับ donation - เริ่มต้นด้วย "รอดำเนินการ"
        pending_status = Status.query.filter_by(name='รอดำเนินการ').first()
        if not pending_status:
            # ลองหาสถานะอื่นๆ ที่อาจมีอยู่
            pending_status = Status.query.filter_by(name='pending').first()
            if not pending_status:
                # ถ้าไม่มีสถานะใดๆ เลย ให้สร้างใหม่
                try:
                    pending_status = Status(
                        name='รอดำเนินการ', 
                        description='รอดำเนินการ', 
                        sort_order=1
                    )
                    db.session.add(pending_status)
                    db.session.flush()  # เพื่อให้ได้ ID
                except Exception as e:
                    # ถ้าเกิดข้อผิดพลาด ให้ rollback และใช้สถานะที่มีอยู่
                    db.session.rollback()
                    pending_status = Status.query.first()
                    if not pending_status:
                        # ถ้าไม่มีสถานะใดๆ เลย ให้ใช้ ID = 1
                        pending_status = type('obj', (object,), {'id': 1})

        # สร้างการบริจาคใหม่
        try:
            donation = Donation(
                user_id=session.get('user_id'),  # เพิ่ม user_id ถ้าผู้ใช้เข้าสู่ระบบแล้ว
                donor_name=user.full_name if user else 'ผู้บริจาค',  # ดึงจากข้อมูลสมาชิก
                donor_phone=user.phone if user else '',  # ดึงจากข้อมูลสมาชิก
                donor_email=user.email if user else '',  # ดึงจากข้อมูลสมาชิก
                donation_type_id=donation_type_obj.id,
                payment_method_id=payment_method_obj.id if payment_method_obj else None,
                amount=float(amount) if amount else None,
                item_name=item_name,
                item_description=item_description,
                quantity=int(quantity) if quantity else None,
                donation_date=donation_date,
                delivery_method=delivery_method,
                delivery_address=delivery_address,
                special_instructions=special_instructions,
                image=filename,
                status_id=pending_status.id if pending_status else 1
            )
            
            db.session.add(donation)
            db.session.commit()
            
            flash('ส่งข้อมูลการบริจาคเรียบร้อยแล้ว ขอบคุณที่ช่วยเหลือหมาจร', 'success')
            return redirect(url_for('home'))
            
        except Exception as e:
            db.session.rollback()
            flash('เกิดข้อผิดพลาดในการบันทึกข้อมูล กรุณาลองใหม่อีกครั้ง', 'error')
            return redirect(url_for('donation_form'))
    
    return render_template('public/donation_form.html', user=user)

@app.route('/donations_list')
def donations_list():
    donations = Donation.query.join(Status, Donation.status_id == Status.id).filter(Status.name=='อนุมัติแล้ว-บริจาค').order_by(Donation.id.desc()).all()
    return render_template('public/donations_list.html', donations=donations)

@app.route('/my_donations')
@login_required
def my_donations():
    user_id = session.get('user_id')
    if not user_id:
        flash('กรุณาเข้าสู่ระบบก่อนดูประวัติการบริจาค', 'error')
        return redirect(url_for('login'))
    
    # ใช้ eager loading เพื่อแก้ N+1 query problem และแสดงการบริจาคทั้งหมดของผู้ใช้
    donations = Donation.query.options(
        db.joinedload(Donation.donation_type),
        db.joinedload(Donation.payment_method),
        db.joinedload(Donation.status)
    ).filter_by(user_id=user_id).order_by(Donation.id.desc()).all()
    
    return render_template('user_management/my_donations.html', donations=donations)



# route request_dog_characteristics ถูกลบออกแล้ว - ฟังก์ชันการทำงานถูกรวมเข้ากับ dog_request_form

# เส้นทางสำหรับการเพิ่มหมาใหม่
@app.route('/add_dog', methods=['GET', 'POST'])
@officer_required
def add_dog():
    # ดึงข้อมูลพันธุ์หมาและตรวจสอบว่ามีข้อมูลหรือไม่
    breeds = Breed.query.all()
    if not breeds:
        # ถ้าไม่มีข้อมูลพันธุ์หมา ให้สร้างข้อมูลเริ่มต้น
        from app import create_initial_data
        create_initial_data()
        breeds = Breed.query.all()
    
    # ไม่ต้องหา genders จาก Status แล้ว เพราะใช้ String ธรรมดา
    genders = [{'id': 'ผู้', 'name': 'ผู้'}, {'id': 'เมีย', 'name': 'เมีย'}]  # Mock data สำหรับ template
    
    if request.method == 'POST':
        name = request.form.get('name')
        age = request.form.get('age')
        color = request.form.get('color_id')
        breed_id = request.form.get('breed_id')
        gender_id = request.form.get('gender')
        size = request.form.get('size_id')
        weight = request.form.get('weight')
        height = request.form.get('height')
        personality_list = request.form.getlist('personality')
        personality = ','.join(personality_list) if personality_list else ''
        temperament = request.form.get('temperament')
        health_status = request.form.get('health_status')
        description = request.form.get('description')
        found_location = request.form.get('found_location')
        found_date_str = request.form.get('found_date')
        intake_date_str = request.form.get('intake_date')
        vaccine_date_str = request.form.get('vaccine_date')
        vaccine_shot = request.form.get('vaccine_shot')
        vet_visit_str = request.form.get('vet_visit')
        vet_visit_reason = request.form.get('vet_visit_reason')
        spay_neuter_status = request.form.get('spay_neuter_status')
        is_spayed_neutered = spay_neuter_status == 'yes'
        spay_neuter_date_str = request.form.get('spay_neuter_date')
        additional_images = request.form.get('additional_images')
        vaccine_reminder_type = request.form.get('vaccine_reminder_type')
        vet_reminder_type = request.form.get('vet_reminder_type')
        vaccine_reminder = request.form.get('vaccine_reminder')
        vet_reminder = request.form.get('vet_reminder')
        next_vaccine_date_str = request.form.get('next_vaccine_date')
        
        # แปลงวันที่
        found_date = None
        intake_date = None
        vaccine_date = None
        vet_visit = None
        spay_neuter_date = None
        next_vaccine_date = None
        
        # แปลงจำนวนเข็มวัคซีน
        vaccine_shot_count = 0
        if vaccine_shot:
            try:
                vaccine_shot_count = int(vaccine_shot)
            except ValueError:
                vaccine_shot_count = 0
        
        if found_date_str:
            try:
                found_date = datetime.strptime(found_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        
        if intake_date_str:
            try:
                intake_date = datetime.strptime(intake_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('รูปแบบวันที่รับเข้ามาไม่ถูกต้อง', 'error')
                return redirect(url_for('add_dog'))
        
        if vaccine_date_str:
            try:
                vaccine_date = datetime.strptime(vaccine_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        
        if vet_visit_str:
            try:
                vet_visit = datetime.strptime(vet_visit_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        
        if spay_neuter_date_str:
            try:
                spay_neuter_date = datetime.strptime(spay_neuter_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        
        if next_vaccine_date_str:
            try:
                next_vaccine_date = datetime.strptime(next_vaccine_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        
        
        # ตรวจสอบข้อมูลที่จำเป็น (เฉพาะข้อมูลพื้นฐานที่สำคัญ)
        if not all([name, breed_id, gender_id, intake_date]):
            flash('กรุณากรอกข้อมูลพื้นฐานที่จำเป็น: ชื่อหมา, พันธุ์, เพศ, และวันที่เข้ามาในโรงเรือน', 'error')
            return redirect(url_for('add_dog'))
        
        # จัดการไฟล์รูปภาพ
        image_file = request.files.get('image')
        filename = 'default_dog.jpg'
        if image_file and image_file.filename != '':
            allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
            if '.' in image_file.filename and \
               image_file.filename.rsplit('.', 1)[1].lower() in allowed_extensions:
                # เพิ่ม timestamp เพื่อป้องกันชื่อไฟล์ซ้ำ
                original_filename = secure_filename(image_file.filename)
                file_name, ext = os.path.splitext(original_filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"{file_name}_{timestamp}{ext}"
                image_file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            else:
                flash('ไฟล์รูปภาพไม่ถูกต้อง กรุณาใช้ไฟล์ .png, .jpg, .jpeg, หรือ .gif', 'error')
                return redirect(url_for('add_dog'))
        
        # แปลงค่า color และ size จาก string เป็น ID
        color_id = None
        size_id = None
        
        if color:
            color_id = int(color)
        
        if size:
            size_id = int(size)
        
        # แปลงค่า age ให้ถูกต้อง (รองรับทั้งปีและเดือน รวมถึงรูปแบบ 1ปี 6 เดือน)
        age_value = 0
        age_unit = 'ปี'  # ค่าเริ่มต้น
        if age:
            # ลบช่องว่างและข้อความที่ไม่จำเป็น
            age_clean = age.strip()
            
            # ตรวจสอบรูปแบบ 1ปี 6 เดือน หรือ 1 year 6 months
            year_month_pattern = r'(\d+)\s*(?:ปี|year)\s*(\d+)\s*(?:เดือน|month)'
            year_month_match = re.search(year_month_pattern, age_clean, re.IGNORECASE)
            
            if year_month_match:
                # รูปแบบ 1ปี 6 เดือน - แปลงเป็นเดือนทั้งหมด
                years = int(year_month_match.group(1))
                months = int(year_month_match.group(2))
                age_value = years * 12 + months
                age_unit = 'เดือน'
            else:
                # รูปแบบปกติ - แยกตัวเลขออกจากข้อความ
                age_match = re.search(r'\d+', age_clean)
                if age_match:
                    age_value = int(age_match.group())
                    # ตรวจสอบหน่วย (ปี หรือ เดือน)
                    if 'เดือน' in age_clean or 'month' in age_clean.lower():
                        age_unit = 'เดือน'
                    elif 'ปี' in age_clean or 'year' in age_clean.lower():
                        age_unit = 'ปี'
                    else:
                        # ถ้าไม่มีหน่วยระบุ ให้ถือว่าเป็นปี
                        age_unit = 'ปี'
                else:
                    age_value = 0
        
        # แปลงค่า status จาก ID
        status_id = request.form.get('status_id', '4')  # ค่าเริ่มต้นเป็น 4 (รอรับเลี้ยง)
        if status_id:
            status_id = int(status_id)
        
        try:
            # สร้างหมาใหม่
            dog = Dog(
            name=name, 
            age=age_value,  # ใช้ค่า age ที่แปลงแล้ว
            age_unit=age_unit,  # เพิ่มหน่วยอายุ
            color_id=color_id,  # ใช้ color_id ที่แปลงแล้ว
            breed_id=int(breed_id),
            gender=gender_id or 'ไม่ระบุ',  # ใช้ gender_id
            size_id=size_id,  # ใช้ size_id ที่แปลงแล้ว
            status_id=status_id,  # เพิ่มการจัดการสถานะ
            weight=float(weight) if weight else None,
            height=float(height) if height and height.strip() != '-' else None,
            personality=personality,
            temperament=temperament,
            health_status=health_status or 'สุขภาพดี',
            general_health=request.form.get('general_health'),
            description=description or 'ไม่มีข้อมูล',  # ใช้ค่าเริ่มต้นถ้าไม่มีข้อมูล
            found_location=found_location,
            found_date=found_date,
            intake_date=intake_date,
            image=filename,
            additional_images=additional_images,
            # ข้อมูลวัคซีน
            vaccine_shot=vaccine_shot_count,
            vaccine_name=request.form.get('vaccine_name'),
            vaccine_type=request.form.get('vaccine_type'),
            vaccine_date=vaccine_date,
            next_vaccine_date=next_vaccine_date,
            vaccine_notes=request.form.get('vaccine_notes'),
            # ข้อมูลการพบหมอ
            vet_visit=vet_visit,
            last_vet_visit_date=datetime.strptime(request.form.get('last_vet_visit_date', ''), '%Y-%m-%d').date() if request.form.get('last_vet_visit_date') and request.form.get('last_vet_visit_date').strip() else None,
            visit_type=request.form.get('visit_type'),
            visit_status=request.form.get('visit_status'),
            next_visit_date=datetime.strptime(request.form.get('next_visit_date', ''), '%Y-%m-%d').date() if request.form.get('next_visit_date') and request.form.get('next_visit_date').strip() else None,
            vet_visit_reason=request.form.get('visit_reason'),
            # ข้อมูลการทำหมัน
            is_spayed_neutered=is_spayed_neutered,
            spay_neuter_date=spay_neuter_date
            )
            
            db.session.add(dog)
            db.session.commit()
            
        except Exception as e:
            db.session.rollback()
            flash(f'เกิดข้อผิดพลาดในการบันทึกข้อมูล: {str(e)}', 'error')
            return redirect(url_for('add_dog'))
        
        # แสดงข้อความสำเร็จ
        flash('เพิ่มหมาใหม่เรียบร้อยแล้ว', 'success')
        
        # กลับไปที่หน้า add_dog เพื่อเพิ่มหมาตัวต่อไป
        return redirect(url_for('add_dog'))
    
    return render_template('dog_management/add_dog.html', breeds=breeds, genders=genders)

@app.route('/adoption_requests', methods=['GET', 'POST'])
@officer_required
def adoption_requests_page():
    # เพิ่ม pagination
    page = request.args.get('page', 1, type=int)
    per_page = 10  # แสดง 10 รายการต่อหน้า
    
    # ใช้ eager loading เพื่อแก้ N+1 query problem
    adoption_requests_query = Adoption.query.options(
        db.joinedload(Adoption.dog),
        db.joinedload(Adoption.user),
        db.joinedload(Adoption.approved_by)
    ).order_by(Adoption.id.desc())
    
    # ใช้ pagination
    pagination = adoption_requests_query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    adoption_requests = pagination.items
    
    # กรองข้อมูลที่เสียหายออก (None values)
    valid_adoption_requests = [request for request in adoption_requests if request is not None]
    
    return render_template('dog_management/adoption_requests.html', 
                         adoption_requests=valid_adoption_requests,
                         pagination=pagination)

@app.route('/update_adoption_status/<int:request_id>', methods=['POST'])
@officer_required
def update_adoption_status(request_id):
    action = request.form.get('action')
    adoption_request = Adoption.query.get(request_id)
    if adoption_request:
        if action == 'approve':
            # หา Status object สำหรับ 'อนุมัติแล้ว'
            approved_status = Status.query.filter_by(name='อนุมัติแล้ว').first()
            if approved_status:
                adoption_request.status_id = approved_status.id
            
            # บันทึกข้อมูลผู้อนุมัติ
            if session.get('user_id'):
                adoption_request.approved_by_id = session.get('user_id')
                adoption_request.approved_at = datetime.now()
            
            # เปลี่ยนสถานะหมาเป็น 'รับเลี้ยงแล้ว'
            if adoption_request.dog:
                adopted_status = Status.query.filter_by(name='รับเลี้ยงแล้ว').first()
                if adopted_status:
                    adoption_request.dog.status_id = adopted_status.id
            
            dog_name = adoption_request.dog.name if adoption_request.dog and adoption_request.dog.name else '-'
            print("[ลบระบบอีเมล]")
            flash('อนุมัติคำขอรับเลี้ยงสำเร็จ', 'success')
        elif action == 'reject':
            # หา Status object สำหรับ 'ปฏิเสธแล้ว'
            rejected_status = Status.query.filter_by(name='ปฏิเสธแล้ว').first()
            if rejected_status:
                adoption_request.status_id = rejected_status.id
            
            dog_name = adoption_request.dog.name if adoption_request.dog and adoption_request.dog.name else '-'
            print("[ลบระบบอีเมล]")
            flash('ปฏิเสธคำขอรับเลี้ยงสำเร็จ', 'warning')
        db.session.commit()
    return redirect(url_for('adoption_requests_page'))

@app.route('/delete_adoption_request/<int:request_id>', methods=['POST'])
@officer_required
def delete_adoption_request(request_id):
    adoption_request = Adoption.query.get(request_id)
    if adoption_request:
        # ลบไฟล์รูปภาพบ้านถ้ามี
        if adoption_request.house_photo:
            try:
                import os
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], adoption_request.house_photo)
                if os.path.exists(file_path):
                    os.remove(file_path)
            except Exception as e:
                print(f"Error deleting house photo: {e}")
        
        # ลบข้อมูลจากฐานข้อมูล
        db.session.delete(adoption_request)
        db.session.commit()
        flash('ลบคำขอรับเลี้ยงสำเร็จ', 'success')
    else:
        flash('ไม่พบคำขอรับเลี้ยงที่ต้องการลบ', 'error')
    return redirect(url_for('adoption_requests_page'))

@app.route('/dashboard/update_admin_notes/<int:request_id>', methods=['POST'])
@officer_required
def update_admin_notes(request_id):
    """อัปเดต admin notes สำหรับคำขอรับเลี้ยง"""
    try:
        adoption_request = Adoption.query.get(request_id)
        if not adoption_request:
            return jsonify({'success': False, 'error': 'ไม่พบคำขอรับเลี้ยง'}), 404
        
        data = request.get_json()
        admin_notes = data.get('admin_notes', '')
        
        # อัปเดต admin_notes
        adoption_request.admin_notes = admin_notes
        adoption_request.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'บันทึกข้อมูลเรียบร้อยแล้ว',
            'admin_notes': admin_notes
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Error updating admin notes: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'เกิดข้อผิดพลาดในการบันทึกข้อมูล'
        }), 500

# API endpoints สำหรับ VaccineRecord ถูกลบออกแล้ว - ใช้ HealthRecord แทน

# API endpoint สำหรับ get_vaccine_records ถูกลบออกแล้ว - ใช้ HealthRecord แทน

# API endpoint สำหรับ delete_vaccine_record ถูกลบออกแล้ว - ใช้ HealthRecord แทน

# เส้นทางสำหรับเจ้าหน้าที่จัดการการบริจาค
@app.route('/dashboard/donations')
@officer_required
def manage_donations():
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    # เริ่มต้น query
    query = Donation.query.options(
        db.joinedload(Donation.approved_by),
        db.joinedload(Donation.donation_type),
        db.joinedload(Donation.payment_method),
        db.joinedload(Donation.status)
    )
    
    # กรองตามสถานะ
    status = request.args.get('status')
    if status:
        query = query.filter(Donation.status.has(name=status))
    
    # กรองตามประเภทการบริจาค
    donation_type = request.args.get('donation_type')
    if donation_type:
        query = query.filter(Donation.donation_type.has(name=donation_type))
    
    # ค้นหาข้อความ
    search = request.args.get('search')
    if search:
        search_term = f'%{search}%'
        query = query.filter(
            db.or_(
                Donation.donor_name.like(search_term),
                Donation.donor_phone.like(search_term),
                Donation.item_name.like(search_term)
            )
        )
    
    # เรียงลำดับตามวันที่ล่าสุด
    query = query.order_by(Donation.created_at.desc())
    
    # แบ่งหน้า
    donations = query.paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('dashboard/dashboard_donations.html', 
                         donations=donations.items, 
                         pagination=donations)

@app.route('/dashboard/donation_details/<int:donation_id>')
@officer_required
def donation_details(donation_id):
    donation = Donation.query.options(
        db.joinedload(Donation.user).joinedload(User.role),
        db.joinedload(Donation.user).joinedload(User.status),
        db.joinedload(Donation.donation_type),
        db.joinedload(Donation.payment_method),
        db.joinedload(Donation.status)
    ).get_or_404(donation_id)
    return render_template('public/donation_details.html', donation=donation)

@app.route('/dashboard/update_donation_status/<int:donation_id>', methods=['POST'])
@officer_required
def update_donation_status(donation_id):
    try:
        donation = Donation.query.get_or_404(donation_id)
        new_status = request.form.get('status')
        admin_notes = request.form.get('admin_notes', '')
        
        if new_status in ['อนุมัติแล้ว', 'ปฏิเสธแล้ว']:
            # หา Status object ที่ตรงกับชื่อสถานะ (ใช้ donation_status)
            status_obj = None
            
            # ลองหาสถานะไทยก่อน
            if new_status == 'อนุมัติแล้ว':
                status_obj = Status.query.filter_by(name='อนุมัติแล้ว-บริจาค').first()
                if not status_obj:
                    status_obj = Status.query.filter_by(name='อนุมัติแล้ว').first()
                if not status_obj:
                    status_obj = Status.query.filter_by(name='donation_approved').first()
                if not status_obj:
                    status_obj = Status.query.filter_by(name='approved').first()
            elif new_status == 'ปฏิเสธแล้ว':
                status_obj = Status.query.filter_by(name='ปฏิเสธแล้ว-บริจาค').first()
                if not status_obj:
                    status_obj = Status.query.filter_by(name='ปฏิเสธแล้ว').first()
                if not status_obj:
                    status_obj = Status.query.filter_by(name='donation_rejected').first()
                if not status_obj:
                    status_obj = Status.query.filter_by(name='rejected').first()
            
            # ถ้ายังไม่เจอ ให้สร้างสถานะใหม่
            if not status_obj:
                try:
                    if new_status == 'อนุมัติแล้ว':
                        status_obj = Status(
                            name='อนุมัติแล้ว',
                            description='อนุมัติแล้ว',
                            sort_order=3
                        )
                    elif new_status == 'ปฏิเสธแล้ว':
                        status_obj = Status(
                            name='ปฏิเสธแล้ว',
                            description='ปฏิเสธแล้ว',
                            sort_order=4
                        )
                    db.session.add(status_obj)
                    db.session.flush()  # เพื่อให้ได้ ID
                except Exception as e:
                    # ถ้าเกิดข้อผิดพลาดในการสร้างสถานะ ให้ใช้สถานะที่มีอยู่
                    db.session.rollback()
                    status_obj = Status.query.first()
                    if not status_obj:
                        # ถ้าไม่มีสถานะใดๆ เลย ให้ใช้ ID = 1
                        status_obj = type('obj', (object,), {'id': 1})
            
            if status_obj:
                donation.status_id = status_obj.id
                
                # บันทึกข้อมูลผู้อนุมัติ
                if session.get('user_id'):
                    donation.approved_by_id = session.get('user_id')
                    donation.approved_at = datetime.now()
            
            donation.admin_notes = admin_notes
            donation.updated_at = datetime.utcnow()
            db.session.commit()
            
            # ส่งอีเมลแจ้งเตือน (ถ้ามีอีเมล)
            if donation.donor_email and new_status == 'อนุมัติแล้ว':
                try:
                    print("[ลบระบบอีเมล]")
                except:
                    pass  # ไม่ส่งอีเมลถ้าเกิดข้อผิดพลาด
            
            return jsonify({'success': True})
        
        return jsonify({'success': False, 'error': 'Invalid status'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': f'เกิดข้อผิดพลาด: {str(e)}'})

@app.route('/dashboard/delete_donation/<int:donation_id>', methods=['DELETE'])
@officer_required
def delete_donation(donation_id):
    try:
        donation = Donation.query.get_or_404(donation_id)
        db.session.delete(donation)
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': f'เกิดข้อผิดพลาด: {str(e)}'})



@app.route('/dashboard/update_donation_admin_notes/<int:donation_id>', methods=['POST'])
@officer_required
def update_donation_admin_notes(donation_id):
    """อัปเดต admin notes สำหรับการบริจาค"""
    try:
        donation = Donation.query.get(donation_id)
        if not donation:
            return jsonify({'success': False, 'error': 'ไม่พบข้อมูลการบริจาค'}), 404
        
        data = request.get_json()
        admin_notes = data.get('admin_notes', '')
        
        # อัปเดต admin_notes
        donation.admin_notes = admin_notes
        donation.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'บันทึกข้อมูลเรียบร้อยแล้ว',
            'admin_notes': admin_notes
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Error updating donation admin notes: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'เกิดข้อผิดพลาดในการบันทึกข้อมูล'
        }), 500

@app.route('/dashboard')
@officer_required
def dashboard():
    """Dashboard - สำหรับเจ้าหน้าที่เท่านั้น"""
    user = User.query.get(session.get('user_id'))
    
    # สถิติทั้งหมด
    # หา status IDs ที่ถูกต้อง
    waiting_dog_status = Status.query.filter_by(name='รอรับเลี้ยง').first()
    pending_adoption_status = Status.query.filter_by(name='pending').first()  # แก้ไข: ใช้ "pending" แทน "รอดำเนินการ"
    pending_donation_status = Status.query.filter_by(name='รอดำเนินการ').first()
    pending_user_status = Status.query.filter_by(name='รออนุมัติ').first()
    approved_adoption_status = Status.query.filter_by(name='อนุมัติแล้ว').first()  # แก้ไข: ใช้ "อนุมัติแล้ว" แทน "อนุมัติแล้ว-รับเลี้ยง"
    # สถานะสำหรับรายงานหมาที่พบ
    pending_report_status = Status.query.filter_by(name='รอดำเนินการ').first()
    
    
    # สถิติเพศหมาจร
    male_dogs_count = Dog.query.filter_by(gender='ผู้').count()
    female_dogs_count = Dog.query.filter_by(gender='เมีย').count()
    
    stats = {
        'total_dogs': Dog.query.count(),
        'total_adoptions': Adoption.query.count(),
        'total_donations': Donation.query.count(),
        'total_users': User.query.count(),
        'dogs_waiting': Dog.query.filter_by(status_id=waiting_dog_status.id).count() if waiting_dog_status else 0,
        'adoption_requests': Adoption.query.filter_by(status_id=pending_adoption_status.id).count() if pending_adoption_status else 0,
        'donations_pending': Donation.query.filter_by(status_id=pending_donation_status.id).count() if pending_donation_status else 0,
        'users_pending': User.query.filter_by(status_id=pending_user_status.id).count() if pending_user_status else 0,
        'dogs_adopted': Adoption.query.filter_by(status_id=approved_adoption_status.id).count() if approved_adoption_status else 0,
        'dog_requests': 0,  # ตาราง DogRequest ถูกลบออกแล้ว
        'dog_found_reports': DogFoundReport.query.count(),
        'dog_found_pending': DogFoundReport.query.filter_by(status_id=pending_report_status.id).count() if pending_report_status else 0,
        # สถิติเพศหมาจร
        'male_dogs': male_dogs_count,
        'female_dogs': female_dogs_count
    }
    
    # ข้อมูลล่าสุด
    latest_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    latest_dogs = Dog.query.order_by(Dog.created_at.desc()).limit(5).all()
    latest_adoptions_raw = Adoption.query.order_by(Adoption.created_at.desc()).limit(5).all()
    # กรองข้อมูลที่เสียหายออก (None values)
    latest_adoptions = [adoption for adoption in latest_adoptions_raw if adoption is not None]
    latest_donations = Donation.query.order_by(Donation.created_at.desc()).limit(5).all()
    
    # รายงานหมาจรล่าสุด (สำหรับ officer ขึ้นไป)
    latest_dog_reports = []
    if user.role and user.role.name == 'officer':  # Officer only
        latest_dog_reports = DogFoundReport.query.order_by(DogFoundReport.created_at.desc()).limit(5).all()
    
    # คำขอหมาจรล่าสุด (สำหรับ officer ขึ้นไป) - ตาราง DogRequest ถูกลบออกแล้ว
    latest_dog_requests = []
    total_dog_requests_count = 0
    
    # สถิติบทบาทผู้ใช้ (สำหรับ officer เท่านั้น)
    role_stats = []
    if user.role and user.role.name == 'officer':  # Officer only
        role_stats = db.session.query(
            UserRole.name,
            db.func.count(User.id).label('count')
        ).join(User).group_by(UserRole.name).all()
    
    
    # การแจ้งเตือนสุขภาพ (สำหรับ officer เท่านั้น)
    vaccination_reminders = []
    vet_reminders = []
    current_month = datetime.now().month
    current_year = datetime.now().year
    vaccine_month = current_month
    vaccine_year = current_year
    vet_month = current_month
    vet_year = current_year
    
    if user.role and user.role.name == 'officer':  # Officer and Admin
        
        # หาหมาจรที่ต้องฉีดวัคซีน (จาก HealthRecord)
        vaccination_reminders = HealthRecord.query.filter(
            HealthRecord.record_type == 'วัคซีน',
            db.extract('month', HealthRecord.record_date) == vaccine_month,
            db.extract('year', HealthRecord.record_date) == vaccine_year
        ).all()
        
        # หาหมาจรที่ต้องตรวจสุขภาพ (จาก HealthRecord)
        vet_reminders = HealthRecord.query.filter(
            HealthRecord.record_type == 'ตรวจสุขภาพ',
            db.extract('month', HealthRecord.record_date) == vet_month,
            db.extract('year', HealthRecord.record_date) == vet_year
        ).all()
    
    return render_template('dashboard/dashboard_new.html',
                         stats=stats,
                         latest_users=latest_users,
                         latest_dogs=latest_dogs,
                         latest_adoptions=latest_adoptions,
                         latest_donations=latest_donations,
                         latest_dog_reports=latest_dog_reports,
                         latest_dog_requests=latest_dog_requests,
                         total_dog_requests_count=total_dog_requests_count,
                         role_stats=role_stats,
                         vaccination_reminders=vaccination_reminders,
                         vet_reminders=vet_reminders,
                         current_month=current_month,
                         current_year=current_year,
                         vaccine_month=vaccine_month,
                         vaccine_year=vaccine_year,
                         vet_month=vet_month,
                         vet_year=vet_year,
                         user=user)

@app.route('/user_permissions', methods=['GET'])
@officer_required
def manage_user_permissions():
    # ดึงข้อมูลผู้ใช้ทั้งหมดพร้อมข้อมูล role และ status
    users = User.query.all()
    print(f"=== DEBUG: จำนวนผู้ใช้ที่พบ: {len(users)}")
    for user in users:
        if user:  # ตรวจสอบว่า user ไม่เป็น None
            print(f"User: {user.username}, Role: {user.role.name if user.role else 'None'}, Status: {user.status.name if user.status else 'None'}")
    
    # กรองเฉพาะผู้ใช้ที่ไม่เป็น None
    valid_users = [user for user in users if user is not None]
    print(f"=== DEBUG: จำนวนผู้ใช้ที่ถูกต้อง: {len(valid_users)}")
    
    return render_template('user_management/user_permissions.html', users=valid_users)

@app.route('/change_permission/<int:user_id>', methods=['POST'])
@officer_required
def change_permission(user_id):
    user = User.query.get(user_id)
    if user:
        action = request.form.get('action')
        
        if action == 'approve':
            pending_status = Status.query.filter_by(name='รออนุมัติ').first()
            if user.status_id == (pending_status.id if pending_status else 1):
                approved_status = Status.query.filter_by(name='อนุมัติแล้ว').first()
                user.status_id = approved_status.id if approved_status else 1
                db.session.commit()
                email_sent = print("[ลบระบบอีเมล]")
                if email_sent:
                    flash(f'อนุมัติผู้ใช้ {user.username} เรียบร้อยแล้ว', 'success')
                else:
                    flash(f'อนุมัติผู้ใช้ {user.username} แล้ว แต่ไม่สามารถส่งอีเมลได้', 'warning')
            else:
                flash('ผู้ใช้นี้ได้รับการอนุมัติแล้ว', 'error')
        elif action == 'reject':
            pending_status = Status.query.filter_by(name='รออนุมัติ').first()
            if user.status_id == (pending_status.id if pending_status else 1):
                rejected_status = Status.query.filter_by(name='ปฏิเสธแล้ว').first()
                user.status_id = rejected_status.id if rejected_status else 3
                db.session.commit()
                email_sent = print("[ลบระบบอีเมล]")
                if email_sent:
                    flash(f'ปฏิเสธผู้ใช้ {user.username} เรียบร้อยแล้ว', 'success')
                else:
                    flash(f'ปฏิเสธผู้ใช้ {user.username} แล้ว แต่ไม่สามารถส่งอีเมลได้', 'warning')
            else:
                flash('ผู้ใช้นี้ได้รับการอนุมัติแล้ว', 'error')
        else:
            # เปลี่ยน role
            new_role = request.form.get('role')
            if new_role in ['member', 'officer', 'Officer']:
                # ตรวจสอบสิทธิ์: เฉพาะเจ้าหน้าที่เท่านั้นที่สามารถเปลี่ยนเป็น officer ได้
                current_user_role = session.get('role', '')
                current_user_id = session.get('user_id')
                
                # ป้องกันการเปลี่ยน role ของตัวเอง
                if user.id == current_user_id:
                    flash('คุณไม่สามารถเปลี่ยนสิทธิ์ของตัวเองได้', 'error')
                    return redirect(url_for('manage_user_permissions'))
                
                # ตรวจสอบสิทธิ์ในการเปลี่ยนเป็น officer
                if new_role in ['officer', 'Officer'] and current_user_role != 'officer':
                    flash('คุณไม่มีสิทธิ์ในการเปลี่ยนผู้ใช้เป็นเจ้าหน้าที่', 'error')
                    return redirect(url_for('manage_user_permissions'))
                
                # หา UserRole object จากชื่อ
                role_obj = UserRole.query.filter_by(name=new_role).first()
                if role_obj:
                    user.role_id = role_obj.id
                    db.session.commit()
                    flash(f'เปลี่ยนสิทธิ์ของ {user.username} เป็น {new_role} แล้ว', 'success')
                else:
                    flash('ไม่พบบทบาทที่ระบุ', 'error')
            else:
                flash('สิทธิ์ไม่ถูกต้อง', 'error')
    else:
        flash('ไม่พบผู้ใช้', 'error')
    return redirect(url_for('manage_user_permissions'))

@app.route('/delete_user/<int:user_id>', methods=['POST'])
@officer_required
def delete_user(user_id):
    user = User.query.get(user_id)
    if user:
        if user.username == 'admin':
            flash('ไม่สามารถลบผู้ดูแลระบบหลักได้', 'error')
        else:
            db.session.delete(user)
            db.session.commit()
            flash(f'ลบผู้ใช้ {user.username} แล้ว', 'success')
    else:
        flash('ไม่พบผู้ใช้', 'error')
    return redirect(url_for('manage_user_permissions'))

@app.route('/approve_user/<int:user_id>', methods=['POST'])
@officer_required
def approve_user(user_id):
    user = User.query.get(user_id)
    pending_status = Status.query.filter_by(name='รออนุมัติ').first()
    if user and user.status_id == (pending_status.id if pending_status else 1):
        approved_status = Status.query.filter_by(name='อนุมัติแล้ว').first()
        user.status_id = approved_status.id if approved_status else 1
        db.session.commit()
        print("[ลบระบบอีเมล]")
        flash(f'อนุมัติผู้ใช้ {user.username} เรียบร้อยแล้ว', 'success')
    else:
        flash('ไม่พบผู้ใช้หรือผู้ใช้นี้ได้รับการอนุมัติแล้ว', 'error')
    return redirect(url_for('manage_user_permissions'))



# ฟังก์ชันเสริมสำหรับดู/แก้ไข/ลบหมา

@app.route('/dog/<int:dog_id>', methods=['GET', 'POST'])
@officer_required
def view_dog(dog_id):
    # ใช้ eager loading เพื่อโหลดข้อมูล color, breed, size, status
    dog = Dog.query.options(
        db.joinedload(Dog.color),
        db.joinedload(Dog.breed),
        db.joinedload(Dog.size),
        db.joinedload(Dog.status)
    ).get(dog_id)
    if not dog:
        return "ไม่พบข้อมูลหมา", 404
    
    # รับ parameter สำหรับข้อความแจ้งเตือน
    message = request.args.get('message', '')
    
    return render_template('dog_management/view_dog.html', dog=dog, message=message)

@app.route('/dog/name/<dog_name>', methods=['GET'])
@officer_required
def view_dog_by_name(dog_name):
    dog = Dog.query.filter_by(name=dog_name).first()
    if not dog:
        return "ไม่พบข้อมูลหมา", 404
    return render_template('dog_management/view_dog.html', dog=dog)

@app.route('/dog/edit/<int:dog_id>', methods=['GET', 'POST'])
def edit_dog(dog_id):
    dog = Dog.query.get(dog_id)
    breeds = Breed.query.all()
    # ไม่ต้องหา genders จาก Status แล้ว เพราะใช้ String ธรรมดา
    genders = [{'id': 'ผู้', 'name': 'ผู้'}, {'id': 'เมีย', 'name': 'เมีย'}]  # Mock data สำหรับ template
    if not dog:
        return "ไม่พบข้อมูลหมา", 404

    if request.method == 'POST':
        print("=== DEBUG: Form data received ===")
        for key, value in request.form.items():
            print(f"{key}: {value}")
        print("=== END DEBUG ===")
        
        # ตรวจสอบข้อมูลสำคัญ
        print("=== DEBUG: Important fields ===")
        print(f"description: '{request.form.get('description', 'NOT_FOUND')}'")
        print("=== END DEBUG ===")
        
        dog.name = request.form.get('name', dog.name)
        
        # แก้ไขการจัดการอายุ (รองรับรูปแบบ 1ปี 6 เดือน)
        age = request.form.get('age', '')
        if age:
            age_clean = age.strip()
            
            # ตรวจสอบรูปแบบ 1ปี 6 เดือน หรือ 1 year 6 months
            year_month_pattern = r'(\d+)\s*(?:ปี|year)\s*(\d+)\s*(?:เดือน|month)'
            year_month_match = re.search(year_month_pattern, age_clean, re.IGNORECASE)
            
            if year_month_match:
                # รูปแบบ 1ปี 6 เดือน - แปลงเป็นเดือนทั้งหมด
                years = int(year_month_match.group(1))
                months = int(year_month_match.group(2))
                dog.age = years * 12 + months
                dog.age_unit = 'เดือน'
            else:
                # รูปแบบปกติ - แยกตัวเลขออกจากข้อความ
                age_match = re.search(r'\d+', age_clean)
                if age_match:
                    dog.age = int(age_match.group())
                    # ตรวจสอบหน่วย (ปี หรือ เดือน)
                    if 'เดือน' in age_clean or 'month' in age_clean.lower():
                        dog.age_unit = 'เดือน'
                    elif 'ปี' in age_clean or 'year' in age_clean.lower():
                        dog.age_unit = 'ปี'
                    else:
                        # ถ้าไม่มีหน่วยระบุ ให้ถือว่าเป็นปี
                        dog.age_unit = 'ปี'
        
        dog.breed_id = int(request.form.get('breed_id', dog.breed_id))
        dog.gender = request.form.get('gender', dog.gender)
        
        # แปลงค่า status จาก ID
        status_id = request.form.get('status_id', '')
        if status_id:
            dog.status_id = int(status_id)
        
        dog.description = request.form.get('description', dog.description)
        height = request.form.get('height', '')
        if height:
            try:
                dog.height = float(height)
            except ValueError:
                pass
        
        # แปลงค่า color และ size จาก ID
        color_id = request.form.get('color_id', '')
        if color_id:
            dog.color_id = int(color_id)
        
        size_id = request.form.get('size_id', '')
        if size_id:
            dog.size_id = int(size_id)

        # จัดการข้อมูลบุคลิกภาพ
        personality_list = request.form.getlist('personality')
        personality_json = ','.join(personality_list) if personality_list else ''
        dog.personality = personality_json
        
        # จัดการข้อมูลสุขภาพ
        dog.health_status = request.form.get('general_health', dog.health_status)
        
        dog.temperament = request.form.get('temperament', dog.temperament)
        dog.description = request.form.get('description', dog.description)
        
        # Debug: ตรวจสอบข้อมูลหลังการอัปเดต
        print("=== DEBUG: After updating dog object ===")
        print(f"dog.description: '{dog.description}'")
        print("=== END DEBUG ===")
        
        # จัดการฟิลด์ความสูง
        height = request.form.get('height', '')
        if height:
            try:
                dog.height = float(height)
            except ValueError:
                pass
        
        # จัดการฟิลด์วันที่พบ
        found_date_str = request.form.get('found_date', '')
        if found_date_str:
            try:
                dog.found_date = datetime.strptime(found_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        
        # จัดการฟิลด์รูปภาพเพิ่มเติม
        additional_images = request.form.get('additional_images', '')
        if additional_images:
            dog.additional_images = additional_images
        
        # จัดการฟิลด์น้ำหนัก
        weight = request.form.get('weight', '')
        if weight:
            try:
                dog.weight = float(weight)
            except ValueError:
                pass
        
        # จัดการฟิลด์วันที่เข้ามาในโรงเรือน
        intake_date_str = request.form.get('intake_date', '')
        if intake_date_str:
            try:
                dog.intake_date = datetime.strptime(intake_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass

        # อัปเดตข้อมูลวัคซีนในตาราง dog
        vaccine_shot = request.form.get('vaccine_shot', '')
        if vaccine_shot and vaccine_shot.strip():
            try:
                dog.vaccine_shot = int(vaccine_shot)
            except ValueError:
                pass
        
        vaccine_name = request.form.get('vaccine_name', '')
        if vaccine_name:
            dog.vaccine_name = vaccine_name
            
        vaccine_type = request.form.get('vaccine_type', '')
        if vaccine_type:
            dog.vaccine_type = vaccine_type
            
        vaccine_date_str = request.form.get('vaccine_date', '')
        if vaccine_date_str and vaccine_date_str.strip():
            try:
                dog.vaccine_date = datetime.strptime(vaccine_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        else:
            dog.vaccine_date = None
            
        next_vaccine_date_str = request.form.get('next_vaccine_date', '')
        if next_vaccine_date_str and next_vaccine_date_str.strip():
            try:
                dog.next_vaccine_date = datetime.strptime(next_vaccine_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        else:
            dog.next_vaccine_date = None
            
        vaccine_notes = request.form.get('vaccine_notes', '')
        if vaccine_notes:
            dog.vaccine_notes = vaccine_notes
            
        print(f"อัปเดตข้อมูลวัคซีนในตาราง dog: vaccine_shot={dog.vaccine_shot}, vaccine_name={dog.vaccine_name}, vaccine_type={dog.vaccine_type}, vaccine_date={dog.vaccine_date}")

        # ===== แยกการบันทึกข้อมูล =====
        
        # 1. บันทึกข้อมูลวัคซีนลงตาราง health_record (ส่วนที่ 1: การฉีดวัคซีน)
        vaccine_name = request.form.get('vaccine_name', '')
        vaccine_dose_number = request.form.get('vaccine_dose_number', '')
        vaccine_type = request.form.get('vaccine_type', '')
        vaccine_date_str = request.form.get('vaccine_date', '')
        next_vaccine_date_str = request.form.get('next_vaccine_date', '')
        
        if vaccine_date_str and (vaccine_type or vaccine_name):
            try:
                vaccine_date = datetime.strptime(vaccine_date_str, '%Y-%m-%d').date()
                
                # ตรวจสอบว่ามีข้อมูลวัคซีนอยู่แล้วหรือไม่
                existing_vaccine = HealthRecord.query.filter_by(
                    dog_id=dog_id,
                    record_type='การฉีดวัคซีน',
                    record_date=vaccine_date
                ).first()
                
                # ใช้ vaccine_name หรือ vaccine_type ที่มีค่า
                vaccine_detail = vaccine_name if vaccine_name else vaccine_type
                
                if not existing_vaccine:
                    # สร้างข้อมูลวัคซีนใหม่
                    vaccine_record = HealthRecord(
                        dog_id=dog_id,
                        record_date=vaccine_date,
                        record_type='การฉีดวัคซีน',
                        vaccine_type=vaccine_detail,
                        vaccine_batch=vaccine_dose_number,
                        notes=request.form.get('vaccine_notes', ''),
                        next_vaccine_date=datetime.strptime(next_vaccine_date_str, '%Y-%m-%d').date() if next_vaccine_date_str and next_vaccine_date_str.strip() else None
                    )
                    db.session.add(vaccine_record)
                    print(f"บันทึกข้อมูลวัคซีนลงตาราง health_record: {vaccine_detail} วันที่ {vaccine_date}")
                else:
                    # อัปเดตข้อมูลวัคซีนที่มีอยู่
                    existing_vaccine.vaccine_type = vaccine_detail
                    existing_vaccine.vaccine_batch = vaccine_dose_number
                    existing_vaccine.notes = request.form.get('vaccine_notes', '')
                    existing_vaccine.next_vaccine_date = datetime.strptime(next_vaccine_date_str, '%Y-%m-%d').date() if next_vaccine_date_str and next_vaccine_date_str.strip() else None
                    print(f"อัปเดตข้อมูลวัคซีนในตาราง health_record: {vaccine_detail} วันที่ {vaccine_date}")
                    
            except ValueError as e:
                print(f"ข้อผิดพลาดในการบันทึกข้อมูลวัคซีน: {e}")

        # 2. บันทึกข้อมูลการทำหมันลงตาราง health_record (ส่วนที่ 2: การทำหมัน)
        spay_neuter_date_str = request.form.get('spay_neuter_date', '')
        spay_neuter_status = request.form.get('spay_neuter_status', '')
        
        if spay_neuter_date_str and spay_neuter_status == 'yes':
            try:
                spay_neuter_date = datetime.strptime(spay_neuter_date_str, '%Y-%m-%d').date()
                
                # ตรวจสอบว่ามีข้อมูลการทำหมันอยู่แล้วหรือไม่
                existing_spay = HealthRecord.query.filter_by(
                    dog_id=dog_id,
                    record_type='การทำหมัน',
                    record_date=spay_neuter_date
                ).first()
                
                if not existing_spay:
                    # สร้างข้อมูลการทำหมันใหม่
                    spay_record = HealthRecord(
                        dog_id=dog_id,
                        record_date=spay_neuter_date,
                        record_type='การทำหมัน',
                        is_spay_neuter=True,
                        spay_neuter_type='ทำหมัน',
                        notes=''
                    )
                    db.session.add(spay_record)
                    print(f"บันทึกข้อมูลการทำหมันลงตาราง health_record วันที่ {spay_neuter_date}")
                else:
                    # อัปเดตข้อมูลการทำหมันที่มีอยู่
                    existing_spay.is_spay_neuter = True
                    existing_spay.spay_neuter_type = 'ทำหมัน'
                    existing_spay.notes = ''
                    print(f"อัปเดตข้อมูลการทำหมันในตาราง health_record วันที่ {spay_neuter_date}")
                    
            except ValueError as e:
                print(f"ข้อผิดพลาดในการบันทึกข้อมูลการทำหมัน: {e}")

        # 3. ข้อมูลสุขภาพทั่วไปบันทึกในตาราง dog (ส่วนที่ 2: ข้อมูลสุขภาพทั่วไป)
        # (ข้อมูลเหล่านี้ถูกบันทึกไว้แล้วในโค้ดด้านบน)
        print("ข้อมูลสุขภาพทั่วไปบันทึกในตาราง dog:")
        print(f"   - health_status: {dog.health_status}")
        print(f"   - temperament: {dog.temperament}")
        print(f"   - description: {dog.description}")

        # อัปเดตข้อมูลการทำหมันในตาราง dog
        spay_neuter_status = request.form.get('spay_neuter_status', '')
        dog.is_spayed_neutered = spay_neuter_status == 'yes'
        
        spay_neuter_date_str = request.form.get('spay_neuter_date', '')
        if spay_neuter_date_str and spay_neuter_date_str.strip():
            try:
                dog.spay_neuter_date = datetime.strptime(spay_neuter_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        else:
            dog.spay_neuter_date = None
            
        print(f"อัปเดตข้อมูลการทำหมันในตาราง dog: is_spayed_neutered={dog.is_spayed_neutered}, spay_neuter_date={dog.spay_neuter_date}")
        
        # อัปเดตข้อมูลสุขภาพและการพบหมอในตาราง dog
        general_health = request.form.get('general_health', '')
        if general_health:
            dog.general_health = general_health
            
        last_vet_visit_date_str = request.form.get('last_vet_visit_date', '')
        if last_vet_visit_date_str and last_vet_visit_date_str.strip():
            try:
                dog.last_vet_visit_date = datetime.strptime(last_vet_visit_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        else:
            dog.last_vet_visit_date = None
            
        visit_type = request.form.get('visit_type', '')
        if visit_type:
            dog.visit_type = visit_type
            
        visit_status = request.form.get('visit_status', '')
        if visit_status:
            dog.visit_status = visit_status
            
        vet_visit_reason = request.form.get('visit_reason', '')
        if vet_visit_reason:
            dog.vet_visit_reason = vet_visit_reason
            
        next_visit_date_str = request.form.get('next_visit_date', '')
        if next_visit_date_str and next_visit_date_str.strip():
            try:
                dog.next_visit_date = datetime.strptime(next_visit_date_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        else:
            dog.next_visit_date = None
            
        print(f"อัปเดตข้อมูลสุขภาพและการพบหมอในตาราง dog: general_health={dog.general_health}, last_vet_visit_date={dog.last_vet_visit_date}, visit_type={dog.visit_type}, visit_status={dog.visit_status}")
        
        # จัดการข้อมูลรูปภาพเพิ่มเติม
        additional_images = request.form.get('additional_images', '')
        dog.additional_images = additional_images if additional_images else None
        
        # ข้อมูล reminder ถูกบันทึกในตาราง reminder แล้ว
        # ไม่ต้องบันทึกในตาราง dog อีกต่อไป

        image_file = request.files.get('image')
        if image_file and image_file.filename:
            # ตรวจสอบประเภทไฟล์
            allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
            if '.' in image_file.filename and \
               image_file.filename.rsplit('.', 1)[1].lower() in allowed_extensions:
                # ลบไฟล์รูปภาพเก่า (ถ้ามี)
                if dog.image and dog.image != 'default_dog.jpg':
                    old_image_path = os.path.join(app.config['UPLOAD_FOLDER'], dog.image)
                    if os.path.exists(old_image_path):
                        try:
                            os.remove(old_image_path)
                        except Exception as e:
                            print(f"ไม่สามารถลบไฟล์รูปภาพเก่า: {e}")
                
                # เพิ่ม timestamp เพื่อป้องกันชื่อไฟล์ซ้ำ
                original_filename = secure_filename(image_file.filename)
                file_name, ext = os.path.splitext(original_filename)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"{file_name}_{timestamp}{ext}"
                image_file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                dog.image = filename
            else:
                flash('ไฟล์รูปภาพไม่ถูกต้อง กรุณาใช้ไฟล์ .png, .jpg, .jpeg, หรือ .gif', 'error')
                return render_template('dog_management/edit_dog.html', dog=dog, breeds=breeds, genders=genders)
        
        # ส่งอีเมลทันทีหากเลือก "ส่งตอนนี้"
        emails_sent = []
        vaccine_reminder = request.form.get('vaccine_reminder')
        vet_reminder = request.form.get('vet_reminder')
        
        # ระบบแจ้งเตือนอีเมลถูกลบออกแล้ว - ไม่ได้ใช้งานจริง
        # if vaccine_reminder == '0':
        #     if send_vaccine_reminder_email():
        #         emails_sent.append('อีเมลแจ้งเตือนวัคซีน')
        
        # if vet_reminder == '0':
        #     if send_vet_visit_reminder_email():
        #         emails_sent.append('อีเมลแจ้งเตือนพบหมอ')
        
        print("=== DEBUG: Before commit ===")
        print(f"Dog health_status: {dog.health_status}")
        print(f"Dog temperament: {dog.temperament}")
        print(f"Dog height: {dog.height}")
        print(f"Dog description: {dog.description}")
        print(f"Dog personality: {dog.personality}")
        print("=== END DEBUG ===")
        
        try:
            db.session.commit()
            print("=== DEBUG: After commit ===")
            print("Data committed to database successfully")
            
            # ตรวจสอบข้อมูลในฐานข้อมูลหลัง commit
            db.session.refresh(dog)
            print(f"dog.description after commit: '{dog.description}'")
            print("=== END DEBUG ===")
        except Exception as e:
            print(f"ข้อผิดพลาดในการบันทึกข้อมูล: {e}")
            db.session.rollback()
            flash(f'เกิดข้อผิดพลาดในการบันทึกข้อมูล: {str(e)}', 'error')
            return redirect(url_for('edit_dog', dog_id=dog_id))
        
        # แสดงข้อความตามผลการส่งอีเมล
        if emails_sent:
            flash(f'อัปเดตข้อมูลหมาเรียบร้อยแล้ว และส่ง{", ".join(emails_sent)}เรียบร้อย', 'success')
        else:
            flash('อัปเดตข้อมูลหมาเรียบร้อยแล้ว', 'success')
        
        print(f"=== DEBUG: Redirecting to view_dog with dog_id={dog_id} ===")
        return redirect(url_for('view_dog', dog_id=dog_id))

    return render_template('dog_management/edit_dog.html', dog=dog, breeds=breeds, genders=genders)

@app.route('/dog/delete/<int:dog_id>', methods=['GET', 'POST'])
@officer_required
def delete_dog(dog_id):
    dog = Dog.query.get(dog_id)
    if dog:
        try:
            # ลบข้อมูลที่เกี่ยวข้องก่อน
            # ลบคำขอรับเลี้ยงที่เกี่ยวข้องกับสุนัขตัวนี้
            adoptions = Adoption.query.filter_by(dog_id=dog_id).all()
            for adoption in adoptions:
                db.session.delete(adoption)
            
            # ลบสุนัข
            db.session.delete(dog)
            db.session.commit()
            flash('ลบข้อมูลสุนัขสำเร็จ', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'เกิดข้อผิดพลาดในการลบข้อมูล: {str(e)}', 'error')
    else:
        flash('ไม่พบข้อมูลสุนัข', 'error')
    
    return redirect(url_for('manage_dogs'))

def is_password_strong(password, role='user'):
    # Admin ต้องยาว > 15 ตัวอักษร
    if role == 'admin' and len(password) < 15:
        return False, 'รหัสผ่านแอดมินต้องยาวอย่างน้อย 15 ตัวอักษร'
    # User ทั่วไป ไม่ตรวจสอบอะไรเลย
    return True, ''

def send_email_notification(*args, **kwargs):
    """send_email_notification (ลบระบบอีเมล)"""
    try:
        print(f"📧 [ลบระบบอีเมล] เรียกใช้ send_email_notification")
        print(f"📋 อาร์กิวเมนต์: {args}")
        return True
    except Exception as e:
        print(f"❌ เกิดข้อผิดพลาด: {str(e)}")
        return False
            
def send_approval_email(*args, **kwargs):
    """send_approval_email (ลบระบบอีเมล)"""
    try:
        print(f"[ลบระบบอีเมล] เรียกใช้ send_approval_email")
        print(f"📋 อาร์กิวเมนต์: {args}")
        return True
    except Exception as e:
        print(f"เกิดข้อผิดพลาด: {str(e)}")
        return False

def send_adoption_approved_email(*args, **kwargs):
    """send_adoption_approved_email (ลบระบบอีเมล)"""
    try:
        print(f"[ลบระบบอีเมล] เรียกใช้ send_adoption_approved_email")
        print(f"อาร์กิวเมนต์: {args}")
        return True
    except Exception as e:
        print(f"เกิดข้อผิดพลาด: {str(e)}")
        return False

def send_donation_approved_email(*args, **kwargs):
    """send_donation_approved_email (ลบระบบอีเมล)"""
    try:
        print(f"[ลบระบบอีเมล] เรียกใช้ send_donation_approved_email")
        print(f"าร์กิวเมนต์: {args}")
        return True
    except Exception as e:
        print(f"เกิดข้อผิดพลาด: {str(e)}")
        return False

def send_adoption_rejected_email(*args, **kwargs):
    """send_adoption_rejected_email (ลบระบบอีเมล)"""
    try:
        print(f"[ลบระบบอีเมล] เรียกใช้ send_adoption_rejected_email")
        print(f"อาร์กิวเมนต์: {args}")
        return True
    except Exception as e:
        print(f"เกิดข้อผิดพลาด: {str(e)}")
        return False

def send_rejection_email(*args, **kwargs):
    """send_rejection_email (ลบระบบอีเมล)"""
    try:
        print(f"[ลบระบบอีเมล] เรียกใช้ send_rejection_email")
        print(f"อาร์กิวเมนต์: {args}")
        return True
    except Exception as e:
        print(f"เกิดข้อผิดพลาด: {str(e)}")
        return False

@app.route('/adopted_dogs')
@login_required
def adopted_dogs():
    # ใช้ eager loading เพื่อดึงข้อมูล adoption และ user ที่เกี่ยวข้อง
    dogs = Dog.query.options(
        db.joinedload(Dog.adoptions).joinedload(Adoption.user),
        db.joinedload(Dog.adoptions).joinedload(Adoption.approved_by),
        db.joinedload(Dog.adoptions).joinedload(Adoption.status),
        db.joinedload(Dog.breed),
        db.joinedload(Dog.color),
        db.joinedload(Dog.size)
    ).join(Status, Dog.status_id == Status.id).filter(
        Status.name=='รับเลี้ยงแล้ว'
    ).order_by(Dog.id.desc()).all()
    
    return render_template('dog_management/adopted_dogs.html', dogs=dogs)

@app.route('/delete_adopted_dog', methods=['POST'])
@login_required
def delete_adopted_dog():
    """ลบข้อมูลหมาที่รับเลี้ยงแล้ว"""
    try:
        dog_id = request.form.get('dog_id')
        
        if not dog_id:
            flash('ไม่พบ ID ของหมา', 'error')
            return redirect(url_for('adopted_dogs'))
        
        # ค้นหาหมาในฐานข้อมูล
        dog = Dog.query.get(dog_id)
        if not dog:
            flash('ไม่พบข้อมูลหมา', 'error')
            return redirect(url_for('adopted_dogs'))
        
        # ตรวจสอบว่าหมามีสถานะ "รับเลี้ยงแล้ว" หรือไม่
        if not dog.status or dog.status.name != 'รับเลี้ยงแล้ว':
            flash('ไม่สามารถลบข้อมูลหมาที่ไม่ได้อยู่ในสถานะ "รับเลี้ยงแล้ว"', 'error')
            return redirect(url_for('adopted_dogs'))
        
        # ลบข้อมูล adoption ที่เกี่ยวข้อง
        for adoption in dog.adoptions:
            db.session.delete(adoption)
        
        # ลบข้อมูลหมา
        db.session.delete(dog)
        db.session.commit()
        
        flash(f'ลบข้อมูลหมา "{dog.name}" เรียบร้อยแล้ว', 'success')
        
    except Exception as e:
        db.session.rollback()
        print(f"Error deleting adopted dog: {e}")
        flash('เกิดข้อผิดพลาดในการลบข้อมูล', 'error')
    
    return redirect(url_for('adopted_dogs'))

@app.route('/api/adopted_dogs')
def api_adopted_dogs():
    """API endpoint สำหรับดึงข้อมูลหมาที่รับเลี้ยงแล้ว"""
    try:
        # ดึงข้อมูลหมาที่มีสถานะ "รับเลี้ยงแล้ว"
        dogs = Dog.query.options(
            db.joinedload(Dog.breed),
            db.joinedload(Dog.color),
            db.joinedload(Dog.size),
            db.joinedload(Dog.status)
        ).join(Status, Dog.status_id == Status.id).filter(
            Status.name == 'รับเลี้ยงแล้ว'
        ).order_by(Dog.id.desc()).all()
        
        # แปลงข้อมูลเป็น JSON format
        dogs_data = []
        for dog in dogs:
            dog_data = {
                'id': dog.id,
                'name': dog.name,
                'age': dog.age,
                'age_unit': dog.age_unit,
                'gender': dog.gender,
                'breed': dog.breed.name if dog.breed else None,
                'color': dog.color.name if dog.color else None,
                'size': dog.size.name if dog.size else None,
                'weight': dog.weight,
                'description': dog.description,
                'personality': dog.personality,
                'temperament': dog.temperament,
                'health_status': dog.health_status,
                'found_location': dog.found_location,
                'intake_date': dog.intake_date.strftime('%d/%m/%Y') if dog.intake_date else None,
                'image_url': url_for('static', filename='uploads/' + dog.image) if dog.image else url_for('static', filename='images/default-dog.jpg')
            }
            dogs_data.append(dog_data)
        
        return jsonify({
            'success': True,
            'dogs': dogs_data,
            'count': len(dogs_data)
        })
        
    except Exception as e:
        print(f"Error in api_adopted_dogs: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'ไม่สามารถดึงข้อมูลหมาที่รับเลี้ยงแล้วได้',
            'dogs': [],
            'count': 0
        }), 500

@app.route('/api/unavailable_dogs')
def api_unavailable_dogs():
    """API endpoint สำหรับดึงข้อมูลหมาที่ไม่พร้อมรับเลี้ยง"""
    try:
        # ดึงข้อมูลหมาที่มีสถานะ "ไม่พร้อมรับเลี้ยง"
        dogs = Dog.query.options(
            db.joinedload(Dog.breed),
            db.joinedload(Dog.color),
            db.joinedload(Dog.size),
            db.joinedload(Dog.status)
        ).join(Status, Dog.status_id == Status.id).filter(
            Status.name == 'ไม่พร้อมรับเลี้ยง'
        ).order_by(Dog.id.desc()).all()
        
        # แปลงข้อมูลเป็น JSON format
        dogs_data = []
        for dog in dogs:
            dog_data = {
                'id': dog.id,
                'name': dog.name,
                'age': dog.age,
                'age_unit': dog.age_unit,
                'gender': dog.gender,
                'breed': dog.breed.name if dog.breed else None,
                'color': dog.color.name if dog.color else None,
                'size': dog.size.name if dog.size else None,
                'weight': dog.weight,
                'description': dog.description,
                'personality': dog.personality,
                'temperament': dog.temperament,
                'health_status': dog.health_status,
                'found_location': dog.found_location,
                'intake_date': dog.intake_date.strftime('%d/%m/%Y') if dog.intake_date else None,
                'image_url': url_for('static', filename='uploads/' + dog.image) if dog.image else url_for('static', filename='images/default-dog.jpg')
            }
            dogs_data.append(dog_data)
        
        return jsonify({
            'success': True,
            'dogs': dogs_data,
            'count': len(dogs_data)
        })
        
    except Exception as e:
        print(f"Error in api_unavailable_dogs: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'ไม่สามารถดึงข้อมูลหมาที่ไม่พร้อมรับเลี้ยงได้',
            'dogs': [],
            'count': 0
        }), 500

@app.route('/api/dog/<int:dog_id>', methods=['GET'])
def get_dog_data(dog_id):
    """API endpoint สำหรับดึงข้อมูลสุนัข"""
    try:
        # ดึงข้อมูลสุนัข
        dog = Dog.query.get(dog_id)
        if not dog:
            return jsonify({'error': 'ไม่พบข้อมูลสุนัข'}), 404
        
        # ข้อมูลถูกเก็บในตาราง Dog แล้ว ไม่ต้องดึงจาก HealthRecord
        
        # สร้างข้อมูลสุนัขแบบครบถ้วน
        dog_data = {
            'id': dog.id,
            'name': dog.name,
            'health_status': dog.health_status,
            'temperament': dog.temperament,
            'height': dog.height,
            'description': dog.description,
            'personality': dog.personality,
            'weight': dog.weight,
            'age': dog.age,
            'age_unit': dog.age_unit,
            'gender': dog.gender,
            'found_date': dog.found_date.strftime('%Y-%m-%d') if dog.found_date else None,
            'found_location': dog.found_location,
            'intake_date': dog.intake_date.strftime('%Y-%m-%d') if dog.intake_date else None,
            'additional_images': dog.additional_images,
            'image': dog.image,
            'is_spayed_neutered': dog.is_spayed_neutered,
            'spay_neuter_date': dog.spay_neuter_date.strftime('%Y-%m-%d') if dog.spay_neuter_date else None,
            'vaccine_date': dog.vaccine_date.strftime('%Y-%m-%d') if dog.vaccine_date else None,
            'next_vaccine_date': dog.next_vaccine_date.strftime('%Y-%m-%d') if dog.next_vaccine_date else None,
            'vet_visit': dog.vet_visit.strftime('%Y-%m-%d') if dog.vet_visit else None,
            'vet_visit_reason': dog.vet_visit_reason,
            'vaccine_shot': dog.vaccine_shot,
            'vaccine_name': dog.vaccine_name,
            'vaccine_type': dog.vaccine_type,
            'vaccine_notes': dog.vaccine_notes,
            'general_health': dog.general_health,
            'last_vet_visit_date': dog.last_vet_visit_date.strftime('%Y-%m-%d') if dog.last_vet_visit_date else None,
            'visit_type': dog.visit_type,
            'visit_status': dog.visit_status,
            'next_visit_date': dog.next_visit_date.strftime('%Y-%m-%d') if dog.next_visit_date else None,
            'created_at': dog.created_at.strftime('%Y-%m-%d %H:%M:%S') if dog.created_at else None,
            'updated_at': dog.updated_at.strftime('%Y-%m-%d %H:%M:%S') if dog.updated_at else None,
            # ข้อมูลจาก Foreign Keys
            'breed_name': dog.breed.name if dog.breed else None,
            'color_name': dog.color.name if dog.color else None,
            'size_name': dog.size.name if dog.size else None,
            'status_name': dog.status.name if dog.status else None,
            # ข้อมูลถูกเก็บในตาราง Dog แล้ว
        }
        
        return jsonify({
            'success': True,
            'dog': dog_data
        })
        
    except Exception as e:
        print(f"Error in get_dog_data: {e}")
        return jsonify({'error': 'เกิดข้อผิดพลาดในการดึงข้อมูล'}), 500

@app.route('/api/health-records', methods=['POST'])
def add_health_record():
    """เพิ่มประวัติสุขภาพใหม่"""
    try:
        data = request.get_json()
        
        dog_id = data.get('dog_id')
        record_date = data.get('record_date')
        record_type = data.get('record_type')
        diagnosis = data.get('diagnosis')
        treatment = data.get('treatment')
        medication = data.get('medication')
        dosage = data.get('dosage')
        duration = data.get('duration')
        vaccine_type = data.get('vaccine_type')
        vaccine_batch = data.get('vaccine_batch')
        next_vaccine_date = data.get('next_vaccine_date')
        is_spay_neuter = data.get('is_spay_neuter', False)
        spay_neuter_type = data.get('spay_neuter_type')
        weight = data.get('weight')
        temperature = data.get('temperature')
        heart_rate = data.get('heart_rate')
        blood_pressure = data.get('blood_pressure')
        notes = data.get('notes')
        
        # ตรวจสอบว่าหมามีอยู่จริง
        dog = Dog.query.get(dog_id)
        if not dog:
            return jsonify({
                'success': False,
                'error': 'ไม่พบข้อมูลสุนัข'
            }), 404
        
        # สร้าง HealthRecord ใหม่
        health_record = HealthRecord(
            dog_id=dog_id,
            record_date=datetime.strptime(record_date, '%Y-%m-%d').date() if record_date else datetime.now().date(),
            record_type=record_type or 'การตรวจสุขภาพ',
            diagnosis=diagnosis,
            treatment=treatment,
            medication=medication,
            dosage=dosage,
            duration=duration,
            vaccine_type=vaccine_type,
            vaccine_batch=vaccine_batch,
            next_vaccine_date=datetime.strptime(next_vaccine_date, '%Y-%m-%d').date() if next_vaccine_date else None,
            is_spay_neuter=is_spay_neuter,
            spay_neuter_type=spay_neuter_type,
            weight=float(weight) if weight else None,
            temperature=float(temperature) if temperature else None,
            heart_rate=int(heart_rate) if heart_rate else None,
            blood_pressure=blood_pressure,
            notes=notes,
        )
        
        db.session.add(health_record)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'เพิ่มประวัติสุขภาพเรียบร้อยแล้ว',
            'record_id': health_record.id
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Error adding health record: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'เกิดข้อผิดพลาดในการเพิ่มประวัติสุขภาพ'
        }), 500

@app.route('/api/health-records/<int:dog_id>', methods=['GET'])
def get_health_records(dog_id):
    """API endpoint สำหรับดึงข้อมูล health_records ของสุนัข"""
    try:
        health_records = HealthRecord.query.filter_by(dog_id=dog_id).order_by(HealthRecord.record_date.desc()).all()
        
        records_data = []
        for record in health_records:
            record_data = {
                'id': record.id,
                'dog_id': record.dog_id,
                'record_date': record.record_date.strftime('%Y-%m-%d') if record.record_date else None,
                'record_type': record.record_type,
                'vaccine_type': record.vaccine_type,
                'vaccine_batch': record.vaccine_batch,
                'notes': record.notes,
                'is_spay_neuter': record.is_spay_neuter,
                'spay_neuter_type': record.spay_neuter_type,
                'next_vaccine_date': record.next_vaccine_date.strftime('%Y-%m-%d') if record.next_vaccine_date else None,
                'created_at': record.created_at.strftime('%Y-%m-%d %H:%M:%S') if record.created_at else None
            }
            records_data.append(record_data)
        
        return jsonify({
            'success': True,
            'health_records': records_data
        })
        
    except Exception as e:
        print(f"Error in get_health_records: {e}")
        return jsonify({'error': 'เกิดข้อผิดพลาดในการดึงข้อมูล health_records'}), 500

@app.route('/api/health_history', methods=['POST'])
def add_health_history():
    """เพิ่มประวัติสุขภาพใหม่ (compatible with frontend)"""
    try:
        # รับข้อมูลจาก FormData
        dog_id = request.form.get('dog_id')
        health_date = request.form.get('new_health_date')
        health_type = request.form.get('new_health_type')
        health_details = request.form.get('new_health_details')
        veterinarian = request.form.get('new_health_veterinarian')
        status = request.form.get('new_health_status')
        visit_reason = request.form.get('new_health_visit_reason')
        next_visit = request.form.get('new_health_next_visit')
        
        if not dog_id or not health_date or not health_type or not health_details:
            return jsonify({
                'success': False,
                'error': 'ข้อมูลไม่ครบถ้วน'
            }), 400
        
        # ตรวจสอบว่าหมามีอยู่จริง
        dog = Dog.query.get(dog_id)
        if not dog:
            return jsonify({
                'success': False,
                'error': 'ไม่พบข้อมูลสุนัข'
            }), 404
        
        # สร้าง HealthRecord ใหม่
        health_record = HealthRecord(
            dog_id=dog_id,
            record_date=datetime.strptime(health_date, '%Y-%m-%d').date(),
            record_type=health_type,
            notes=health_details,
        )
        
        db.session.add(health_record)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'เพิ่มประวัติสุขภาพเรียบร้อยแล้ว',
            'record_id': health_record.id
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Error adding health history: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'เกิดข้อผิดพลาดในการเพิ่มประวัติสุขภาพ'
        }), 500

@app.route('/api/health_history/<int:dog_id>', methods=['GET'])
def get_health_history(dog_id):
    """ดึงประวัติสุขภาพของสุนัข (compatible with frontend)"""
    try:
        health_records = HealthRecord.query.filter_by(dog_id=dog_id).order_by(HealthRecord.record_date.desc()).all()
        
        records_data = []
        for record in health_records:
            record_data = {
                'id': record.id,
                'health_date': record.record_date.strftime('%Y-%m-%d') if record.record_date else None,
                'health_type': record.record_type,
                'health_details': record.notes,
                'status': 'เสร็จสิ้น',
                'visit_reason': record.notes,
                'next_visit': None,
                'created_at': record.created_at.strftime('%Y-%m-%d %H:%M:%S') if record.created_at else None
            }
            records_data.append(record_data)
        
        return jsonify({
            'success': True,
            'health_history': records_data
        })
        
    except Exception as e:
        print(f"Error in get_health_history: {e}")
        return jsonify({'error': 'เกิดข้อผิดพลาดในการดึงข้อมูลประวัติสุขภาพ'}), 500

@app.route('/api/health_history/<int:record_id>', methods=['DELETE'])
def delete_health_history(record_id):
    """ลบประวัติสุขภาพ"""
    try:
        health_record = HealthRecord.query.get(record_id)
        if not health_record:
            return jsonify({
                'success': False,
                'error': 'ไม่พบประวัติสุขภาพ'
            }), 404
        
        db.session.delete(health_record)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'ลบประวัติสุขภาพเรียบร้อยแล้ว'
        })
        
    except Exception as e:
        db.session.rollback()
        print(f"Error deleting health history: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'เกิดข้อผิดพลาดในการลบประวัติสุขภาพ'
        }), 500

@app.route('/manage_dogs')
@officer_required
def manage_dogs():
    # Get search parameters
    search_name = request.args.get('search_name', '')
    search_status = request.args.get('search_status', '')
    search_breed = request.args.get('search_breed', '')
    search_size = request.args.get('search_size', '')
    search_gender = request.args.get('search_gender', '')
    
    # Start with base query - แสดงข้อมูลทั้งหมดก่อน พร้อม eager loading
    query = Dog.query.options(
        db.joinedload(Dog.color),
        db.joinedload(Dog.breed),
        db.joinedload(Dog.size),
        db.joinedload(Dog.status)
    )
    
    # Apply filters
    if search_name:
        query = query.filter(Dog.name.like(f'%{search_name}%'))
    
    if search_status:
        query = query.filter(Dog.status.has(name=search_status))
    
    if search_breed:
        query = query.filter(Dog.breed_id == int(search_breed))
    
    if search_size:
        query = query.filter(Dog.size.has(name=search_size))
    
    if search_gender:
        query = query.filter(Dog.gender == search_gender)
    
    # Order by ID descending
    dogs = query.order_by(Dog.id.desc()).all()
    breeds = Breed.query.all()
    # ไม่ต้องหา genders จาก Status แล้ว เพราะใช้ String ธรรมดา
    genders = [{'id': 'ผู้', 'name': 'ผู้'}, {'id': 'เมีย', 'name': 'เมีย'}]  # Mock data สำหรับ template
    
    return render_template('dog_management/manage_dogs.html', dogs=dogs, breeds=breeds, genders=genders)

# เส้นทางสำหรับการสมัครสมาชิก
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # Debug: แสดงข้อมูลที่ได้รับ
        print("=== DEBUG: ข้อมูลที่ได้รับจากฟอร์ม ===")
        print(f"Form data: {request.form}")
        print(f"Files: {request.files}")
        
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        # รองรับทั้งฟอร์มเก่าและใหม่
        full_name = request.form.get('full_name') or request.form.get('name')
        if not full_name:
            # ถ้าไม่มี full_name หรือ name ให้รวม first_name และ last_name
            first_name = request.form.get('first_name', '')
            last_name = request.form.get('last_name', '')
            full_name = f"{first_name} {last_name}".strip()
        
        phone = request.form.get('phone')
        address = request.form.get('address')
        living_environment = request.form.get('living_environment')
        has_other_pets = request.form.get('has_other_pets') == 'on'
        
        print(f"Username: {username}")
        print(f"Email: {email}")
        print(f"Password: {password}")
        print(f"Full Name: {full_name}")
        print(f"Phone: {phone}")
        print(f"Address: {address}")
        print(f"Confirm Password: {request.form.get('confirm_password')}")
        
        # ตรวจสอบข้อมูลที่จำเป็น
        required_fields = {
            'username': username,
            'email': email,
            'password': password,
            'full_name': full_name,
            'phone': phone,
            'address': address
        }
        
        missing_fields = [field for field, value in required_fields.items() if not value]
        
        if missing_fields:
            print(f"ข้อมูลไม่ครบถ้วน - ฟิลด์ที่ขาดหายไป: {missing_fields}")
            print(f"ข้อมูลที่ได้รับ: {required_fields}")
            flash('กรุณากรอกข้อมูลให้ครบถ้วน', 'error')
            return redirect(url_for('register'))
        
        # ตรวจสอบรูปแบบอีเมล
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            print("รูปแบบอีเมลไม่ถูกต้อง")
            flash('รูปแบบอีเมลไม่ถูกต้อง', 'error')
            return redirect(url_for('register'))
        
        # ตรวจสอบรหัสผ่านยืนยัน
        confirm_password = request.form.get('confirm_password')
        if password != confirm_password:
            flash('รหัสยังไม่ตรงกัน', 'error')
            return redirect(url_for('register'))
        
        # ตรวจสอบว่ามี username หรือ email ซ้ำหรือไม่
        if User.query.filter_by(username=username).first():
            flash('ชื่อผู้ใช้นี้มีอยู่แล้ว', 'error')
            return redirect(url_for('register'))
        if User.query.filter_by(email=email).first():
            flash('อีเมลนี้มีผู้ใช้งานแล้ว', 'error')
            return redirect(url_for('register'))
        
        # จัดการไฟล์รูปภาพ
        profile_image_file = request.files.get('profile_image')
        profile_image_filename = ''
        if profile_image_file and profile_image_file.filename != '':
            allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
            if '.' in profile_image_file.filename and \
               profile_image_file.filename.rsplit('.', 1)[1].lower() in allowed_extensions:
                profile_image_filename = secure_filename(profile_image_file.filename)
                profile_image_file.save(os.path.join(app.config['UPLOAD_FOLDER'], profile_image_filename))
            else:
                flash('ไฟล์รูปภาพไม่ถูกต้อง กรุณาใช้ไฟล์ .png, .jpg, .jpeg, หรือ .gif', 'error')
                return redirect(url_for('register'))
        
        # หา role_id และ status_id จากตาราง
        user_role = UserRole.query.filter_by(name='member').first()
        pending_status = Status.query.filter_by(name='รออนุมัติ').first()
        approved_status = Status.query.filter_by(name='อนุมัติแล้ว').first()
        officer_role = UserRole.query.filter_by(name='officer').first()
        
        print(f"User Role: {user_role.name if user_role else None} (ID: {user_role.id if user_role else None})")
        print(f"Pending Status: {pending_status.name if pending_status else None} (ID: {pending_status.id if pending_status else None})")
        print(f"Approved Status: {approved_status.name if approved_status else None} (ID: {approved_status.id if approved_status else None})")
        print(f"Officer Role: {officer_role.name if officer_role else None} (ID: {officer_role.id if officer_role else None})")
        
        # ถ้าไม่พบ pending_status ให้ใช้ default
        if not pending_status:
            print("ไม่พบ pending_status - กำลังสร้างใหม่")
            from sqlalchemy import text
            from datetime import datetime
            db.session.execute(text("INSERT INTO status (name, description, created_at) VALUES ('รออนุมัติ', 'สถานะรออนุมัติ', :created_at)"), {'created_at': datetime.now()})
            db.session.commit()
            pending_status = Status.query.filter_by(name='รออนุมัติ').first()
            print(f"สร้าง pending_status เรียบร้อยแล้ว (ID: {pending_status.id if pending_status else None})")
        
        # ถ้าไม่พบ user_role ให้ใช้ default
        if not user_role:
            print("ไม่พบ user_role - กำลังสร้างใหม่")
            from sqlalchemy import text
            from datetime import datetime
            db.session.execute(text("INSERT INTO user_role (name, display_name, description, permissions, level, is_active, created_at) VALUES ('member', 'สมาชิก', 'สมาชิกทั่วไป', 'basic', 2, 1, :created_at)"), {'created_at': datetime.now()})
            db.session.commit()
            user_role = UserRole.query.filter_by(name='member').first()
            print(f"สร้าง user_role เรียบร้อยแล้ว (ID: {user_role.id if user_role else None})")
        
        # ถ้าไม่พบ approved_status ให้ใช้ default
        if not approved_status:
            print("ไม่พบ approved_status - กำลังสร้างใหม่")
            from sqlalchemy import text
            from datetime import datetime
            db.session.execute(text("INSERT INTO status (name, description, created_at) VALUES ('อนุมัติแล้ว', 'สถานะอนุมัติแล้ว', :created_at)"), {'created_at': datetime.now()})
            db.session.commit()
            approved_status = Status.query.filter_by(name='อนุมัติแล้ว').first()
            print(f"สร้าง approved_status เรียบร้อยแล้ว (ID: {approved_status.id if approved_status else None})")
        
        # ถ้าไม่พบ officer_role ให้ใช้ default
        if not officer_role:
            print("ไม่พบ officer_role - กำลังสร้างใหม่")
            from sqlalchemy import text
            from datetime import datetime
            db.session.execute(text("INSERT INTO user_role (name, display_name, description, permissions, level, is_active, created_at) VALUES ('officer', 'เจ้าหน้าที่', 'เจ้าหน้าที่ระบบ', 'all', 1, 1, :created_at)"), {'created_at': datetime.now()})
            db.session.commit()
            officer_role = UserRole.query.filter_by(name='officer').first()
            print(f"สร้าง officer_role เรียบร้อยแล้ว (ID: {officer_role.id if officer_role else None})")
        
        # สร้าง officer account หากไม่มี
        if approved_status and officer_role:
            existing_officer = User.query.filter_by(username='officer').first()
            if not existing_officer:
                print("ไม่พบ officer account - กำลังสร้างใหม่")
                from sqlalchemy import text
                from datetime import datetime
                db.session.execute(text("INSERT INTO user (username, email, password, full_name, phone, role_id, status_id, profile_image, living_environment, has_other_pets, created_at) VALUES ('officer', 'officer@example.com', 'officerpassword12345', 'เจ้าหน้าที่', '0123456789', :role_id, :status_id, '', '', 0, :created_at)"), {
                    'role_id': officer_role.id,
                    'status_id': approved_status.id,
                    'created_at': datetime.now()
                })
                db.session.commit()
                print("สร้าง officer account เรียบร้อยแล้ว")
            else:
                print("พบ officer account อยู่แล้ว")
        else:
            print("ไม่สามารถสร้าง officer account ได้")
        
        # สร้างผู้ใช้ใหม่
        try:
            # Hash password
            import hashlib
            hashed_password = hashlib.sha256(password.encode()).hexdigest()
            
            print("=== DEBUG: กำลังบันทึกข้อมูลด้วยวิธี SQL โดยตรง ===")
            
            # ใช้ SQL โดยตรงเพื่อหลีกเลี่ยงปัญหา foreign key constraints
            from sqlalchemy import text
            from datetime import datetime
            
            # หา ID ใหม่สำหรับ user
            max_id_result = db.session.execute(text('SELECT MAX(id) FROM user')).fetchone()
            new_id = (max_id_result[0] or 0) + 1
            
            insert_sql = text("""
                INSERT INTO user (id, username, email, password, full_name, phone, role_id, status_id, profile_image, living_environment, has_other_pets, created_at)
                VALUES (:id, :username, :email, :password, :full_name, :phone, :role_id, :status_id, :profile_image, :living_environment, :has_other_pets, :created_at)
            """)
            
            db.session.execute(insert_sql, {
                'id': new_id,
                'username': username,
                'email': email,
                'password': hashed_password,
                'full_name': full_name,
                'phone': phone,
                'role_id': user_role.id if user_role else 1,
                'status_id': pending_status.id if pending_status else 1,
                'profile_image': profile_image_filename,
                'living_environment': address,
                'has_other_pets': has_other_pets,
                'created_at': datetime.now()
            })
            db.session.commit()
            
            # ตรวจสอบว่าข้อมูลถูกบันทึกหรือไม่
            saved_user = User.query.filter_by(username=username).first()
            if saved_user:
                print(f"บันทึกข้อมูลสำเร็จ! User ID: {saved_user.id}")
                flash('สมัครสมาชิกสำเร็จ! กรุณารอเจ้าหน้าที่อนุมัติบัญชีของคุณก่อนจึงจะสามารถเข้าใช้งานระบบได้', 'success')
                return redirect(url_for('login'))
            else:
                print("ข้อมูลไม่ถูกบันทึก - กำลังลองใช้วิธีอื่น")
                # ลองใช้วิธีอื่นในการบันทึกข้อมูล
                try:
                    # ลบข้อมูลที่เสียหาย
                    from sqlalchemy import text
                    db.session.execute(text('DELETE FROM user WHERE id IS NULL OR username IS NULL'))
                    db.session.commit()
                    
                    # สร้างผู้ใช้ใหม่โดยใช้ SQL โดยตรง
                    hashed_password = hashlib.sha256(password.encode()).hexdigest()
                    insert_sql = text("""
                        INSERT INTO user (username, email, password, full_name, phone, role_id, status_id, profile_image, living_environment, has_other_pets, created_at)
                        VALUES (:username, :email, :password, :full_name, :phone, :role_id, :status_id, :profile_image, :living_environment, :has_other_pets, :created_at)
                    """)
                    
                    from datetime import datetime
                    db.session.execute(insert_sql, {
                        'username': username,
                        'email': email,
                        'password': hashed_password,
                        'full_name': full_name,
                        'phone': phone,
                        'role_id': user_role.id if user_role else 1,
                        'status_id': pending_status.id if pending_status else 1,
                        'profile_image': profile_image_filename,
                        'living_environment': address,
                        'has_other_pets': has_other_pets,
                        'created_at': datetime.now()
                    })
                    db.session.commit()
                    
                    # ตรวจสอบอีกครั้ง
                    saved_user = User.query.filter_by(username=username).first()
                    if saved_user:
                        print(f"บันทึกข้อมูลสำเร็จด้วยวิธี SQL! User ID: {saved_user.id}")
                        flash('สมัครสมาชิกสำเร็จ! กรุณารอเจ้าหน้าที่อนุมัติบัญชีของคุณก่อนจึงจะสามารถเข้าใช้งานระบบได้', 'success')
                        return redirect(url_for('login'))
                    else:
                        print("ข้อมูลยังไม่ถูกบันทึก")
                        flash('เกิดข้อผิดพลาดในการสมัครสมาชิก กรุณาลองใหม่อีกครั้ง', 'error')
                        return redirect(url_for('register'))
                        
                except Exception as e2:
                    print(f"เกิดข้อผิดพลาดในการบันทึกด้วยวิธี SQL: {e2}")
                    import traceback
                    traceback.print_exc()
                    db.session.rollback()
                    flash('เกิดข้อผิดพลาดในการสมัครสมาชิก กรุณาลองใหม่อีกครั้ง', 'error')
                    return redirect(url_for('register'))
                
        except Exception as e:
            print(f"เกิดข้อผิดพลาดในการบันทึก: {e}")
            import traceback
            traceback.print_exc()
            db.session.rollback()
            flash('เกิดข้อผิดพลาดในการสมัครสมาชิก กรุณาลองใหม่อีกครั้ง', 'error')
            return redirect(url_for('register'))
    
    return render_template('auth/register.html')



@app.route('/adoption_form', methods=['GET', 'POST'])
def adoption_form():
    dog_name = request.args.get('dog_name', '')
    # ใช้ eager loading เพื่อแก้ N+1 query problem
    dog = Dog.query.options(
        db.joinedload(Dog.breed),
        db.joinedload(Dog.color),
        db.joinedload(Dog.size),
        db.joinedload(Dog.status)
    ).filter_by(name=dog_name).first()
    
    # ดึงข้อมูลผู้ใช้ปัจจุบัน
    user_id = session.get('user_id')
    user = User.query.get(user_id)
    
    if request.method == 'POST':
        # ตรวจสอบว่าผู้ใช้เข้าสู่ระบบแล้วหรือไม่
        if not user:
            flash('กรุณาสมัครสมาชิกและเข้าสู่ระบบก่อนขอรับเลี้ยง', 'error')
            return redirect(url_for('adoption_form'))
        
        # รับข้อมูลจากฟอร์ม (เฉพาะข้อมูลที่ยังคงมีในฟอร์ม)
        dog_name_from_form = request.form.get('dog_name', '')
        reason = request.form.get('reason', '')
        date = request.form.get('date', '')
        delivery_method = request.form.get('delivery_method', '')
        experience_with_dogs = request.form.get('experience_with_dogs', '')
        
        # ใช้ชื่อหมาจากฟอร์มถ้ามี หรือใช้จาก URL parameters
        if dog_name_from_form:
            dog_name = dog_name_from_form
            dog = Dog.query.filter_by(name=dog_name).first()
        
        # จัดการไฟล์รูปภาพบ้าน
        house_photo_filename = None
        if 'house_photo' in request.files:
            file = request.files['house_photo']
            if file and file.filename:
                filename = secure_filename(file.filename)
                house_photo_filename = f"house_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], house_photo_filename))

        # ตรวจสอบว่ามีหมาในระบบหรือไม่
        if not dog:
            flash('ไม่พบข้อมูลหมา กรุณาเลือกหมาจากหน้าหมาจร', 'error')
            return redirect(url_for('dogs_list'))

        # หา status สำหรับ adoption
        pending_status = Status.query.filter_by(name='รอดำเนินการ-รับเลี้ยง').first()
        if not pending_status:
            pending_status = Status.query.filter_by(name='pending').first()
        if not pending_status:
            pending_status = Status.query.filter_by(name='รอดำเนินการ').first()

        # ใช้ข้อมูลจากข้อมูลสมาชิกอัตโนมัติ
        adoption = Adoption(
            user_id=session['user_id'],
            dog_id=dog.id if dog else None,
            application_date=datetime.now(),
            status_id=pending_status.id if pending_status else 1,
            reason=reason,
            fullname=user.full_name,  # ดึงจากข้อมูลสมาชิก
            phone=user.phone,  # ดึงจากข้อมูลสมาชิก
            email=user.email,  # ดึงจากข้อมูลสมาชิก
            address=user.living_environment,  # ดึงจากข้อมูลสมาชิก (ที่อยู่)
            house_photo=house_photo_filename,
            delivery_method=delivery_method,  # วิธีการรับหมาจร
            experience_with_dogs=experience_with_dogs,  # ประสบการณ์กับสุนัข
            preferred_adoption_date=datetime.strptime(date, '%Y-%m-%d').date() if date else None
        )
        db.session.add(adoption)
        db.session.commit()
        flash('ส่งคำขอรับเลี้ยงเรียบร้อยแล้ว กรุณารอเจ้าหน้าที่อนุมัติ', 'success')
        return render_template('dog_management/adoption_form.html', dog_name=dog_name, user=user)
    return render_template('dog_management/adoption_form.html', dog_name=dog_name, user=user)

@app.route('/my_adoptions')
@login_required
def my_adoptions():
    user_id = session.get('user_id')
    if not user_id:
        flash('กรุณาเข้าสู่ระบบก่อนดูประวัติการรับเลี้ยง', 'error')
        return redirect(url_for('login'))
    
    # ใช้ eager loading เพื่อแก้ N+1 query problem
    adoptions = Adoption.query.options(
        db.joinedload(Adoption.dog).joinedload(Dog.breed),
        db.joinedload(Adoption.dog).joinedload(Dog.color),
        db.joinedload(Adoption.dog).joinedload(Dog.size),
        db.joinedload(Adoption.dog),
        db.joinedload(Adoption.dog).joinedload(Dog.status),
        db.joinedload(Adoption.status),
        db.joinedload(Adoption.approved_by)
    ).filter_by(user_id=user_id).order_by(Adoption.id.desc()).all()
    
    # กรองข้อมูลที่เสียหายออก (None values)
    valid_adoptions = [adoption for adoption in adoptions if adoption is not None]
    
    return render_template('user_management/my_adoptions.html', requests=valid_adoptions)

# route my_donations ซ้ำ - ลบออกแล้ว

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user_id = session.get('user_id')
    user = User.query.get(user_id)
    
    if request.method == 'POST':
        # อัปเดตข้อมูลผู้ใช้
        user.full_name = request.form.get('full_name', user.full_name)
        user.email = request.form.get('email', user.email)
        user.phone = request.form.get('phone', user.phone)
        user.living_environment = request.form.get('address', user.living_environment)
        
        # ตรวจสอบรหัสผ่านใหม่
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        if current_password and new_password and confirm_password:
            # ตรวจสอบรหัสผ่านปัจจุบัน (รองรับทั้ง plain text และ hashed)
            import hashlib
            hashed_current_password = hashlib.sha256(current_password.encode()).hexdigest()
            
            # ตรวจสอบทั้ง plain text และ hashed password
            if user.password != current_password and user.password != hashed_current_password:
                flash('รหัสผ่านปัจจุบันไม่ถูกต้อง', 'error')
                return render_template('user_management/profile.html', user=user)
            
            # ตรวจสอบรหัสผ่านใหม่
            if new_password != confirm_password:
                flash('รหัสผ่านใหม่ไม่ตรงกัน', 'error')
                return render_template('user_management/profile.html', user=user)
            
            # ตรวจสอบความแข็งแกร่งของรหัสผ่าน
            is_strong, message = is_password_strong(new_password, user.role)
            if not is_strong:
                flash(message, 'error')
                return render_template('user_management/profile.html', user=user)
            
            # Hash new password
            import hashlib
            hashed_new_password = hashlib.sha256(new_password.encode()).hexdigest()
            user.password = hashed_new_password
            flash('อัปเดตรหัสผ่านเรียบร้อยแล้ว', 'success')
        
        # ตรวจสอบอีเมลซ้ำ
        existing_user = User.query.filter_by(email=user.email).first()
        if existing_user and existing_user.id != user.id:
            flash('อีเมลนี้มีผู้ใช้อื่นใช้แล้ว', 'error')
            return render_template('user_management/profile.html', user=user)
        
        db.session.commit()
        flash('อัปเดตข้อมูลโปรไฟล์เรียบร้อยแล้ว', 'success')
        return redirect(url_for('profile'))
    
    return render_template('user_management/profile.html', user=user)

@app.route('/delete_account', methods=['POST'])
@login_required
def delete_account():
    user_id = session.get('user_id')
    user = User.query.get(user_id)
    
    if user:
        # ตรวจสอบรหัสผ่านก่อนลบบัญชี (รองรับทั้ง plain text และ hashed)
        password = request.form.get('password')
        import hashlib
        hashed_password = hashlib.sha256(password.encode()).hexdigest()
        
        # ตรวจสอบทั้ง plain text และ hashed password
        if user.password != password and user.password != hashed_password:
            flash('รหัสผ่านไม่ถูกต้อง ไม่สามารถลบบัญชีได้', 'error')
            return redirect(url_for('profile'))
        
        # ลบข้อมูลที่เกี่ยวข้อง
        # ลบการบริจาค (โมเดลใหม่ไม่มี user_id)
        # Donation.query.filter_by(user_id=user_id).delete()
        # ลบการรับเลี้ยง
        Adoption.query.filter_by(user_id=user_id).delete()
        # ลบบัญชีผู้ใช้
        db.session.delete(user)
        db.session.commit()
        
        # ล้าง session
        session.clear()
        flash('ลบบัญชีเรียบร้อยแล้ว ขอบคุณที่ใช้บริการ', 'success')
        return redirect(url_for('home'))
    
    flash('ไม่พบบัญชีผู้ใช้', 'error')
    return redirect(url_for('profile'))

# เส้นทางสำหรับตรวจสอบข้อมูลสุนัข
@app.route('/check_dogs_status')
def check_dogs_status():
    """ตรวจสอบข้อมูลสุนัขในฐานข้อมูล"""
    print("=" * 80)
    print("ตรวจสอบข้อมูลสุนัขในฐานข้อมูล")
    print("=" * 80)
    
    # ดึงหมาทั้งหมด
    all_dogs = Dog.query.all()
    print(f"จำนวนหมาทั้งหมดในฐานข้อมูล: {len(all_dogs)} ตัว")
    
    # แสดงข้อมูลหมาทั้งหมด
    for i, dog in enumerate(all_dogs, 1):
        status_name = dog.status.name if dog.status else "ไม่ระบุ"
        breed_name = dog.breed.name if dog.breed else "ไม่ระบุ"
        color_name = dog.color.name if dog.color else "ไม่ระบุ"
        print(f"   {i}. {dog.name} - สถานะ: {status_name}, เพศ: {dog.gender}, อายุ: {dog.age}, พันธุ์: {breed_name}, สี: {color_name}")
    
    print("\n" + "=" * 80)
    print("ตรวจสอบสถานะทั้งหมด")
    print("=" * 80)
    
    # ตรวจสอบสถานะทั้งหมดที่มี
    all_statuses = Status.query.all()
    print(f"สถานะหมาทั้งหมด: {[s.name for s in all_statuses]}")
    
    # ตรวจสอบจำนวนหมาตามสถานะ
    for status in all_statuses:
        count = Dog.query.filter_by(status_id=status.id).count()
        print(f"{status.name}: {count} ตัว")
    
    print("\n" + "=" * 80)
    print("ค้นหาหมาที่รอรับเลี้ยง")
    print("=" * 80)
    
    # ดึงหมาทั้งหมดที่รอรับเลี้ยงพร้อม eager loading
    available_dogs = Dog.query.options(
        db.joinedload(Dog.breed),
        db.joinedload(Dog.color),
        db.joinedload(Dog.size),
        db.joinedload(Dog.status)
    ).join(Status, Dog.status_id == Status.id).filter(
        Status.name=='รอรับเลี้ยง'
    ).all()
    
    print(f"🔍 พบหมาที่รอรับเลี้ยง: {len(available_dogs)} ตัว")
    
    # แสดงรายละเอียดหมาที่รอรับเลี้ยง
    for i, dog in enumerate(available_dogs, 1):
        breed_name = dog.breed.name if dog.breed else "ไม่ระบุ"
        color_name = dog.color.name if dog.color else "ไม่ระบุ"
        print(f"   {i}. {dog.name} - เพศ: {dog.gender}, อายุ: {dog.age}, พันธุ์: {breed_name}, สี: {color_name}")
    
    print("=" * 80)
    
    return f"ตรวจสอบข้อมูลสุนัขเสร็จสิ้น - ดูผลลัพธ์ใน Terminal/Console"

# เส้นทางสำหรับการค้นหาหมาจร (แทนที่ dog_request_form)
@app.route('/dog_search', methods=['GET', 'POST'])
def dog_search():
    """ระบบค้นหาหมาจรแบบใหม่ - ใช้ระบบกรองที่มีอยู่แล้ว"""
    colors = Color.query.all()
    breeds = Breed.query.all()
    sizes = Size.query.all()
    
    # ดึงข้อมูลผู้ใช้ปัจจุบัน
    user_id = session.get('user_id')
    user = User.query.get(user_id) if user_id else None
    
    if request.method == 'POST':
        # รับพารามิเตอร์การค้นหา
        breed_name = request.form.get('breed', '')
        gender_name = request.form.get('gender', '')
        age = request.form.get('age', '')
        color = request.form.get('color', '')
        size = request.form.get('size', '')
        personality = request.form.get('personality', '')
        temperament = request.form.get('temperament', '')
        
        # ใช้ระบบกรองที่มีอยู่แล้ว - เงื่อนไขการแมชต้องตรงกันทุกข้อ
        filtered_dogs = Dog.query.options(
            db.joinedload(Dog.breed),
            db.joinedload(Dog.color),
            db.joinedload(Dog.size),
            db.joinedload(Dog.status)
        )
        
        # กรองเริ่มต้นให้แสดงเฉพาะหมาที่รอรับเลี้ยง
        waiting_status = Status.query.filter_by(name='รอรับเลี้ยง').first()
        if waiting_status:
            filtered_dogs = filtered_dogs.filter_by(status_id=waiting_status.id)
        
        # ระบบแมชแบบยืดหยุ่น - ต้องตรงกับเงื่อนไขที่เลือกอย่างน้อย 4 ข้อ
        # หากเลือกเงื่อนไขใดเงื่อนไขหนึ่ง ต้องตรงกับเงื่อนไขนั้นอย่างน้อย 4 ข้อ
        
        # นับจำนวนเงื่อนไขที่เลือก
        selected_conditions = 0
        if breed_name and breed_name != 'ทั้งหมด':
            selected_conditions += 1
        if gender_name and gender_name != 'ทั้งหมด':
            selected_conditions += 1
        if color and color != 'ทั้งหมด':
            selected_conditions += 1
        if size and size != 'ทั้งหมด':
            selected_conditions += 1
        if personality and personality != 'ทั้งหมด':
            selected_conditions += 1
        if temperament and temperament != 'ทั้งหมด':
            selected_conditions += 1
        if age:
            selected_conditions += 1
        
        # หากเลือกเงื่อนไขน้อยกว่า 4 ข้อ ให้ใช้ระบบกรองแบบเข้มงวด
        if selected_conditions < 4:
            # Filter by breed name - ต้องตรงกับพันธุ์ที่เลือก
            if breed_name and breed_name != 'ทั้งหมด':
                breed_obj = Breed.query.filter_by(name=breed_name).first()
                if breed_obj:
                    filtered_dogs = filtered_dogs.filter_by(breed_id=breed_obj.id)
            
            # Filter by gender name - ต้องตรงกับเพศที่เลือก
            if gender_name and gender_name != 'ทั้งหมด':
                if gender_name == 'ผู้':
                    filtered_dogs = filtered_dogs.filter_by(gender='ผู้')
                elif gender_name == 'เมีย':
                    filtered_dogs = filtered_dogs.filter_by(gender='เมีย')
            
            # Filter by color - ต้องตรงกับสีที่เลือก
            if color and color != 'ทั้งหมด':
                color_obj = Color.query.filter_by(name=color).first()
                if color_obj:
                    filtered_dogs = filtered_dogs.filter_by(color_id=color_obj.id)
            
            # Filter by size - ต้องตรงกับขนาดที่เลือก
            if size and size != 'ทั้งหมด':
                size_obj = Size.query.filter_by(name=size).first()
                if size_obj:
                    filtered_dogs = filtered_dogs.filter_by(size_id=size_obj.id)
            
            # Filter by personality - ต้องตรงกับบุคลิกที่เลือก
            if personality and personality != 'ทั้งหมด':
                filtered_dogs = filtered_dogs.filter(Dog.personality.contains(personality))
            
            # Filter by temperament - ต้องตรงกับอารมณ์ที่เลือก
            if temperament and temperament != 'ทั้งหมด':
                filtered_dogs = filtered_dogs.filter(Dog.temperament.contains(temperament))
            
            # Filter by age (text input) - ต้องตรงกับอายุที่เลือก
            if age:
                # Handle different age formats: "2", "3-5", "มากกว่า 7", etc.
                if age.isdigit():
                    # Exact age - อายุตรงกันพอดี
                    filtered_dogs = filtered_dogs.filter(Dog.age == int(age))
                elif '-' in age:
                    # Age range like "3-5" - อายุอยู่ในช่วงที่กำหนด
                    try:
                        min_age, max_age = map(int, age.split('-'))
                        filtered_dogs = filtered_dogs.filter(Dog.age >= min_age, Dog.age <= max_age)
                    except ValueError:
                        pass
                elif 'มากกว่า' in age or 'มากกว่า' in age:
                    # Age greater than - อายุมากกว่าที่กำหนด
                    try:
                        min_age = int(''.join(filter(str.isdigit, age)))
                        filtered_dogs = filtered_dogs.filter(Dog.age > min_age)
                    except ValueError:
                        pass
                elif 'น้อยกว่า' in age or 'น้อยกว่า' in age:
                    # Age less than - อายุน้อยกว่าที่กำหนด
                    try:
                        max_age = int(''.join(filter(str.isdigit, age)))
                        filtered_dogs = filtered_dogs.filter(Dog.age < max_age)
                    except ValueError:
                        pass
        else:
            # หากเลือกเงื่อนไข 4 ข้อหรือมากกว่า ให้ใช้ระบบแมชแบบยืดหยุ่น
            # ดึงหมาจรทั้งหมดที่รอรับเลี้ยง
            all_dogs = filtered_dogs.all()
            matched_dogs = []
            
            for dog in all_dogs:
                match_score = 0
                
                # ตรวจสอบพันธุ์
                if breed_name and breed_name != 'ทั้งหมด':
                    if dog.breed and dog.breed.name == breed_name:
                        match_score += 1
                
                # ตรวจสอบเพศ
                if gender_name and gender_name != 'ทั้งหมด':
                    if dog.gender == gender_name:
                        match_score += 1
                
                # ตรวจสอบสี
                if color and color != 'ทั้งหมด':
                    if dog.color and dog.color.name == color:
                        match_score += 1
                
                # ตรวจสอบขนาด
                if size and size != 'ทั้งหมด':
                    if dog.size and dog.size.name == size:
                        match_score += 1
                
                # ตรวจสอบบุคลิก
                if personality and personality != 'ทั้งหมด':
                    if dog.personality and personality in dog.personality:
                        match_score += 1
                
                # ตรวจสอบอารมณ์
                if temperament and temperament != 'ทั้งหมด':
                    if dog.temperament and temperament in dog.temperament:
                        match_score += 1
                
                # ตรวจสอบอายุ
                if age:
                    age_match = False
                    if age.isdigit():
                        if dog.age == int(age):
                            age_match = True
                    elif '-' in age:
                        try:
                            min_age, max_age = map(int, age.split('-'))
                            if min_age <= dog.age <= max_age:
                                age_match = True
                        except ValueError:
                            pass
                    elif 'มากกว่า' in age:
                        try:
                            min_age = int(''.join(filter(str.isdigit, age)))
                            if dog.age > min_age:
                                age_match = True
                        except ValueError:
                            pass
                    elif 'น้อยกว่า' in age:
                        try:
                            max_age = int(''.join(filter(str.isdigit, age)))
                            if dog.age < max_age:
                                age_match = True
                        except ValueError:
                            pass
                    
                    if age_match:
                        match_score += 1
                
                # หากตรงกับเงื่อนไขอย่างน้อย 4 ข้อ ให้เพิ่มเข้าไปในรายการ
                if match_score >= 4:
                    matched_dogs.append(dog)
            
            # ใช้รายการหมาจรที่แมชได้
            filtered_dogs = matched_dogs
        
        # เรียงลำดับตามชื่อ - ผลลัพธ์ที่ตรงกับเงื่อนไข
        if selected_conditions < 4:
            # ระบบกรองแบบเข้มงวด - เรียงลำดับตามชื่อ
            filtered_dogs = filtered_dogs.order_by(Dog.name.asc()).all()
        else:
            # ระบบแมชแบบยืดหยุ่น - เรียงลำดับตามชื่อ
            filtered_dogs = sorted(filtered_dogs, key=lambda x: x.name)
        
        # ส่งผลลัพธ์ที่ตรงกับเงื่อนไขไปยัง template
        # ระบบแมชแบบยืดหยุ่น: ต้องตรงกับเงื่อนไขที่เลือกอย่างน้อย 4 ข้อ
        return render_template('dog_management/dog_search.html', 
                             colors=colors, 
                             breeds=breeds, 
                             sizes=sizes, 
                             user=user,
                             dogs=filtered_dogs,
                             search_params={
                                 'breed': breed_name,
                                 'gender': gender_name,
                                 'age': age,
                                 'color': color,
                                 'size': size,
                                 'personality': personality,
                                 'temperament': temperament
                             })
    
    # แสดงหน้า dog_search สำหรับ GET request
    # ระบบแมชแบบยืดหยุ่น: ต้องตรงกับเงื่อนไขที่เลือกอย่างน้อย 4 ข้อ (Flexible Matching)
    return render_template('dog_management/dog_search.html', 
                         colors=colors, 
                         breeds=breeds, 
                         sizes=sizes, 
                         user=user)

# ระบบแมชใหม่ - ใช้ระบบค้นหาและกรองที่มีอยู่แล้ว
# เงื่อนไขการแมช: ต้องตรงกับเงื่อนไขที่เลือกอย่างน้อย 4 ข้อ (Flexible Matching)
# หากเลือกเงื่อนไขน้อยกว่า 4 ข้อ: ใช้ระบบกรองแบบเข้มงวด (ต้องตรงทั้งหมด)
# หากเลือกเงื่อนไข 4 ข้อหรือมากกว่า: ใช้ระบบแมชแบบยืดหยุ่น (ต้องตรงอย่างน้อย 4 ข้อ)
# ตัวอย่าง: หากเลือก 7 เงื่อนไข แต่ตรงกับ 4 เงื่อนไข ก็จะแมชได้

# เส้นทางสำหรับรายงานพบหมาจร
@app.route('/dog_found_report', methods=['GET', 'POST'])
def dog_found_report():
    if request.method == 'POST':
        reporter_name = request.form.get('reporter_name')
        reporter_phone = request.form.get('reporter_phone')
        reporter_email = request.form.get('reporter_email')
        found_location = request.form.get('found_location')
        found_date_str = request.form.get('found_date')
        dog_description = request.form.get('dog_description')
        dog_size = request.form.get('dog_size')
        dog_color = request.form.get('dog_color')
        dog_condition = request.form.get('dog_condition')
        additional_info = request.form.get('additional_info')
        
        # แปลงวันที่
        found_date = None
        if found_date_str:
            try:
                found_date = datetime.strptime(found_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('รูปแบบวันที่ไม่ถูกต้อง', 'error')
                return redirect(url_for('home'))
        
        # จัดการไฟล์รูปภาพ
        image_file = request.files.get('image')
        filename = ''
        if image_file and image_file.filename != '':
            allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
            if '.' in image_file.filename and \
               image_file.filename.rsplit('.', 1)[1].lower() in allowed_extensions:
                # ตรวจสอบขนาดไฟล์ (5MB)
                image_file.seek(0, 2)  # ไปที่ท้ายไฟล์
                file_size = image_file.tell()
                image_file.seek(0)  # กลับไปที่ต้นไฟล์
                
                if file_size > 5 * 1024 * 1024:  # 5MB
                    flash('ไฟล์รูปภาพใหญ่เกินไป กรุณาใช้ไฟล์ขนาดไม่เกิน 5MB', 'error')
                    return redirect(url_for('home'))
                
                filename = secure_filename(image_file.filename)
                image_file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            else:
                flash('ไฟล์รูปภาพไม่ถูกต้อง กรุณาใช้ไฟล์ .png, .jpg, .jpeg, หรือ .gif', 'error')
                return redirect(url_for('home'))
        
        # หา status สำหรับรายงาน - เริ่มต้นด้วย "รอดำเนินการ-รายงาน"
        pending_status = Status.query.filter_by(name='รอดำเนินการ').first()
        if not pending_status:
            # ถ้าไม่พบสถานะ "รอดำเนินการ" ให้ใช้สถานะแรกที่มี
            pending_status = Status.query.first()
            if not pending_status:
                # ถ้าไม่มีสถานะใดๆ เลย ให้ใช้ ID = 10 (รอดำเนินการ)
                pending_status = type('obj', (object,), {'id': 10})
        
        # สร้างรายงานใหม่
        dog_found_report = DogFoundReport(
            reporter_name=reporter_name,
            reporter_phone=reporter_phone,
            reporter_email=reporter_email,
            found_location=found_location,
            found_date=found_date,
            dog_description=dog_description,
            dog_size=dog_size,
            dog_color=dog_color,
            dog_condition=dog_condition,
            additional_info=additional_info,
            image=filename,
            status_id=pending_status.id if pending_status else 1
        )
        
        db.session.add(dog_found_report)
        db.session.commit()
        
        flash('ส่งรายงานพบหมาจรเรียบร้อยแล้ว ขอบคุณที่ช่วยเหลือหมาจร', 'success')
        return redirect(url_for('home'))
    
    return render_template('dog_management/dog_found_report.html')

# เส้นทางสำหรับคำขอหมาจรถูกลบออกแล้ว - ใช้ระบบค้นหาและกรองแทน

# ฟังก์ชันที่เกี่ยวข้องกับ DogRequest ถูกลบออกแล้ว - ใช้ระบบค้นหาและกรองแทน

# เส้นทางสำหรับจัดการรายงานพบหมาจร
@app.route('/dashboard/dog_found_reports')
@officer_required
def dog_found_reports():
    # เริ่มต้น query พร้อม eager loading
    query = DogFoundReport.query.options(
        db.joinedload(DogFoundReport.status),
        db.joinedload(DogFoundReport.received_by)
    )
    
    # เรียงลำดับตามวันที่ล่าสุด
    query = query.order_by(DogFoundReport.created_at.desc())
    
    # ดึงข้อมูลทั้งหมด (ไม่ใช้ pagination)
    reports = query.all()
    
    return render_template('dog_management/dog_found_reports.html', 
                         reports=reports)

@app.route('/dashboard/dog_found_report_details/<int:report_id>')
@officer_required
def dog_found_report_details(report_id):
    dog_found_report = DogFoundReport.query.get_or_404(report_id)
    return render_template('dog_management/dog_found_report_details.html', report=dog_found_report)

@app.route('/dashboard/update_dog_found_status/<int:report_id>', methods=['POST'])
@officer_required
def update_dog_found_status(report_id):
    dog_found_report = DogFoundReport.query.get_or_404(report_id)
    new_status = request.form.get('status')
    admin_notes = request.form.get('admin_notes', '')
    
    if new_status in ['รอดำเนินการ', 'อนุมัติแล้ว', 'ปฏิเสธแล้ว', 'เสร็จสิ้น', 'กำลังช่วยเหลือ', 'ช่วยสำเร็จ', 'รับแล้ว']:
        # หา Status object ที่ตรงกับชื่อสถานะ
        if new_status == 'รอดำเนินการ':
            status_obj = Status.query.filter_by(name='รอดำเนินการ').first()
        elif new_status == 'อนุมัติแล้ว':
            status_obj = Status.query.filter_by(name='อนุมัติแล้ว').first()
        elif new_status == 'ปฏิเสธแล้ว':
            status_obj = Status.query.filter_by(name='ปฏิเสธแล้ว').first()
        elif new_status == 'เสร็จสิ้น':
            status_obj = Status.query.filter_by(name='เสร็จสิ้น').first()
            if not status_obj:
                # สร้างสถานะใหม่ถ้าไม่มี
                status_obj = Status(name='เสร็จสิ้น')
                db.session.add(status_obj)
                db.session.flush()
        elif new_status == 'รับแล้ว':
            status_obj = Status.query.filter_by(name='รับแล้ว').first()
            if not status_obj:
                # สร้างสถานะใหม่ถ้าไม่มี
                status_obj = Status(name='รับแล้ว')
                db.session.add(status_obj)
                db.session.flush()
        elif new_status == 'กำลังช่วยเหลือ':
            status_obj = Status.query.filter_by(name='กำลังช่วยเหลือ').first()
            if not status_obj:
                # สร้างสถานะใหม่ถ้าไม่มี
                status_obj = Status(name='กำลังช่วยเหลือ')
                db.session.add(status_obj)
                db.session.flush()
        elif new_status == 'ช่วยสำเร็จ':
            status_obj = Status.query.filter_by(name='ช่วยสำเร็จ').first()
            if not status_obj:
                # สร้างสถานะใหม่ถ้าไม่มี
                status_obj = Status(name='ช่วยสำเร็จ')
                db.session.add(status_obj)
                db.session.flush()
        
        if status_obj:
            dog_found_report.status_id = status_obj.id
            if admin_notes:
                dog_found_report.additional_info = admin_notes
            
            # บันทึกข้อมูลผู้รับเมื่อสถานะเป็น "รับแล้ว"
            if new_status == 'รับแล้ว':
                dog_found_report.received_by_id = session.get('user_id')
                dog_found_report.received_date = datetime.now()
            
            db.session.commit()
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'error': 'Status not found'})
    else:
        return jsonify({'success': False, 'error': 'Invalid status'})

@app.route('/dashboard/dog_found_reports/<int:report_id>/receive', methods=['POST'])
@officer_required
def receive_dog_found_report(report_id):
    try:
        dog_found_report = DogFoundReport.query.get_or_404(report_id)
        
        # อัปเดตสถานะเป็น "รับแล้ว"
        received_status = Status.query.filter_by(name='รับแล้ว').first()
        if received_status:
            dog_found_report.status_id = received_status.id
        else:
            # สร้างสถานะใหม่ถ้าไม่มี
            received_status = Status(name='รับแล้ว')
            db.session.add(received_status)
            db.session.flush()
            dog_found_report.status_id = received_status.id
        
        # บันทึกข้อมูลการรับ
        dog_found_report.received_by_id = session.get('user_id')
        dog_found_report.updated_at = datetime.now()
        
        db.session.commit()
        
        # ส่งการแจ้งเตือนให้ผู้แจ้ง
        print("[ลบระบบอีเมล]")
        
        return jsonify({'success': True, 'message': 'รับรายงานเรียบร้อยแล้ว'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'เกิดข้อผิดพลาด: {str(e)}'})

@app.route('/dashboard/dog_found_reports/<int:report_id>/complete', methods=['POST'])
@officer_required
def complete_dog_found_report(report_id):
    try:
        dog_found_report = DogFoundReport.query.get_or_404(report_id)
        data = request.get_json()
        notes = data.get('notes', '')
        
        # อัปเดตสถานะเป็น "เสร็จสิ้น"
        completed_status = Status.query.filter_by(name='เสร็จสิ้น').first()
        if completed_status:
            dog_found_report.status_id = completed_status.id
        else:
            # สร้างสถานะใหม่ถ้าไม่มี
            completed_status = Status(name='เสร็จสิ้น')
            db.session.add(completed_status)
            db.session.flush()
            dog_found_report.status_id = completed_status.id
        
        # บันทึกหมายเหตุ
        if notes:
            dog_found_report.notes = notes
        
        db.session.commit()
        
        # ส่งการแจ้งเตือนให้ผู้แจ้ง
        print("[ลบระบบอีเมล]")
        
        return jsonify({'success': True, 'message': 'เสร็จสิ้นรายงานเรียบร้อยแล้ว'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'เกิดข้อผิดพลาด: {str(e)}'})

@app.route('/dashboard/delete_dog_found_report/<int:report_id>', methods=['DELETE'])
@officer_required
def delete_dog_found_report(report_id):
    dog_found_report = DogFoundReport.query.get_or_404(report_id)
    db.session.delete(dog_found_report)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/dashboard/dog_found_reports/<int:report_id>/approve', methods=['POST'])
@officer_required
def approve_dog_found_rescue(report_id):
    """อนุมัติการช่วยเหลือหมาจร"""
    try:
        dog_found_report = DogFoundReport.query.get_or_404(report_id)
        
        # อัปเดตสถานะเป็น "อนุมัติแล้ว"
        approved_status = Status.query.filter_by(name='อนุมัติแล้ว').first()
        if approved_status:
            dog_found_report.status_id = approved_status.id
        else:
            # สร้างสถานะใหม่ถ้าไม่มี
            approved_status = Status(name='อนุมัติแล้ว')
            db.session.add(approved_status)
            db.session.flush()
            dog_found_report.status_id = approved_status.id
        
        # บันทึกข้อมูลการอนุมัติ
        dog_found_report.approved_date = datetime.now()
        dog_found_report.approved_by_id = session.get('user_id')
        
        db.session.commit()
        
        # ส่งการแจ้งเตือนให้ผู้แจ้ง
        print("[ลบระบบอีเมล]")
        
        return jsonify({'success': True, 'message': 'อนุมัติการช่วยเหลือเรียบร้อยแล้ว'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'เกิดข้อผิดพลาด: {str(e)}'})

@app.route('/dashboard/dog_found_reports/<int:report_id>/reject', methods=['POST'])
@officer_required
def reject_dog_found_rescue(report_id):
    """ปฏิเสธการช่วยเหลือหมาจร"""
    try:
        dog_found_report = DogFoundReport.query.get_or_404(report_id)
        data = request.get_json()
        reason = data.get('reason', '')
        
        # อัปเดตสถานะเป็น "ปฏิเสธแล้ว"
        rejected_status = Status.query.filter_by(name='ปฏิเสธแล้ว').first()
        if rejected_status:
            dog_found_report.status_id = rejected_status.id
        else:
            # สร้างสถานะใหม่ถ้าไม่มี
            rejected_status = Status(name='ปฏิเสธแล้ว')
            db.session.add(rejected_status)
            db.session.flush()
            dog_found_report.status_id = rejected_status.id
        
        # บันทึกเหตุผลการปฏิเสธ
        if reason:
            dog_found_report.notes = f"ปฏิเสธ: {reason}"
        
        db.session.commit()
        
        # ส่งการแจ้งเตือนให้ผู้แจ้ง
        print("[ลบระบบอีเมล]")
        
        return jsonify({'success': True, 'message': 'ปฏิเสธการช่วยเหลือเรียบร้อยแล้ว'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'เกิดข้อผิดพลาด: {str(e)}'})

@app.route('/dashboard/dog_found_reports/<int:report_id>/start_rescue', methods=['POST'])
@officer_required
def start_dog_found_rescue(report_id):
    """เริ่มการช่วยเหลือหมาจร"""
    try:
        dog_found_report = DogFoundReport.query.get_or_404(report_id)
        
        # อัปเดตสถานะเป็น "กำลังช่วยเหลือ"
        rescuing_status = Status.query.filter_by(name='กำลังช่วยเหลือ').first()
        if rescuing_status:
            dog_found_report.status_id = rescuing_status.id
        else:
            # สร้างสถานะใหม่ถ้าไม่มี
            rescuing_status = Status(name='กำลังช่วยเหลือ')
            db.session.add(rescuing_status)
            db.session.flush()
            dog_found_report.status_id = rescuing_status.id
        
        # บันทึกข้อมูลการเริ่มช่วยเหลือ
        dog_found_report.rescue_start_date = datetime.now()
        dog_found_report.rescue_started_by_id = session.get('user_id')
        
        db.session.commit()
        
        # ส่งการแจ้งเตือนให้ผู้แจ้ง
        print("[ลบระบบอีเมล]")
        
        return jsonify({'success': True, 'message': 'เริ่มการช่วยเหลือเรียบร้อยแล้ว'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'เกิดข้อผิดพลาด: {str(e)}'})

@app.route('/dashboard/dog_found_reports/<int:report_id>/complete_rescue', methods=['POST'])
@officer_required
def complete_dog_found_rescue(report_id):
    """บันทึกการช่วยเหลือสำเร็จ"""
    try:
        dog_found_report = DogFoundReport.query.get_or_404(report_id)
        data = request.get_json()
        notes = data.get('notes', '')
        
        # อัปเดตสถานะเป็น "ช่วยเหลือสำเร็จ"
        completed_status = Status.query.filter_by(name='ช่วยเหลือสำเร็จ', category='report_status').first()
        if completed_status:
            dog_found_report.status_id = completed_status.id
        else:
            # สร้างสถานะใหม่ถ้าไม่มี
            completed_status = Status(name='ช่วยเหลือสำเร็จ', category='report_status')
            db.session.add(completed_status)
            db.session.flush()
            dog_found_report.status_id = completed_status.id
        
        # บันทึกข้อมูลการช่วยเหลือสำเร็จ
        dog_found_report.rescue_completed_date = datetime.now()
        dog_found_report.rescue_completed_by_id = session.get('user_id')
        
        # บันทึกหมายเหตุ
        if notes:
            dog_found_report.rescue_notes = notes
        
        db.session.commit()
        
        # ส่งการแจ้งเตือนให้ผู้แจ้ง
        print("[ลบระบบอีเมล]")
        
        return jsonify({'success': True, 'message': 'บันทึกการช่วยเหลือสำเร็จเรียบร้อยแล้ว'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'เกิดข้อผิดพลาด: {str(e)}'})

@app.route('/dashboard/dog_found_reports/<int:report_id>/failed_rescue', methods=['POST'])
@officer_required
def failed_dog_found_rescue(report_id):
    """บันทึกการช่วยเหลือไม่สำเร็จ"""
    try:
        dog_found_report = DogFoundReport.query.get_or_404(report_id)
        data = request.get_json()
        failure_reason = data.get('failure_reason', '')
        
        # อัปเดตสถานะเป็น "ช่วยเหลือไม่สำเร็จ"
        failed_status = Status.query.filter_by(name='ช่วยเหลือไม่สำเร็จ', category='report_status').first()
        if failed_status:
            dog_found_report.status_id = failed_status.id
        else:
            # สร้างสถานะใหม่ถ้าไม่มี
            failed_status = Status(name='ช่วยเหลือไม่สำเร็จ', category='report_status')
            db.session.add(failed_status)
            db.session.flush()
            dog_found_report.status_id = failed_status.id
        
        # บันทึกข้อมูลการช่วยเหลือไม่สำเร็จ
        dog_found_report.rescue_failed_date = datetime.now()
        dog_found_report.rescue_failed_by_id = session.get('user_id')
        
        # บันทึกเหตุผลที่ช่วยเหลือไม่สำเร็จ
        if failure_reason:
            dog_found_report.rescue_failure_reason = failure_reason
        
        db.session.commit()
        
        # ส่งการแจ้งเตือนให้ผู้แจ้ง
        print("[ลบระบบอีเมล]")
        
        return jsonify({'success': True, 'message': 'บันทึกการช่วยเหลือไม่สำเร็จเรียบร้อยแล้ว'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'เกิดข้อผิดพลาด: {str(e)}'})

@app.route('/dashboard/dog_found_reports/<int:report_id>/reconsider', methods=['POST'])
@officer_required
def reconsider_dog_found_rescue(report_id):
    """พิจารณาการช่วยเหลือใหม่"""
    try:
        dog_found_report = DogFoundReport.query.get_or_404(report_id)
        
        # อัปเดตสถานะกลับเป็น "รอดำเนินการ-รายงาน"
        pending_status = Status.query.filter_by(name='รอดำเนินการ-รายงาน', category='report_status').first()
        if pending_status:
            dog_found_report.status_id = pending_status.id
        else:
            # ถ้าไม่พบสถานะ "รอดำเนินการ-รายงาน" ให้ใช้สถานะแรกที่มีใน report_status
            pending_status = Status.query.filter_by(category='report_status').first()
            if pending_status:
                dog_found_report.status_id = pending_status.id
            else:
                # ถ้าไม่มีสถานะใดๆ เลย ให้ใช้ ID = 1
                dog_found_report.status_id = 1
        
        # ล้างข้อมูลการปฏิเสธ
        dog_found_report.notes = None
        
        db.session.commit()
        
        # ส่งการแจ้งเตือนให้ผู้แจ้ง
        print(" [ลบระบบอีเมล]")
        
        return jsonify({'success': True, 'message': 'เปลี่ยนสถานะเป็นรอดำเนินการเรียบร้อยแล้ว'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'เกิดข้อผิดพลาด: {str(e)}'})

@app.route('/dashboard/dog_found_reports/<int:report_id>/reopen', methods=['POST'])
@officer_required
def reopen_dog_found_report(report_id):
    """เปิดรายงานใหม่"""
    try:
        dog_found_report = DogFoundReport.query.get_or_404(report_id)
        
        # อัปเดตสถานะกลับเป็น "รอดำเนินการ-รายงาน"
        pending_status = Status.query.filter_by(name='รอดำเนินการ-รายงาน', category='report_status').first()
        if pending_status:
            dog_found_report.status_id = pending_status.id
        else:
            # ถ้าไม่พบสถานะ "รอดำเนินการ-รายงาน" ให้ใช้สถานะแรกที่มีใน report_status
            pending_status = Status.query.filter_by(category='report_status').first()
            if pending_status:
                dog_found_report.status_id = pending_status.id
            else:
                # ถ้าไม่มีสถานะใดๆ เลย ให้ใช้ ID = 1
                dog_found_report.status_id = 1
        
        # ล้างข้อมูลการเสร็จสิ้น
        dog_found_report.notes = None
        
        db.session.commit()
        
        # ส่งการแจ้งเตือนให้ผู้แจ้ง
        print("[ลบระบบอีเมล]")
        
        return jsonify({'success': True, 'message': 'เปิดรายงานใหม่เรียบร้อยแล้ว'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'เกิดข้อผิดพลาด: {str(e)}'})
    
# Auto-matching route
# เส้นทาง test_auto_match ถูกลบออกแล้ว - ใช้ระบบค้นหาและกรองแทน

# ฟังก์ชันแมชคำขอหมาอัตโนมัติ
# ฟังก์ชัน auto_match_dog_requests และ is_perfect_match ถูกลบออกแล้ว - ใช้ระบบค้นหาและกรองแทน

def get_dog_size_category(dog):
    """กำหนดขนาดหมาตามอายุและพันธุ์"""
    print(f"คำนวณขนาด: {dog.name} (อายุ: {dog.age}, พันธุ์: {dog.breed.name if dog.breed else 'ไม่ระบุ'})")
    
    # ใช้อายุและพันธุ์เป็นตัวประมาณขนาด
    if dog.age:
        try:
            age = int(dog.age)
            if age <= 1:
                print(f"ขนาดตามอายุ: small (อายุ <= 1)")
                return 'small'  # ลูกหมา
        except (ValueError, TypeError):
            print(f"ไม่สามารถแปลงอายุเป็นตัวเลขได้: {dog.age}")
            pass
    
    # กำหนดขนาดตามพันธุ์
    if dog.breed:
        breed_name = dog.breed.name.lower()
        print(f"ตรวจสอบพันธุ์: {breed_name}")
        if any(breed in breed_name for breed in ['ชิสุ', 'ปอม', 'ยอร์ค']):
            print(f"ขนาดตามพันธุ์: small")
            return 'small'
        elif any(breed in breed_name for breed in ['ลาบราดอร์', 'โกลเด้น', 'พันธุ์ไทย']):
            print(f"ขนาดตามพันธุ์: medium")
            return 'medium'
        elif any(breed in breed_name for breed in ['เซนต์เบอร์นาร์ด', 'เกรทเดน']):
            print(f"ขนาดตามพันธุ์: large")
            return 'large'
        else:
            print(f"พันธุ์ไม่ตรงกับเงื่อนไข: {breed_name}")
    else:
        print(f"ไม่มีข้อมูลพันธุ์")
    
    # ค่าเริ่มต้นถ้าไม่มีข้อมูลพันธุ์หรือไม่ตรงกับเงื่อนไข
    print(f"ขนาดเริ่มต้น: medium")
    return 'medium'

def get_dog_age_category(dog):
    """กำหนดหมวดหมู่อายุ"""
    print(f"คำนวณอายุ: {dog.name} (อายุ: {dog.age})")
    
    if not dog.age:
        print(f"ไม่มีข้อมูลอายุ: adult")
        return 'adult'
    
    try:
        # ลองแปลงเป็น int ก่อน
        age = int(dog.age)
        print(f"อายุเป็นตัวเลข: {age}")
    except (ValueError, TypeError):
        # ถ้าแปลงไม่ได้ (เช่น '1-2') ให้ลองแยกตัวเลขออกมา
        print(f"อายุไม่ใช่ตัวเลข: {dog.age}")
        try:
            # ลบตัวอักษรที่ไม่ใช่ตัวเลขและเครื่องหมาย -
            import re
            numbers = re.findall(r'\d+', str(dog.age))
            if numbers:
                # ใช้ตัวเลขแรก
                age = int(numbers[0])
                print(f"แยกตัวเลขได้: {age}")
            else:
                print(f"ไม่สามารถแยกตัวเลขได้: adult")
                return 'adult'  # ค่าเริ่มต้น
        except:
            print(f"เกิดข้อผิดพลาด: adult")
            return 'adult'  # ค่าเริ่มต้น
    
    # กำหนดหมวดหมู่อายุ
    if age < 1:
        print(f"หมวดหมู่อายุ: puppy (อายุ < 1)")
        return 'puppy'  # ลูกหมา
    elif age <= 3:
        print(f"หมวดหมู่อายุ: young (อายุ <= 3)")
        return 'young'  # วัยรุ่น
    elif age <= 7:
        print(f"หมวดหมู่อายุ: adult (อายุ <= 7)")
        return 'adult'  # วัยผู้ใหญ่
    else:
        print(f"หมวดหมู่อายุ: senior (อายุ > 7)")
        return 'senior'  # วัยชรา

def send_match_notification_email(*args, **kwargs):
    """send_match_notification_email (ลบระบบอีเมล)"""
    try:
        print(f"[ลบระบบอีเมล] เรียกใช้ send_match_notification_email")
        print(f"อาร์กิวเมนต์: {args}")
        return True
    except Exception as e:
        print(f"เกิดข้อผิดพลาด: {str(e)}")
        return False

def get_size_thai(size):
    """แปลงขนาดเป็นภาษาไทย"""
    size_map = {
        'small': 'เล็ก',
        'medium': 'กลาง', 
        'large': 'ใหญ่'
    }
    return size_map.get(size, size)

def get_age_thai(age):
    """แปลงอายุเป็นภาษาไทย"""
    age_map = {
        'puppy': 'ลูกหมา',
        'young': 'วัยรุ่น',
        'adult': 'วัยผู้ใหญ่',
        'senior': 'วัยชรา'
    }
    return age_map.get(age, age)

def format_age_display(age, age_unit):
    """แปลงอายุให้แสดงผลในรูปแบบที่เหมาะสม"""
    if not age:
        return "ไม่ระบุ"
    
    try:
        age_int = int(age)
    except (ValueError, TypeError):
        return str(age)
    
    if age_unit == 'เดือน':
        # ถ้าอายุเป็นเดือน ให้แปลงเป็นปีและเดือนถ้าจำเป็น
        if age_int >= 12:
            years = age_int // 12
            months = age_int % 12
            if months == 0:
                return f"{years} ปี"
            else:
                return f"{years} ปี {months} เดือน"
        else:
            return f"{age_int} เดือน"
    else:
        # ถ้าอายุเป็นปี
        return f"{age_int} ปี"

def get_vaccine_status(vaccine_shot):
    """แปลงสถานะการฉีดวัคซีนให้แสดงผลในรูปแบบที่เหมาะสม"""
    if not vaccine_shot:
        vaccine_shot = 0
    
    try:
        shot_count = int(vaccine_shot)
    except (ValueError, TypeError):
        shot_count = 0
    
    if shot_count >= 3:
        return {
            'status': 'ฉีดวัคซีนครบ',
            'class': 'bg-success',
            'description': f'ฉีดวัคซีนครบแล้ว ({shot_count} เข็ม)'
        }
    elif shot_count > 0:
        return {
            'status': 'ฉีดวัคซีนไม่ครบ',
            'class': 'bg-warning text-dark',
            'description': f'ฉีดวัคซีนไม่ครบ (เข็มที่ {shot_count})'
        }
    else:
        return {
            'status': 'ยังไม่ได้ฉีดวัคซีน',
            'class': 'bg-danger',
            'description': 'ยังไม่ได้ฉีดวัคซีน'
        }

def get_gender_thai(gender):
    """แปลงเพศเป็นภาษาไทย"""
    gender_map = {
        'male': 'ตัวผู้',
        'female': 'ตัวเมีย',
        'any': 'ไม่จำกัด'
    }
    return gender_map.get(gender, gender)

# Route สำหรับทดสอบระบบแมช (ลบออกแล้ว - ใช้ใน dashboard_officer แทน)




# ตัวจัดการข้อผิดพลาด
@app.errorhandler(404)
def not_found_error(error):
    return render_template('public/404.html'), 404

# เพิ่มฟังก์ชัน format_age_display เข้าไปใน Jinja2 context
@app.template_filter('format_age')
def format_age_filter(age, age_unit):
    return format_age_display(age, age_unit)

# เพิ่มฟังก์ชัน get_vaccine_status เข้าไปใน Jinja2 context
@app.template_filter('vaccine_status')
def vaccine_status_filter(vaccine_shot):
    return get_vaccine_status(vaccine_shot)

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('public/500.html'), 500

if __name__ == "__main__":
    with app.app_context():
        create_initial_data()
    app.run(debug=True)
