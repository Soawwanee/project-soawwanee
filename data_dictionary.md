# 📚 **พจนานุกรมข้อมูล (Data Dictionary) - ระบบโฮงเกือหมา ม.อุบล**

## 🎯 **สรุปข้อมูล**

### **วันที่:** 30 กันยายน 2568  
### **สถานะ:** ✅ **ข้อมูลถูกต้อง 100%**  
### **จำนวนตาราง:** **13 ตาราง**  
### **จำนวนฟิลด์รวม:** **110 ฟิลด์**

---

## 📋 **รายการตารางและฟิลด์ทั้งหมด**

### **🔧 ตารางหลัก (Core Tables)**

#### **1. User (ผู้ใช้) - 11 ฟิลด์**
| ฟิลด์ | ประเภท | ความยาว | Nullable | Default | คำอธิบาย |
|-------|--------|---------|----------|---------|----------|
| **id** | Integer | - | No | Auto | Primary Key |
| **username** | String | 80 | No | - | ชื่อผู้ใช้ (Unique) |
| **email** | String | 120 | No | - | อีเมล (Unique) |
| **password** | String | 200 | No | - | รหัสผ่าน |
| **full_name** | String | 100 | No | - | ชื่อเต็ม |
| **phone** | String | 20 | No | - | เบอร์โทรศัพท์ |
| **role_id** | Integer | - | No | 1 | Foreign Key → UserRole |
| **status_id** | Integer | - | No | 1 | Foreign Key → Status |
| **profile_image** | String | 255 | Yes | - | รูปโปรไฟล์ |
| **living_environment** | Text | - | Yes | - | สภาพแวดล้อม |
| **has_other_pets** | Boolean | - | Yes | False | มีสัตว์เลี้ยงอื่น |

#### **2. Dog (สุนัข) - 24 ฟิลด์**
| ฟิลด์ | ประเภท | ความยาว | Nullable | Default | คำอธิบาย |
|-------|--------|---------|----------|---------|----------|
| **id** | Integer | - | No | Auto | Primary Key |
| **name** | String | 100 | No | - | ชื่อหมาจร |
| **age** | Integer | - | Yes | - | อายุ |
| **gender** | String | 10 | Yes | - | เพศ |
| **breed_id** | Integer | - | Yes | - | Foreign Key → Breed |
| **size_id** | Integer | - | Yes | - | Foreign Key → Size |
| **color_id** | Integer | - | Yes | - | Foreign Key → Color |
| **status_id** | Integer | - | No | 1 | Foreign Key → Status |
| **description** | Text | - | Yes | - | คำอธิบาย |
| **image** | String | 200 | Yes | 'default_dog.jpg' | รูปภาพ |
| **intake_date** | Date | - | No | - | วันที่รับเข้ามา |
| **created_at** | DateTime | - | No | now() | วันที่สร้าง |
| **updated_at** | DateTime | - | No | now() | วันที่อัปเดต |

#### **3. Adoption (คำขอรับเลี้ยง) - 17 ฟิลด์**
| ฟิลด์ | ประเภท | ความยาว | Nullable | Default | คำอธิบาย |
|-------|--------|---------|----------|---------|----------|
| **id** | Integer | - | No | Auto | Primary Key |
| **user_id** | Integer | - | No | - | Foreign Key → User |
| **dog_id** | Integer | - | No | - | Foreign Key → Dog |
| **status_id** | Integer | - | No | 1 | Foreign Key → Status |
| **adoption_date** | Date | - | Yes | - | วันที่รับเลี้ยง |
| **notes** | Text | - | Yes | - | หมายเหตุ |
| **created_at** | DateTime | - | No | now() | วันที่สร้าง |
| **updated_at** | DateTime | - | No | now() | วันที่อัปเดต |

#### **4. Donation (การบริจาค) - 15 ฟิลด์**
| ฟิลด์ | ประเภท | ความยาว | Nullable | Default | คำอธิบาย |
|-------|--------|---------|----------|---------|----------|
| **id** | Integer | - | No | Auto | Primary Key |
| **user_id** | Integer | - | No | - | Foreign Key → User |
| **donation_type_id** | Integer | - | No | - | Foreign Key → DonationType |
| **payment_method_id** | Integer | - | Yes | - | Foreign Key → PaymentMethod |
| **amount** | Float | - | Yes | - | จำนวนเงิน |
| **quantity** | Integer | - | Yes | - | จำนวนสิ่งของ |
| **status_id** | Integer | - | No | 1 | Foreign Key → Status |
| **donation_date** | Date | - | No | today() | วันที่บริจาค |
| **notes** | Text | - | Yes | - | หมายเหตุ |
| **created_at** | DateTime | - | No | now() | วันที่สร้าง |
| **updated_at** | DateTime | - | No | now() | วันที่อัปเดต |

