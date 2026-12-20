import urllib.request
import json
import os
import ssl

# อ่าน key จาก environment variable หรือไฟล์ .env ที่ root ของ repo (ดู .env.example)
def load_env():
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")
    if os.path.exists(env_path):
        with open(env_path, encoding="utf-8") as f:
            for line in f:
                key, sep, value = line.strip().partition("=")
                if sep and not key.startswith("#"):
                    os.environ.setdefault(key.strip(), value.strip())

load_env()
ACCESS_TOKEN = os.environ.get("TU_APPLICATION_KEY")
if not ACCESS_TOKEN:
    raise SystemExit("ไม่พบ TU_APPLICATION_KEY กรุณาตั้งค่าในไฟล์ .env")

def check_student(student_id):
    url = f"https://restapi.tu.ac.th/api/v2/profile/std/info/?id={student_id}"
    req = urllib.request.Request(url)
    req.add_header('Content-Type', 'application/json')
    req.add_header('Application-Key', ACCESS_TOKEN)
    
    # อนุญาต SSL ที่อาจจะมีปัญหาในบางเครื่อง
    context = ssl._create_unverified_context()
    
    try:
        print(f"กำลังค้นหาข้อมูลนักศึกษา: {student_id}...")
        response = urllib.request.urlopen(req, context=context)
        data = json.loads(response.read().decode('utf-8'))
        
        print(f"\n✅ ผลลัพธ์สำหรับรหัสนักศึกษา: {student_id}")
        print("=" * 50)
        # ปริ้นท์ JSON ออกมาให้ดูแบบอ่านง่ายๆ (รองรับภาษาไทย)
        print(json.dumps(data, indent=4, ensure_ascii=False))
        print("=" * 50 + "\n")
        
    except urllib.error.HTTPError as e:
        print(f"\n❌ Error (HTTP {e.code}): ไม่พบข้อมูลนักศึกษาหรือ Token มีปัญหา\n")
    except Exception as e:
        print(f"\n❌ Error: {e}\n")

if __name__ == "__main__":
    print("\n=== โปรแกรมทดสอบเรียกดูข้อมูลนักศึกษาด้วย TU API ===")
    while True:
        std_id = input("👉 ใส่รหัสนักศึกษา 10 หลัก (หรือพิมพ์ 'q' เพื่อออก): ").strip()
        
        if std_id.lower() == 'q':
            print("จบการทำงาน")
            break
            
        if len(std_id) == 10 and std_id.isdigit():
            check_student(std_id)
        else:
            print("⚠️ กรุณาใส่ตัวเลขให้ครบ 10 หลัก\n")
