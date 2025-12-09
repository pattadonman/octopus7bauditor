<<<<<<< HEAD
# set enviroment
python -m venv .venv    

# run enviroment
.venv\Scripts\activate    

# download  openthaigpt1.5-7b-instruct.Q4_K_M.gguf
# https://huggingface.co/QuantFactory/openthaigpt1.5-7b-instruct-GGUF/tree/main?utm_source=chatgpt.com
# store  ~/models/openthaigpt/openthaigpt1.5-7b-instruct.Q4_K_M.gguf


# Windows (PowerShell)
# ต้องมี CMake + Visual Studio Build Tools ก่อน
git clone https://github.com/ggml-org/llama.cpp
cd llama.cpp
cmake -B build
cmake --build build --config Release

#install CMake
winget install Kitware.CMake

#check cmake
cmake --version


#ตอนนี้ CMake พยายามใช้ NMake generator (-- Building for: NMake Makefiles) แต่เครื่องไม่มี nmake และไม่มี compiler (CMAKE_C_COMPILER not set) เลยไปต่อไม่ได้
#ให้ทำแบบนี้เลย (ตรงจุดสุด):

ขั้นที่ 1: ติดตั้ง Visual Studio C++ Build Tools (MSVC)
1.1 ดาวน์โหลดตัวติดตั้ง

ไปที่เว็บ Microsoft แล้วดาวน์โหลด Visual Studio Build Tools 2022
(ชื่อหน้าเว็บจะประมาณ “Build Tools for Visual Studio 2022”)

ถ้าคุณมี Visual Studio 2022 อยู่แล้ว ข้ามการดาวน์โหลดได้ ใช้ Visual Studio Installer ตัวเดิมได้เลย

1.2 เปิดตัวติดตั้ง → เลือก Workload ที่ต้องติ๊ก

เปิด Visual Studio Installer แล้วกด Modify / Install
ในแท็บ Workloads ให้ติ๊ก:

✅ Desktop development with C++

นี่คือชุดหลักที่ลง compiler และเครื่องมือ build

1.3 เช็ค “Individual components” ให้ครบ

เลื่อนลงมาที่ Individual components แล้วดูว่ามีอย่างน้อย 3 ตัวนี้ถูกเลือก:

✅ MSVC v143 - VS 2022 C++ x64/x86 build tools
✅ Windows 10 SDK หรือ Windows 11 SDK (มีอันใดอันหนึ่งก็พอ)
✅ C++ CMake tools for Windows (ถ้ามีให้ติ๊กไว้ จะช่วยให้ cmake ใช้กับ MSVC ได้ดี)

ถ้าไม่แน่ใจ ให้ติ๊กไว้ตามนี้เลย ไม่เสียหาย

1.4 กด Install แล้วรอจนเสร็จ

ติดตั้งเสร็จแล้วแนะนำให้:

ปิด VSCode / PowerShell ทุกอัน

เปิดใหม่ (หรือรีสตาร์ทเครื่องหนึ่งรอบก็ยิ่งชัวร์)

1.5 เช็คว่าติดตั้งสำเร็จ

เปิด Start Menu หาแล้วเปิด:

Developer PowerShell for VS 2022

แล้วพิมพ์:

cl
where.exe nmake


ถ้าขึ้นเวอร์ชัน compiler และเจอ path ของ nmake = ผ่าน ✅

เสร็จขั้นที่ 1 แล้วค่อยไปขั้นที่ 2–3 (เปิด Developer PowerShell แล้ว build llama.cpp) ได้เลยครับ

ถ้าคุณติดตั้งเสร็จแล้ว ลองส่งผล cl กับ where nmake มา เดี๋ยวผมพาไปขั้น build ต่อทันทีครับ

#=======================

2) เปิด Developer PowerShell แล้วเช็ค toolchain
ต้องเป็น “Developer PowerShell for VS 2022” นะครับ (ไม่ใช่ VSCode terminal)
เปิดแล้วรัน:
cl
where.exe nmake