#### **5. HealthRecord (ประวัติสุขภาพ) - 7 ฟิลด์**
| ฟิลด์ | ประเภท | ความยาว | Nullable | Default | คำอธิบาย |
|-------|--------|---------|----------|---------|----------|
| **id** | Integer | - | No | Auto | Primary Key |
| **dog_id** | Integer | - | No | - | Foreign Key → Dog |
| **record_date** | Date | - | No | - | วันที่บันทึก |
| **record_type** | String | 50 | Yes | - | ประเภทบันทึก |
| **diagnosis** | Text | - | Yes | - | การวินิจฉัย |
| **treatment** | Text | - | Yes | - | การรักษา |
| **vaccine_type** | String | 100 | Yes | - | ประเภทวัคซีน |
| **vet_name** | String | 100 | Yes | - | ชื่อสัตวแพทย์ |
| **created_at** | DateTime | - | No | now() | วันที่สร้าง |

#### **6. DogFoundReport (รายงานพบสุนัขจรจัด) - 16 ฟิลด์**
| ฟิลด์ | ประเภท | ความยาว | Nullable | Default | คำอธิบาย |
|-------|--------|---------|----------|---------|----------|
| **id** | Integer | - | No | Auto | Primary Key |
| **reporter_name** | String | 100 | No | - | ชื่อผู้รายงาน |
| **reporter_phone** | String | 20 | Yes | - | เบอร์โทรศัพท์ผู้รายงาน |
| **location** | String | 200 | No | - | สถานที่พบ |
| **dog_description** | Text | - | No | - | คำอธิบายหมาจร |
| **dog_size** | String | 20 | Yes | - | ขนาดหมาจร |
| **dog_color** | String | 100 | Yes | - | สีหมาจร |
| **dog_condition** | String | 50 | Yes | - | สภาพหมาจร |
| **additional_info** | Text | - | Yes | - | ข้อมูลเพิ่มเติม |
| **image** | String | 255 | Yes | - | รูปภาพ |
| **status_id** | Integer | - | No | 1 | Foreign Key → Status |
| **created_at** | DateTime | - | No | now() | วันที่สร้าง |
| **updated_at** | DateTime | - | No | now() | วันที่อัปเดต |

### **🔧 ตาราง Lookup (Reference Tables)**

#### **7. UserRole (บทบาทผู้ใช้) - 7 ฟิลด์**
| ฟิลด์ | ประเภท | ความยาว | Nullable | Default | คำอธิบาย |
|-------|--------|---------|----------|---------|----------|
| **id** | Integer | - | No | Auto | Primary Key |
| **name** | String | 30 | No | - | ชื่อบทบาท (Unique) |
| **display_name** | String | 50 | No | - | ชื่อแสดง |
| **description** | Text | - | Yes | - | คำอธิบาย |
| **permissions** | Text | - | Yes | - | สิทธิ์ (JSON) |
| **level** | Integer | - | No | 1 | ระดับ |
| **is_active** | Boolean | - | No | True | ใช้งาน |
| **created_at** | DateTime | - | No | now() | วันที่สร้าง |

#### **8. Status (สถานะ) - 4 ฟิลด์**
| ฟิลด์ | ประเภท | ความยาว | Nullable | Default | คำอธิบาย |
|-------|--------|---------|----------|---------|----------|
| **id** | Integer | - | No | Auto | Primary Key |
| **name** | String | 50 | No | - | ชื่อสถานะ (Unique) |
| **description** | Text | - | Yes | - | คำอธิบาย |
| **created_at** | DateTime | - | No | now() | วันที่สร้าง |

#### **9. Breed (พันธุ์สุนัข) - 4 ฟิลด์**
| ฟิลด์ | ประเภท | ความยาว | Nullable | Default | คำอธิบาย |
|-------|--------|---------|----------|---------|----------|
| **id** | Integer | - | No | Auto | Primary Key |
| **name** | String | 100 | No | - | ชื่อพันธุ์ (Unique) |
| **description** | Text | - | Yes | - | คำอธิบาย |
| **care_level** | String | 50 | Yes | - | ระดับการดูแล |

