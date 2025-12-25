import requests
import pandas as pd
import os
from datetime import datetime

# 1. ดึงข้อมูล
url = "https://opendata.dbd.go.th/api/3/action/datastore_search"
params = {
    "resource_id": "f008dbbf-ddfa-4e3a-bac4-358a1a2b9853",
    "limit": 100 
}

response = requests.get(url, params=params)
data = response.json()

if data['success']:
    records = data['result']['records']
    df = pd.DataFrame(records)
    
    # 2. ปรุงข้อมูล
    # รวมที่อยู่
    df['ที่อยู่เต็ม'] = df['ที่ตั้งสำนักงานใหญ่'] + ' ต.' + df['ตำบล'] + ' อ.' + df['อำเภอ'] + ' จ.' + df['จังหวัด'] + ' ' + df['รหัสไปรษณีย์']
    
    # สร้าง Link ค้นหา (ตามที่คุยกันรอบที่แล้ว)
    df['Google_Search'] = "https://www.google.com/search?q=" + df['ชื่อนิติบุคคล'].str.replace(' ', '+') + "+email+contact"

    # --- ไฮไลท์สำคัญ: จัดการเรื่อง "ทุนจดทะเบียน" ---
    
    # แปลงคอลัมน์ทุนจดทะเบียนให้เป็นตัวเลข (เพื่อให้เรียงลำดับได้ถูกต้อง)
    df['ทุนจดทะเบียน'] = pd.to_numeric(df['ทุนจดทะเบียน'])
    
    # เรียงลำดับจาก "มากไปน้อย" (บริษัททุนหนาอยู่บรรทัดบนสุด)
    df = df.sort_values(by='ทุนจดทะเบียน', ascending=False)
    
    # (Option) จัด Format ตัวเลขให้มีลูกน้ำ อ่านง่ายๆ (เช่น 1,000,000)
    # หมายเหตุ: พอจัด format แล้วมันจะกลายเป็นข้อความ เอาไว้ทำขั้นตอนสุดท้ายก่อน save
    df['ทุน_แสดงผล'] = df['ทุนจดทะเบียน'].apply(lambda x: "{:,.0f}".format(x))
    
    # -----------------------------------------------

    # 3. เลือกคอลัมน์ที่จะส่งให้ทีม BD
    selected_columns = [
        'ชื่อนิติบุคคล', 
        'ทุน_แสดงผล',      # ใช้ตัวที่จัด format แล้ว
        'จังหวัด', 
        'ที่อยู่เต็ม', 
        'Google_Search',
        'วันที่จดทะเบียน'
    ]
    final_df = df[selected_columns]

    # 4. ตั้งชื่อไฟล์ตามวันที่ (เช่น Leads_2025-12-25.csv)
    today_str = datetime.now().strftime('%Y-%m-%d')
    file_name = f'Leads_Sorted_By_Capital_{today_str}.csv'
    
    # Save ลง Desktop
    desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
    file_path = os.path.join(desktop_path, file_name)
    
    final_df.to_csv("newDatawereHouse.csv", index=False, encoding='utf-8-sig')
    
    print(f"ดึงข้อมูลเสร็จสิ้น! เรียงตามทุนจดทะเบียนให้แล้วครับ")
    print(f"ไฟล์อยู่ที่: {file_path}")
    
else:
    print("เกิดข้อผิดพลาดในการดึงข้อมูล")