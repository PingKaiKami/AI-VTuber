import asyncio
import websockets
import json
import tts
import record
import emotion_guess
import chatgpt_api
import uuid
from playsound import playsound


async def authenticate(websocket):
    # 1. 請求 token
    await websocket.send(json.dumps({
        "apiName": "VTubeStudioPublicAPI",
        "apiVersion": "1.0",
        "requestID": "requestToken",
        "messageType": "AuthenticationTokenRequest",
        "data": {
            "pluginName": "My Plugin",
            "pluginDeveloper": "Kami"
        }
    }))
    token_response = await websocket.recv()
    token_data = json.loads(token_response)
    token = token_data.get("data", {}).get("authenticationToken", None)

    if not token:
        print("❌ Failed to get token")
        return False

    # 2. 使用 token 認證
    await websocket.send(json.dumps({
        "apiName": "VTubeStudioPublicAPI",
        "apiVersion": "1.0",
        "requestID": "authRequest",
        "messageType": "AuthenticationRequest",
        "data": {
            "pluginName": "My Plugin",
            "pluginDeveloper": "Kami",
            "authenticationToken": token
        }
    }))
    auth_response = await websocket.recv()
    auth_data = json.loads(auth_response)

    if auth_data["data"].get("authenticated"):
        print("✅ 認證成功")
        return True
    else:
        print("❌ 認證失敗")
        return False

async def change_expression(websocket, expression_file: str, active: bool = True):
    if not expression_file:
        return
    request_id = str(uuid.uuid4())
    await websocket.send(json.dumps({
        "apiName": "VTubeStudioPublicAPI",
        "apiVersion": "1.0",
        "messageType": "ExpressionActivationRequest",
        "requestID": request_id,
        "data": {
            "expressionFile": expression_file,
            "active": active
        }
    }))
    try:
        response = await websocket.recv()
        print(f"表情 {expression_file} 啟用結果: {response}")
    except websockets.exceptions.ConnectionClosedOK:
        print("連線正常關閉")
    except Exception as e:
        print(f"接收回應時發生錯誤: {e}")

#expression
#EyesLove.exp3.json
#EyesCry.exp3.json
#SignAngry.exp3.json
#SignShock.exp3.json

#motion
#Love.motion3.json
#Shock.motion3.json
async def switch_emotion(websocket, emotion: str):
    global last_emotion
    if last_emotion != "":
        await change_expression(websocket, last_emotion, False)

    if emotion == "joy":
        await change_expression(websocket, "EyesLove.exp3.json", True)
        last_emotion = "EyesLove.exp3.json"
    elif emotion == "sadness":
        await change_expression(websocket, "EyesCry.exp3.json", True)
        last_emotion = "EyesCry.exp3.json"
    elif emotion == "surprise":
        await change_expression(websocket, "SignShock.exp3.json", True)
        last_emotion = "SignShock.exp3.json"
    elif emotion == "anger":
        await change_expression(websocket, "SignAngry.exp3.json", True)
        last_emotion = "SignAngry.exp3.json"
    else:
        last_emotion = ""

last_emotion = ""

async def main():
    uri = "ws://localhost:8001"
    async with websockets.connect(uri) as websocket:
        authenticated = await authenticate(websocket)
        if authenticated:
            reply_history = []
            playsound(r'C:\Users\User\Python\AI_Vtuber\audio\first.wav') # blocking
            while True:
                record.record_wav("audio/test", duration=5)
                reply = chatgpt_api.get_answer()
                reply_history.append(reply)
                emotion = emotion_guess.get_emotion(reply)

                if emotion is None or reply is None:
                    break

                await switch_emotion(websocket, emotion)
                await asyncio.to_thread(tts.tts_play, reply, reply_history)

            await websocket.close()
            print("WebSocket 連線已關閉")
            
asyncio.run(main())