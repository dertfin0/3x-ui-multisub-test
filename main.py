import requests, base64, fastapi, uvicorn, uuid, json

# Subpaths of each server
subpaths = [
    "https://fisrt.server.com:2096/sub/",
    "https://second.server.com:2096/sub/"
]

# Server panel settings
panels = [
    {
        "url": "https://first-panel.server.com:PORT/PANEL_WEBPATH_SECRET/panel/",
        "api-key": "FIRST_SERVER_API_KEY",
        "inbound-id": 2 # Inbound ID from panel
    },
    {
        "url": "https://second-panel.server.com:PORT/PANEL_WEBPATH_SECRET/panel/",
        "api-key": "SECOND_SERVER_API_KEY",
        "inbound-id": 7
    }
]

app = fastapi.FastAPI()

@app.get("/sub/{sub_name}", summary="Get a combined subscription from all servers")
def split_subs(sub_name: str):
    raw_subs = []
    for subpath in subpaths:
        req = requests.get(subpath + sub_name)
        raw_subs.append(
            base64.b64decode(req.content).decode()
        )

    result = "\n".join(raw_subs)

    return base64.b64encode(result.encode())

@app.get("/create/{subname}", summary="Create subscription user at all servers")
def create_user(subname: str):
    for panel in panels:
        req = requests.post(panel["url"] + "api/inbounds/addClient", headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {panel['api-key']}"
        }, json = {
            "id": panel["inbound-id"],
            "settings": json.dumps({
                "clients": [
                    {
                        "id": str(uuid.uuid4()),
                        "flow": "xtls-rprx-vision",
                        "email": subname,
                        "limitIp": 0,
                        "totalGB": 0,
                        "expiryTime": 0,
                        "tgId": "",
                        "subId": subname,
                        "comment": "",
                        "reset": 0,
                        "enable": True,
                        "alterId": 0,
                        "delayedStart": False
                    }
                ]
            })
        })


if __name__ == '__main__':
    uvicorn.run(app)