ถ้า cl โชว์เวอร์ชัน และ where nmake เจอ path = พร้อมลุยต่อ ✅

3) เข้าโฟลเดอร์ llama.cpp ของคุณ
cd "C:\Users\Pattadon\OneDrive - Foundation for Industrial Development\masci-digit-tool\1_designDigitTool\octopus7BOpenThaiAuditor\llama.cpp"


4) ล้าง build เดิม (กัน generator ค้าง)
rmdir build -Recurse -Force

ถ้าบอกไม่มีโฟลเดอร์ก็ไม่เป็นไร

5) Configure + Build ใหม่
cmake -B build
cmake --build build --config Release

เสร็จแล้วไฟล์จะอยู่ที่:
build\bin\Release\llama-cli.exe
build\bin\Release\llama-server.exe

ลองเช็ค:
.\build\bin\Release\llama-cli.exe --help


6) รัน OpenThaiGPT 1.5 7B (GGUF) แบบ CLI
สมมติคุณโหลดไฟล์ไว้ที่:
C:\models\openthaigpt1.5-7b-instruct.Q4_K_M.gguf
รัน:
.\build\bin\Release\llama-cli.exe `
  -m "C:\models\openthaigpt1.5-7b-instruct.Q4_K_M.gguf" `
  -p "คุณคือผู้ช่วยภาษาไทยที่สุภาพและเป็นประโยชน์\n\nผู้ใช้: สวัสดี ช่วยแนะนำตัวหน่อย\nผู้ช่วย:" `
  -n 256 --temp 0.7 --top-p 0.9


เปลี่ยน path หลัง -m ให้ตรงกับที่คุณเก็บไฟล์จริง


7) หรือรันเป็น WebUI/Server
.\build\bin\Release\llama-server.exe `
  -m "C:\models\openthaigpt1.5-7b-instruct.Q4_K_M.gguf" `
  --port 8080

แล้วเปิดเบราว์เซอร์:
http://localhost:8080

ถ้ารันแล้วช้า/กินแรม


ใช้ไฟล์ quant เบากว่า เช่น Q3_K_M หรือ Q4_K_M


ลดจำนวน token -n


ถ้ามีการ์ดจอ NVIDIA แล้วอยากเร่ง GPU บอกผม เดี๋ยวให้คำสั่งคอมไพล์ CUDA + ค่า -ngl ที่เหมาะ



ลองทำข้อ 5 ก่อนนะครับ
ถ้า build ผ่านแล้วแต่รันไม่ขึ้น ส่ง error ที่ได้จาก cmake --build ... หรือจาก llama-cli.exe มาเลย เดี๋ยวผมไล่ต่อให้ทันทีครับ

#===============================================================================

ทางเลือก A (ง่ายสุด/แนะนำ): ปิดฟีเจอร์ CURL แล้ว build ต่อ
ในโฟลเดอร์ C:\octopus7BOpenThaiAuditor2\llama.cpp รัน:
rmdir build -Recurse -Force -ErrorAction SilentlyContinue

cmake -B build -DLLAMA_CURL=OFF
cmake --build build --config Release

แค่นี้ configure จะผ่าน แล้ว build ต่อได้เลย
(คุณยังรันโมเดล GGUF ได้ปกติ แค่ฟีเจอร์โหลดไฟล์ผ่าน URL จะไม่ใช้)

ทางเลือก B: ติดตั้ง CURL dev library (ถ้าต้องการฟีเจอร์ดาวน์โหลดผ่านเน็ต)
ถ้าอยากเปิด CURL ไว้ ให้ลงผ่าน vcpkg:
1) ติดตั้ง vcpkg
cd C:\
git clone https://github.com/microsoft/vcpkg
cd vcpkg
.\bootstrap-vcpkg.bat

2) ติดตั้ง curl
.\vcpkg install curl:x64-windows

3) กลับมาที่ llama.cpp แล้ว configure โดยชี้ toolchain ของ vcpkg
cd C:\octopus7BOpenThaiAuditor2\llama.cpp
rmdir build -Recurse -Force -ErrorAction SilentlyContinue

cmake -B build `
  -DCMAKE_TOOLCHAIN_FILE=C:\vcpkg\scripts\buildsystems\vcpkg.cmake
