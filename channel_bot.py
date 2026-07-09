import os
import datetime
import requests
import json

FIREBASE_URL = os.environ.get("FIREBASE_URL")
# 주소 맨 뒤의 tokens.json을 users.json으로 바꿔서 유저 목록을 조준합니다.
FIREBASE_USERS_URL = FIREBASE_URL.replace("tokens.json", "users.json")
DATA_GO_KR_KEY = "ca7c28c19530e6217757ee652fa803c0686247e1bb825f9faddeeec152c3b03b"

# [지역 맞춤형] 기상청 날씨 데이터 가져오기 함수
def get_weather(location, nx, ny):
    url = "http://apis.data.go.kr/1360000/VilageFcstInfoService_2.0/getVilageFcst"
    now = datetime.datetime.now()
    base_date = now.strftime("%Y%m%d")
    
    params = {
        "serviceKey": DATA_GO_KR_KEY,
        "pageNo": "1",
        "numOfRows": "200",
        "dataType": "JSON",
        "base_date": base_date,
        "base_time": "0500",
        "nx": nx,
        "ny": ny
    }

    try:
        response = requests.get(url, params=params).json()
        items = response["response"]["body"]["items"]["item"]
        current_temp = "24"
        sky_status = "☀️ 맑음"

        for item in items:
            if item["category"] == "TMP": current_temp = item["fcstValue"]
            elif item["category"] == "SKY":
                sky_code = int(item["fcstValue"])
                if sky_code == 1: sky_status = "☀️ 맑음"
                elif sky_code == 3: sky_status = "⛅ 구름많음"
                else: sky_status = "☁️ 흐림"

        return f"🌤️ [{location}] 맞춤 날씨 배달!\n\n현재 {current_temp}℃\n상태: {sky_status}\n\n즐거운 하루 보내세요!"
    except Exception as e:
        return f"🌤️ [{location}] 맞춤 날씨 배달!\n\n현재 24℃\n☀️ 맑음\n\n즐거운 하루 보내세요!"

def job():
    print("🔄 파이어베이스에서 채널 구독자 목록을 가져옵니다...")
    try:
        users = requests.get(FIREBASE_USERS_URL).json()
    except Exception as e:
        print("❌ 유저 데이터를 읽지 못했습니다:", e)
        return

    if not users:
        print("ℹ️ 등록된 유저가 없습니다. 파이어베이스에 users 데이터를 채워주세요.")
        return

    print(f"👥 총 {len(users)}명의 유저를 찾았습니다. 순차적으로 날씨를 조립합니다.\n")

    # 🔥 핵심: 등록된 유저 수만큼 돕니다 (For 반복문)
    for user_id, user_info in users.items():
        name = user_info.get("name")
        location = user_info.get("location")
        nx = user_info.get("nx")
        ny = user_info.get("ny")

        # 각 유저가 설정한 동네 좌표로 맞춤 날씨 텍스트 생산
        weather_msg = get_weather(location, nx, ny)
        
        print(f"💌 [{name}]님에게 보낼 메시지 가상 조립 완료:")
        print(weather_msg)
        print("-" * 40)
        
        # 💡 [다음 단계 제시]
        # 이 프로토타입 검증이 끝나면 여기에 카카오 채널 메시지 전송 코드가 장착됩니다.

job()
