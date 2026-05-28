"""Enterprise WeChat (企业微信) push.

Note: WeCom requires the caller IP to be in the application's whitelist.
"""
from __future__ import annotations

import json
import time

from .. import config
from ..http import http_json

_token_cache = {"token": "", "expires": 0.0}


def _access_token() -> str:
    if _token_cache["token"] and _token_cache["expires"] > time.time() + 60:
        return _token_cache["token"]
    url = ("https://qyapi.weixin.qq.com/cgi-bin/gettoken"
           f"?corpid={config.WECOM_CORP_ID}&corpsecret={config.WECOM_SECRET}")
    data = http_json(url)
    if data.get("errcode") != 0:
        raise RuntimeError(f"WeCom token error: {data}")
    _token_cache["token"] = data["access_token"]
    _token_cache["expires"] = time.time() + data.get("expires_in", 7200)
    return data["access_token"]


def send(title: str, body: str) -> None:
    if not (config.WECOM_CORP_ID and config.WECOM_SECRET
            and config.WECOM_AGENT_ID and config.WECOM_TO_USER):
        raise RuntimeError("WeCom credentials incomplete")
    token = _access_token()
    url = f"https://qyapi.weixin.qq.com/cgi-bin/message/send?access_token={token}"
    payload = {
        "touser": config.WECOM_TO_USER,
        "msgtype": "text",
        "agentid": int(config.WECOM_AGENT_ID),
        "text": {"content": f"【{title}】\n\n{body}"},
        "safe": 0,
    }
    body_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    result = http_json(url, method="POST",
                       headers={"Content-Type": "application/json"},
                       body=body_bytes)
    if result.get("errcode") != 0:
        raise RuntimeError(f"WeCom send failed: {result}")