cmake --build build --config Release


หลัง build ผ่านแล้ว เช็คไฟล์รัน
ปกติจะอยู่ที่:
build\bin\Release\llama-cli.exe
build\bin\Release\llama-server.exe

ทดสอบ:
.\build\bin\Release\llama-cli.exe --help


แล้วค่อยรัน OpenThaiGPT GGUF
.\build\bin\Release\llama-cli.exe `
  -m "C:\models\openthaigpt1.5-7b-instruct.Q4_K_M.gguf" `
  -p "คุณคือผู้ช่วยภาษาไทยที่สุภาพและเป็นประโยชน์\n\nผู้ใช้: สวัสดี ช่วยแนะนำตัวหน่อย\nผู้ช่วย:" `
  -n 256 --temp 0.7 --top-p 0.9


ถ้าคุณไม่ได้ต้องโหลดโมเดลจาก URL ในตัว llama.cpp อยู่แล้ว
แนะนำให้ใช้ทางเลือก A ปิด CURL ไปเลย เร็วและจบสุดครับ
ลองรันชุดคำสั่งทาง A แล้วถ้า build มี error ใหม่ ส่งมาได้เลย เดี๋ยวผมไล่ต่อให้ครับ

#============================================

ยังเป็น “เปิดไฟล์ไม่เจอ” เหมือนเดิมครับ เพราะ path ที่ใส่มา ผิดรูปแบบนิดเดียวแต่ทำให้หาไฟล์ไม่เจอทันที
คุณพิมพ์ว่า:
"C:octopus7BOpenThaiAuditor2\model\openthaigpt\..."

บน Windows ถ้าจะอ้าง path ในไดรฟ์ C ต้องเป็น C:\... (มี backslash หลัง C:)
ให้แก้เป็นแบบนี้:
.\build\bin\Release\llama-cli.exe `
  -m "C:\octopus7BOpenThaiAuditor2\model\openthaigpt\openthaigpt1.5-7b-instruct.Q4_K_M.gguf" `
  -p "คุณคือผู้ช่วยภาษาไทยที่สุภาพและเป็นประโยชน์`n`nผู้ใช้: สวัสดี ช่วยแนะนำตัวหน่อย`nผู้ช่วย:" `
  -n 256 --temp 0.7 --top-p 0.9