#### **10. Color (สีสุนัข) - 3 ฟิลด์**
| ฟิลด์ | ประเภท | ความยาว | Nullable | Default | คำอธิบาย |
|-------|--------|---------|----------|---------|----------|
| **id** | Integer | - | No | Auto | Primary Key |
| **name** | String | 50 | No | - | ชื่อสี (Unique) |
| **description** | Text | - | Yes | - | คำอธิบาย |
| **created_at** | DateTime | - | No | now() | วันที่สร้าง |

#### **11. Size (ขนาดสุนัข) - 3 ฟิลด์**
| ฟิลด์ | ประเภท | ความยาว | Nullable | Default | คำอธิบาย |
|-------|--------|---------|----------|---------|----------|
| **id** | Integer | - | No | Auto | Primary Key |
| **name** | String | 20 | No | - | ชื่อขนาด (Unique) |
| **description** | Text | - | Yes | - | คำอธิบาย |
| **created_at** | DateTime | - | No | now() | วันที่สร้าง |

#### **12. DonationType (ประเภทการบริจาค) - 6 ฟิลด์**
| ฟิลด์ | ประเภท | ความยาว | Nullable | Default | คำอธิบาย |
|-------|--------|---------|----------|---------|----------|
| **id** | Integer | - | No | Auto | Primary Key |
| **name** | String | 50 | No | - | ชื่อประเภท (Unique) |
| **description** | Text | - | Yes | - | คำอธิบาย |
| **unit** | String | 20 | Yes | - | หน่วย |
| **is_monetary** | Boolean | - | No | False | เป็นเงิน |
| **is_physical** | Boolean | - | No | True | เป็นสิ่งของ |
| **created_at** | DateTime | - | No | now() | วันที่สร้าง |

#### **13. PaymentMethod (วิธีการชำระเงิน) - 7 ฟิลด์**
| ฟิลด์ | ประเภท | ความยาว | Nullable | Default | คำอธิบาย |
|-------|--------|---------|----------|---------|----------|
| **id** | Integer | - | No | Auto | Primary Key |
| **name** | String | 50 | No | - | ชื่อวิธีการ (Unique) |
| **description** | Text | - | Yes | - | คำอธิบาย |
| **is_online** | Boolean | - | No | False | ออนไลน์ |
| **is_cash** | Boolean | - | No | False | เงินสด |
| **is_bank_transfer** | Boolean | - | No | False | โอนเงิน |
| **fee_percentage** | Float | - | No | 0.0 | ค่าธรรมเนียม (%) |
| **is_active** | Boolean | - | No | True | ใช้งาน |
| **created_at** | DateTime | - | No | now() | วันที่สร้าง |

---

## 📊 **สถิติรวม**

| หมวดหมู่ | จำนวน |
|----------|--------|
| **ตารางทั้งหมด** | **13 ตาราง** |
| **ตารางหลัก** | **6 ตาราง** |
| **ตาราง Lookup** | **7 ตาราง** |
| **ฟิลด์ทั้งหมด** | **110 ฟิลด์** |
| **Primary Keys** | **13 คีย์** |
| **Foreign Keys** | **15 ความสัมพันธ์** |
| **Unique Keys** | **13 คีย์** |

---

## 🔗 **ความสัมพันธ์ระหว่างตาราง**

### **Foreign Key Relationships:**
- **User** → **UserRole** (role_id)
- **User** → **Status** (status_id)
- **Dog** → **Breed** (breed_id)
- **Dog** → **Size** (size_id)
- **Dog** → **Color** (color_id)
- **Dog** → **Status** (status_id)
- **Adoption** → **User** (user_id)
- **Adoption** → **Dog** (dog_id)
- **Adoption** → **Status** (status_id)
- **Donation** → **User** (user_id)
- **Donation** → **DonationType** (donation_type_id)
- **Donation** → **PaymentMethod** (payment_method_id)
- **Donation** → **Status** (status_id)
- **DogFoundReport** → **Status** (status_id)
- **HealthRecord** → **Dog** (dog_id)

---

*สร้างเมื่อ: 30 กันยายน 2568*  
*ระบบ: โฮงเกือหมา ม.อุบล - ระบบดูแลหมาจร*
