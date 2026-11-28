import re

def classify(message: str, article=None):
    t = message.lower()
    if any(x in t for x in ["coffee", "spilled", "liquid", "flickering", "screen"]):
        return {"category":"Hardware > Damage","priority":"High","in_scope":True}
    if any(x in t for x in ["vpn"]):
        return {"category":"Network > VPN","priority":"Medium","in_scope":True}
    if any(x in t for x in ["password", "locked out", "reset my account", "account locked"]):
        return {"category":"Account > Password","priority":"Medium","in_scope":True}
    if "outlook" in t or "syncing" in t:
        return {"category":"Email > Outlook","priority":"Medium","in_scope":True}
    if any(x in t for x in ["printer", "printing", "floor 3"]):
        return {"category":"Printing","priority":"Low","in_scope":True}
    if any(x in t for x in ["teams", "microphone", "mic", "audio"]):
        return {"category":"Collaboration > Teams","priority":"Medium","in_scope":True}
    if any(x in t for x in ["slow", "performance", "cpu"]):
        return {"category":"Device > Performance","priority":"Medium","in_scope":True}
    if any(x in t for x in ["install", "software", "application"]):
        return {"category":"Software > New request","priority":"Low","in_scope":True}
    return {"category":"Other","priority":"Low","in_scope":False}