ทำไม prompt ก่อนหน้าถึงเป็นตัวเพี้ยน?
ตัวอักษรไทยเพี้ยนเพราะ encoding ตอน copy/paste ใน terminal ครับ
อันที่ผมให้ใหม่จะเป็นไทยปกติแล้ว และใช้ `n สำหรับขึ้นบรรทัด (PowerShell-friendly)

ถ้ายังไม่เจอไฟล์อีก ให้เช็ค path แบบชัวร์ 100%
รันใน PowerShell:
Test-Path "C:\octopus7BOpenThaiAuditor2\model\openthaigpt\openthaigpt1.5-7b-instruct.Q4_K_M.gguf"



ถ้าได้ True = path ถูก ต้องรันได้


ถ้า False = ชื่อไฟล์/โฟลเดอร์ไม่ตรง


แล้วให้ไล่ดูไฟล์จริงด้วย:
dir "C:\octopus7BOpenThaiAuditor2\model\openthaigpt\*.gguf"

คัดลอกชื่อไฟล์ที่แสดงออกมาไปใส่ใน -m (หรือ “ลากไฟล์ gguf” จาก Explorer มาวางใน terminal ได้เลย จะได้ path ถูกเป๊ะ)

ลองรันคำสั่งที่แก้ C:\ ให้ก่อนนะครับ น่าจะติดทันที ✅
ถ้ายังมี error ส่งผล Test-Path กับ dir *.gguf มา เดี๋ยวผมชี้ path ที่ถูกให้ตรง ๆ เลยครับ
=======
# set enviroment
python -m venv .venv    

# run enviroment
.venv\Scripts\activate    

# download  openthaigpt1.5-7b-instruct.Q4_K_M.gguf
# https://huggingface.co/QuantFactory/openthaigpt1.5-7b-instruct-GGUF/tree/main?utm_source=chatgpt.com
# store  ~/models/openthaigpt/openthaigpt1.5-7b-instruct.Q4_K_M.gguf


# Windows (PowerShell)
# ต้องมี CMake + Visual Studio Build Tools ก่อน
git clone https://github.com/ggml-org/llama.cpp
cd llama.cpp
cmake -B build
cmake --build build --config Release

#install CMake
winget install Kitware.CMake

#check cmake
cmake --version


#ตอนนี้ CMake พยายามใช้ NMake generator (-- Building for: NMake Makefiles) แต่เครื่องไม่มี nmake และไม่มี compiler (CMAKE_C_COMPILER not set) เลยไปต่อไม่ได้
#ให้ทำแบบนี้เลย (ตรงจุดสุด):

ขั้นที่ 1: ติดตั้ง Visual Studio C++ Build Tools (MSVC)
1.1 ดาวน์โหลดตัวติดตั้ง

ไปที่เว็บ Microsoft แล้วดาวน์โหลด Visual Studio Build Tools 2022
(ชื่อหน้าเว็บจะประมาณ “Build Tools for Visual Studio 2022”)

ถ้าคุณมี Visual Studio 2022 อยู่แล้ว ข้ามการดาวน์โหลดได้ ใช้ Visual Studio Installer ตัวเดิมได้เลย

1.2 เปิดตัวติดตั้ง → เลือก Workload ที่ต้องติ๊ก

เปิด Visual Studio Installer แล้วกด Modify / Install
ในแท็บ Workloads ให้ติ๊ก:

✅ Desktop development with C++

นี่คือชุดหลักที่ลง compiler และเครื่องมือ build

1.3 เช็ค “Individual components” ให้ครบ

เลื่อนลงมาที่ Individual components แล้วดูว่ามีอย่างน้อย 3 ตัวนี้ถูกเลือก:

✅ MSVC v143 - VS 2022 C++ x64/x86 build tools
✅ Windows 10 SDK หรือ Windows 11 SDK (มีอันใดอันหนึ่งก็พอ)
✅ C++ CMake tools for Windows (ถ้ามีให้ติ๊กไว้ จะช่วยให้ cmake ใช้กับ MSVC ได้ดี)

ถ้าไม่แน่ใจ ให้ติ๊กไว้ตามนี้เลย ไม่เสียหาย

1.4 กด Install แล้วรอจนเสร็จ

ติดตั้งเสร็จแล้วแนะนำให้:

ปิด VSCode / PowerShell ทุกอัน

เปิดใหม่ (หรือรีสตาร์ทเครื่องหนึ่งรอบก็ยิ่งชัวร์)

1.5 เช็คว่าติดตั้งสำเร็จ

เปิด Start Menu หาแล้วเปิด:

Developer PowerShell for VS 2022

แล้วพิมพ์:

cl
where.exe nmake


ถ้าขึ้นเวอร์ชัน compiler และเจอ path ของ nmake = ผ่าน ✅

เสร็จขั้นที่ 1 แล้วค่อยไปขั้นที่ 2–3 (เปิด Developer PowerShell แล้ว build llama.cpp) ได้เลยครับ

ถ้าคุณติดตั้งเสร็จแล้ว ลองส่งผล cl กับ where nmake มา เดี๋ยวผมพาไปขั้น build ต่อทันทีครับ

#=======================

2) เปิด Developer PowerShell แล้วเช็ค toolchain
ต้องเป็น “Developer PowerShell for VS 2022” นะครับ (ไม่ใช่ VSCode terminal)
เปิดแล้วรัน:
cl
where.exe nmake

ถ้า cl โชว์เวอร์ชัน และ where nmake เจอ path = พร้อมลุยต่อ ✅

3) เข้าโฟลเดอร์ llama.cpp ของคุณ
cd "C:\Users\Pattadon\OneDrive - Foundation for Industrial Development\masci-digit-tool\1_designDigitTool\octopus7BOpenThaiAuditor\llama.cpp"


4) ล้าง build เดิม (กัน generator ค้าง)
rmdir build -Recurse -Force

ถ้าบอกไม่มีโฟลเดอร์ก็ไม่เป็นไร

5) Configure + Build ใหม่
cmake -B build
cmake --build build --config Release

เสร็จแล้วไฟล์จะอยู่ที่:
build\bin\Release\llama-cli.exe
build\bin\Release\llama-server.exe

ลองเช็ค:
.\build\bin\Release\llama-cli.exe --help


6) รัน OpenThaiGPT 1.5 7B (GGUF) แบบ CLI
สมมติคุณโหลดไฟล์ไว้ที่:
C:\models\openthaigpt1.5-7b-instruct.Q4_K_M.gguf
รัน:
.\build\bin\Release\llama-cli.exe `
  -m "C:\models\openthaigpt1.5-7b-instruct.Q4_K_M.gguf" `
  -p "คุณคือผู้ช่วยภาษาไทยที่สุภาพและเป็นประโยชน์\n\nผู้ใช้: สวัสดี ช่วยแนะนำตัวหน่อย\nผู้ช่วย:" `
  -n 256 --temp 0.7 --top-p 0.9


