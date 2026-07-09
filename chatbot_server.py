from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

FIREBASE_URL = os.environ.get("FIREBASE_URL")
FIREBASE_USERS_URL = FIREBASE_URL.replace("tokens.json", "users.json") if FIREBASE_URL else ""

@app.route('/api/register', methods=['POST'])
def register_user():
    req = request.get_json()
    user_id = req.get("userRequest", {}).get("user", {}).get("id", "unknown_user")
    utterance = req.get("userRequest", {}).get("utterance", "").strip()
    
    location = utterance
    nx, ny = "62", "126" # 기본값 송파
    if "강남" in location: nx, ny = "61", "126"
    elif "해운대" in location or "부산" in location: nx, ny = "97", "75"
    
    user_data = {
        "name": f"구독자_{user_id[:4]}",
        "location": location,
        "nx": nx,
        "ny": ny
    }
    
    try:
        requests.put(f"{FIREBASE_USERS_URL.replace('.json', '')}/{user_id}.json", json=user_data)
        res_text = f"📍 [{location}] 등록이 완료되었습니다!\n\n내일 아침부터 매일 지정된 시간에 맞춤 날씨 정보를 배달해 드릴게요. 🤖🌤️"
    except Exception as e:
        res_text = "앗, 메모장 오류가 발생했어요. 잠시 후 다시 입력해 주세요! 😭"

    response = {
        "version": "2.0",
        "template": {
            "outputs": [{"simpleText": {"text": res_text}}]
        }
    }
    return jsonify(response)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
