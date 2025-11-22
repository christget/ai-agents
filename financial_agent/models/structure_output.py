# structure_output.py
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, Union, Literal, List
import enum

class SpendingCategory(enum.Enum):
    FOOD = "food" # อาหาร
    DRINK = "drink" # เครื่องดื่ม
    RENTAL = "rental" # ค่าเช่า
    ELECTRIC_UTILITY = "electric_utility" # ค่าไฟ
    WATER_UTILITY = "water_utility" # ค่าน้ำ
    SHOPPING = "shopping" # ช๊อปปิ้ง
    INSURANCE = "insurance" # ค่าประกัน
    SUBSCRIPTION = "subscription" # ค่าสมัครสมาชิก
    PHONE_BILL = "phone_bill" # ค่าโทรศัพท์
    PERSONAL_CARE = "personal_care" # ของใช้ส่วนตัว
    SKIN_CARE = "skin_care" # ผลิตภัณฑ์บำรุงผิว
    DEBT = "debt" # หนี้สิน
    ENTERTAINMENT = "entertainment" # บันเทิง
    GAS = "gas" # ค่าน้ำมัน
    TRANSPORTATION = "transportation" # ค่ารถโดยสาร
    HOUSEHOLD_SUPPLIES = "household_supplies" # ของใช้ภายในบ้าน
    LAUNDRY = "laundry" # ค่าซักผ้า
    CAR_MAINTENANCE = "car_maintenance" # ค่าซ้อมรถ
    TRAVEL = "travel" # ท่องเที่ยว
    OTHER = "other" # อื่นๆ

class Item(BaseModel):
    item: str
    amount: Optional[int]
    cost: float
    category: SpendingCategory
    date_add: Optional[datetime]

class IncomeCategory(enum.Enum):
    SALARY = "salary" # เงินเดือน
    PART_TIME_JOB = "part_time_job" # งานนอกเวลา
    BUSINESS_INCOME = "business_income" # ธุรกิจส่วนตัว
    INVESTMENT = "investment" # เงินปันผล
    GIFT = "gift" # เงินของขวัญ
    OTHER = "other" # อื่นๆ

class Income(BaseModel):
    income_name: str
    income_type: IncomeCategory
    value: float
    date_add: Optional[datetime]

class ExpenseRecord(BaseModel):
    record_type: Literal["expense"] = "expense"
    items: list[Item]

class EarningsRecord(BaseModel):
    record_type: Literal["earning"] = "earning"
    income: list[Income]

class FinancialRecord(BaseModel):
    record: List[Union[ExpenseRecord, EarningsRecord]] = Field(
        description="The type of financial record to create"
    )