เปลี่ยน path หลัง -m ให้ตรงกับที่คุณเก็บไฟล์จริง


7) หรือรันเป็น WebUI/Server
.\build\bin\Release\llama-server.exe `
  -m "C:\models\openthaigpt1.5-7b-instruct.Q4_K_M.gguf" `
  --port 8080

แล้วเปิดเบราว์เซอร์:
http://localhost:8080

ถ้ารันแล้วช้า/กินแรม


ใช้ไฟล์ quant เบากว่า เช่น Q3_K_M หรือ Q4_K_M


ลดจำนวน token -n


ถ้ามีการ์ดจอ NVIDIA แล้วอยากเร่ง GPU บอกผม เดี๋ยวให้คำสั่งคอมไพล์ CUDA + ค่า -ngl ที่เหมาะ



ลองทำข้อ 5 ก่อนนะครับ
ถ้า build ผ่านแล้วแต่รันไม่ขึ้น ส่ง error ที่ได้จาก cmake --build ... หรือจาก llama-cli.exe มาเลย เดี๋ยวผมไล่ต่อให้ทันทีครับ

#===============================================================================

ทางเลือก A (ง่ายสุด/แนะนำ): ปิดฟีเจอร์ CURL แล้ว build ต่อ
ในโฟลเดอร์ C:\octopus7BOpenThaiAuditor2\llama.cpp รัน:
rmdir build -Recurse -Force -ErrorAction SilentlyContinue

cmake -B build -DLLAMA_CURL=OFF
cmake --build build --config Release

แค่นี้ configure จะผ่าน แล้ว build ต่อได้เลย
(คุณยังรันโมเดล GGUF ได้ปกติ แค่ฟีเจอร์โหลดไฟล์ผ่าน URL จะไม่ใช้)

ทางเลือก B: ติดตั้ง CURL dev library (ถ้าต้องการฟีเจอร์ดาวน์โหลดผ่านเน็ต)
ถ้าอยากเปิด CURL ไว้ ให้ลงผ่าน vcpkg:
1) ติดตั้ง vcpkg
cd C:\
git clone https://github.com/microsoft/vcpkg
cd vcpkg
.\bootstrap-vcpkg.bat

2) ติดตั้ง curl
.\vcpkg install curl:x64-windows

3) กลับมาที่ llama.cpp แล้ว configure โดยชี้ toolchain ของ vcpkg
cd C:\octopus7BOpenThaiAuditor2\llama.cpp
rmdir build -Recurse -Force -ErrorAction SilentlyContinue

