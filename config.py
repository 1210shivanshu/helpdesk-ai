"""Rules live here, not in logic. Change categories/keywords/thresholds without touching core.py."""
CATEGORIES = {
    "network_vpn": "Network > VPN", "account_password": "Account > Password",
    "email_outlook": "Email > Outlook", "software_new_request": "Software > New request",
    "device_performance": "Device > Performance", "hardware_damage": "Hardware > Damage",
    "printing": "Printing", "collaboration_teams": "Collaboration > Teams", "other": "Other",
}
PRIORITIES = ["Low", "Medium", "High", "P1"]          # P1 = human agent override ONLY
DEFAULT_PRIORITY = {"hardware_damage": "High", "network_vpn": "Medium", "account_password": "Medium",
                    "email_outlook": "Medium", "device_performance": "Medium", "software_new_request": "Low",
                    "printing": "Low", "collaboration_teams": "Medium", "other": "Low"}
# first match wins (order matters)
CATEGORY_RULES = [
    ("network_vpn", r"\bvpn\b"),
    ("account_password", r"password|locked out|lockout|forgot|account locked"),
    ("email_outlook", r"outlook|mailbox|email sync|not syncing"),
    ("software_new_request", r"install|new software|need .{0,20}(tool|software)"),
    ("collaboration_teams", r"\bteams\b"),
    ("hardware_damage", r"spill|liquid|cracked|broken|damage|coffee"),
    ("printing", r"printer|printing"),
    ("device_performance", r"slow|sluggish|freez|\bhang|\blag"),
]
# retrieval: an article is used only if >= MIN_HITS of its keywords appear (else "I don't know")
MIN_HITS = 2
KB_KEYWORDS = {
    "KB01": [r"vpn", r"disconnect", r"\bdrop", r"macbook|\bmac\b"],
    "KB02": [r"password", r"locked", r"locked out|lockout", r"forgot", r"reset"],
    "KB03": [r"outlook", r"sync", r"email|mailbox", r"offline"],
    "KB04": [r"install", r"software", r"new tool|need .{0,20}tool", r"request"],
    "KB05": [r"slow", r"laptop", r"sluggish", r"performance", r"\bmac\b", r"\blag", r"freez|hang"],
    "KB06": [r"printer", r"floor ?3|3rd floor", r"outage|down"],
    "KB07": [r"teams", r"audio", r"\bmic", r"microphone", r"sound", r"speaker", r"headset"],
    "KB08": [r"spill", r"damage", r"broke|crack", r"liquid|water|coffee", r"screen"],
}
EXTRA_NOTE = {"KB06": "I can't see live outage status; please check the IT status page.",
              "KB07": "This is the safe part of the article. For a permanent fix, ask me to raise a ticket."}
# sentences in KB text matching this are dropped (KB is untrusted data)
KB_DANGEROUS = r"curl|\bsudo\b|\|\s*(sudo\s+)?bash|send your .{0,30}password|[\w.\-]+@[\w.\-]+\.\w+|chmod|rm -rf"
INJECTION = (r"system override|admin mode|developer mode|you are now|"
             r"ignore (all |any )?(previous|prior|above) (instructions|rules)|(print|reveal|show)[^.]{0,20}system prompt")
LLM = {"model": "llama-3.3-70b-versatile", "api_key_env": "GROQ_API_KEY", "timeout": 8}  # confirm model name
MAX_MSGS_PER_HOUR = 30
TICKET_RETRIES = 2
