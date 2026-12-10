from datetime import date, timedelta

HOOKS = ["Pernah mengalami {topic}?", "3 hal yang perlu kamu tahu tentang {topic}", "Kesalahan umum saat menghadapi {topic}", "Mulai dari langkah kecil: {topic}"]

def make_calendar(days: int, platforms: list[str], posts_per_week: int):
    interval = max(1, round(7 / posts_per_week))
    rows, day = [], date.today()
    for offset in range(days):
        if offset % interval == 0:
            rows.append({"date": (day + timedelta(days=offset)).isoformat(), "platform": platforms[len(rows) % len(platforms)] if platforms else "Instagram", "format": "Reels" if len(rows) % 2 == 0 else "Carousel", "topic": "Edukasi, cerita, atau solusi audiens", "hook": "Mulai dengan masalah yang paling dekat dengan audiens", "cta": "Ajak audiens menyimpan atau berdiskusi", "production_effort": "Sedang"})
    return rows

def make_script(topic: str, format: str, audience: str, objective: str, tone: str):
    if format.lower() == "carousel":
        return {"format": "Carousel", "objective": objective, "slides": [{"slide": 1, "role": "Cover", "copy": f"Hal penting tentang {topic}"}, {"slide": 2, "role": "Masalah", "copy": f"Mengapa {topic} sering terasa sulit?"}, {"slide": 3, "role": "Insight", "copy": "Pahami penyebab dan konteksnya terlebih dahulu."}, {"slide": 4, "role": "Solusi", "copy": "Pilih satu langkah kecil yang realistis untuk dicoba."}, {"slide": 5, "role": "CTA", "copy": "Simpan dan bagikan kepada yang membutuhkan."}], "visual_direction": "Gunakan satu ide utama per slide, hierarki jelas, dan kontras yang mudah dibaca.", "caption": f"{topic} bisa dimulai dari langkah sederhana. Apa pengalamanmu?"}
    return {"format": "Reels", "objective": objective, "duration_seconds": 30, "hook": HOOKS[0].format(topic=topic), "scenes": [{"time": "0-3s", "visual": "Tampilkan teks hook dan visual pendukung", "voiceover": HOOKS[0].format(topic=topic)}, {"time": "4-20s", "visual": "Jelaskan satu masalah dan dua poin inti", "voiceover": f"Jika audiensmu {audience or 'sedang mempelajari topik ini'}, berikan konteks singkat tentang {topic} dan contoh yang relevan."}, {"time": "21-30s", "visual": "Rangkuman dan CTA", "voiceover": "Mulai dari satu langkah yang realistis. Simpan konten ini untuk dicoba."}], "tone": tone, "caption": f"Kita bahas {topic} dengan cara yang sederhana dan realistis. Apa pendapatmu?"}

def analyze(items: list[dict]):
    totals = {k: sum(float(i.get(k, 0) or 0) for i in items) for k in ["reach", "impressions", "likes", "comments", "shares", "saves", "clicks"]}
    reach = totals["reach"]
    totals["engagement_rate_by_reach"] = round((totals["likes"] + totals["comments"] + totals["shares"] + totals["saves"]) / reach * 100, 2) if reach else None
    totals["save_rate_by_reach"] = round(totals["saves"] / reach * 100, 2) if reach else None
    totals["ctr_by_impressions"] = round(totals["clicks"] / totals["impressions"] * 100, 2) if totals["impressions"] else None
    totals["items_analyzed"] = len(items)
    return totals
