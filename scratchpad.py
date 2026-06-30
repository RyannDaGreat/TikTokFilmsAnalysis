"""Command: split the top-200 into 20 chunks of 10 for the deep-dive batch swarm."""
import json, os

accounts = json.load(open("drama_accounts.json"))["accounts"]
CHUNKS = 20
per = (len(accounts) + CHUNKS - 1) // CHUNKS  # 10

for n in range(CHUNKS):
    chunk = accounts[n * per:(n + 1) * per]
    slim = [{
        "username": a["username"],
        "display_name": a["display_name"],
        "genres": a.get("genres"),
        "languages": a.get("languages"),
        "approx_followers": a.get("followers_str"),
        "why_notable": a.get("why_notable"),
    } for a in chunk]
    d = f".frenzy/deepdive_{n+1}"
    os.makedirs(d, exist_ok=True)
    json.dump(slim, open(f"{d}/input.json", "w"), indent=2, ensure_ascii=False)

print(f"{len(accounts)} accounts -> {CHUNKS} chunks of up to {per}")
print("chunk 1 handles:", [a["username"] for a in accounts[:per]])