cmake -B build `
  -DCMAKE_TOOLCHAIN_FILE=C:\vcpkg\scripts\buildsystems\vcpkg.cmake
cmake --build build --config Release


หลัง build ผ่านแล้ว เช็คไฟล์รัน
ปกติจะอยู่ที่:
build\bin\Release\llama-cli.exe
build\bin\Release\llama-server.exe

ทดสอบ:
.\build\bin\Release\llama-cli.exe --help


แล้วค่อยรัน OpenThaiGPT GGUF
.\build\bin\Release\llama-cli.exe `
  -m "C:\models\openthaigpt1.5-7b-instruct.Q4_K_M.gguf" `
  -p "คุณคือผู้ช่วยภาษาไทยที่สุภาพและเป็นประโยชน์\n\nผู้ใช้: สวัสดี ช่วยแนะนำตัวหน่อย\nผู้ช่วย:" `
  -n 256 --temp 0.7 --top-p 0.9


ถ้าคุณไม่ได้ต้องโหลดโมเดลจาก URL ในตัว llama.cpp อยู่แล้ว
แนะนำให้ใช้ทางเลือก A ปิด CURL ไปเลย เร็วและจบสุดครับ
ลองรันชุดคำสั่งทาง A แล้วถ้า build มี error ใหม่ ส่งมาได้เลย เดี๋ยวผมไล่ต่อให้ครับ

#============================================

ยังเป็น “เปิดไฟล์ไม่เจอ” เหมือนเดิมครับ เพราะ path ที่ใส่มา ผิดรูปแบบนิดเดียวแต่ทำให้หาไฟล์ไม่เจอทันที
คุณพิมพ์ว่า:
"C:octopus7BOpenThaiAuditor2\model\openthaigpt\..."

บน Windows ถ้าจะอ้าง path ในไดรฟ์ C ต้องเป็น C:\... (มี backslash หลัง C:)
ให้แก้เป็นแบบนี้:
.\build\bin\Release\llama-cli.exe `
  -m "C:\octopus7BOpenThaiAuditor2\model\openthaigpt\openthaigpt1.5-7b-instruct.Q4_K_M.gguf" `
  -p "คุณคือผู้ช่วยภาษาไทยที่สุภาพและเป็นประโยชน์`n`nผู้ใช้: สวัสดี ช่วยแนะนำตัวหน่อย`nผู้ช่วย:" `
  -n 256 --temp 0.7 --top-p 0.9

ทำไม prompt ก่อนหน้าถึงเป็นตัวเพี้ยน?
ตัวอักษรไทยเพี้ยนเพราะ encoding ตอน copy/paste ใน terminal ครับ
อันที่ผมให้ใหม่จะเป็นไทยปกติแล้ว และใช้ `n สำหรับขึ้นบรรทัด (PowerShell-friendly)

ถ้ายังไม่เจอไฟล์อีก ให้เช็ค path แบบชัวร์ 100%
รันใน PowerShell:
Test-Path "C:\octopus7BOpenThaiAuditor2\model\openthaigpt\openthaigpt1.5-7b-instruct.Q4_K_M.gguf"



ถ้าได้ True = path ถูก ต้องรันได้


ถ้า False = ชื่อไฟล์/โฟลเดอร์ไม่ตรง


แล้วให้ไล่ดูไฟล์จริงด้วย:
dir "C:\octopus7BOpenThaiAuditor2\model\openthaigpt\*.gguf"

คัดลอกชื่อไฟล์ที่แสดงออกมาไปใส่ใน -m (หรือ “ลากไฟล์ gguf” จาก Explorer มาวางใน terminal ได้เลย จะได้ path ถูกเป๊ะ)

ลองรันคำสั่งที่แก้ C:\ ให้ก่อนนะครับ น่าจะติดทันที ✅
ถ้ายังมี error ส่งผล Test-Path กับ dir *.gguf มา เดี๋ยวผมชี้ path ที่ถูกให้ตรง ๆ เลยครับ
>>>>>>> 4bc50ac (initial commit)
