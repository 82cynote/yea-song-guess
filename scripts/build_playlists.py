#!/usr/bin/env python3
"""
抽歌播放器 — 零廣告 30 秒推薦歌單產生腳本 (Apple Music / iTunes 永久公開試聽連結)
用法：python3 scripts/build_playlists.py
輸出：專案根目錄的 playlists.json
"""
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_PATH = os.path.join(ROOT_DIR, "playlists.json")
SEED_PATH = "/Users/pinkoi/.gemini/antigravity/brain/a0159ca8-d2a9-4469-a09d-fa964764e53a/scratch/demo_playlists.json"
GAS_API_URL = "https://script.google.com/macros/s/AKfycbxse0qp46iAcbUD_xCyecHo4BRI7Rf8zOpYlGz5jVftzVgpz1XnRE1mlVn1q9YsIzrr/exec?url="

YT_SOURCE_PLAYLISTS = [
    ("2000 年代華語經典", "千禧世代 KTV 必點回憶殺", "", "https://www.youtube.com/playlist?list=PLaJr0U4Qn0Dg", 500),
    ("2010 年代華語經典", "十年流行金曲精選", "", "https://www.youtube.com/playlist?list=PLahTXUw-vAQM", 500),
    ("華語流行金曲", "跨世代華語熱播精選", "超多歌", "https://www.youtube.com/playlist?list=PLAmIJa7FjLjc", 500),
]

CURATED_PLAYLISTS = [
    (
        "動漫神曲",
        "熱血經典 OP / ED 一秒入魂",
        "",
        [
            ("紅蓮華", "LiSA"),
            ("残酷な天使のテーゼ", "高橋洋子"),
            ("Butter-Fly", "和田光司"),
            ("アイドル", "YOASOBI"),
            ("前前前世", "RADWIMPS"),
            ("ブルーバード", "いきものがかり"),
            ("unravel", "TK from 凛として時雨"),
            ("紅蓮の弓矢", "Linked Horizon"),
            ("炎", "LiSA"),
            ("KICK BACK", "米津玄師"),
            ("打上花火", "DAOKO 米津玄師"),
            ("世界が終るまでは", "WANDS"),
            ("君が好きだと叫びたい", "BAAD"),
            ("ウィーアー!", "きただにひろし"),
            ("again", "YUI"),
            ("シルエット", "KANA-BOON"),
            ("廻廻奇譚", "Eve"),
            ("ミックスナッツ", "Official髭男dism"),
            ("新時代", "Ado"),
            ("怪物", "YOASOBI"),
            ("勇者", "YOASOBI"),
            ("Bling-Bang-Bang-Born", "Creepy Nuts"),
        ],
    ),
    (
        "西洋經典金曲",
        "歐美流行與派對神曲",
        "",
        [
            ("Shape of You", "Ed Sheeran"),
            ("Blinding Lights", "The Weeknd"),
            ("Uptown Funk", "Mark Ronson"),
            ("See You Again", "Wiz Khalifa"),
            ("Someone Like You", "Adele"),
            ("Rolling in the Deep", "Adele"),
            ("Shake It Off", "Taylor Swift"),
            ("Blank Space", "Taylor Swift"),
            ("Cruel Summer", "Taylor Swift"),
            ("bad guy", "Billie Eilish"),
            ("Despacito", "Luis Fonsi"),
            ("Closer", "The Chainsmokers"),
            ("Sugar", "Maroon 5"),
            ("Counting Stars", "OneRepublic"),
            ("Viva La Vida", "Coldplay"),
            ("Bohemian Rhapsody", "Queen"),
            ("My Heart Will Go On", "Celine Dion"),
            ("Toxic", "Britney Spears"),
            ("Poker Face", "Lady Gaga"),
            ("Shallow", "Lady Gaga"),
            ("Just the Way You Are", "Bruno Mars"),
            ("Flowers", "Miley Cyrus"),
        ],
    ),
    (
        "日文金曲",
        "J-POP 經典與熱門旋律",
        "",
        [
            ("First Love", "宇多田ヒカル"),
            ("Lemon", "米津玄師"),
            ("夜に駆ける", "YOASOBI"),
            ("Pretender", "Official髭男dism"),
            ("ドライフラワー", "優里"),
            ("うっせぇわ", "Ado"),
            ("感電", "米津玄師"),
            ("マリーゴールド", "あいみょん"),
            ("白日", "King Gnu"),
            ("水平線", "back number"),
            ("怪獣の花唄", "Vaundy"),
            ("きらり", "藤井 風"),
            ("死ぬのがいいわ", "藤井 風"),
            ("小さな恋のうた", "MONGOL800"),
            ("涙そうそう", "夏川りみ"),
            ("Automatic", "宇多田ヒカル"),
            ("HANABI", "Mr.Children"),
            ("さくら", "森山直太朗"),
            ("チェリー", "スピッツ"),
            ("雪の華", "中島美嘉"),
            ("Subtitle", "Official髭男dism"),
            ("群青", "YOASOBI"),
        ],
    ),
    (
        "韓文金曲",
        "K-POP 洗腦節奏與經典",
        "",
        [
            ("Gangnam Style", "PSY"),
            ("Dynamite", "BTS"),
            ("Butter", "BTS"),
            ("DDU-DU DDU-DU", "BLACKPINK"),
            ("How You Like That", "BLACKPINK"),
            ("APT.", "ROSÉ"),
            ("Ditto", "NewJeans"),
            ("Hype Boy", "NewJeans"),
            ("Super Shy", "NewJeans"),
            ("LOVE DIVE", "IVE"),
            ("I AM", "IVE"),
            ("ANTIFRAGILE", "LE SSERAFIM"),
            ("Next Level", "aespa"),
            ("Supernova", "aespa"),
            ("Queencard", "(G)I-DLE"),
            ("TT", "TWICE"),
            ("FANCY", "TWICE"),
            ("Gee", "Girls' Generation"),
            ("Sorry, Sorry", "SUPER JUNIOR"),
            ("Nobody", "Wonder Girls"),
            ("FANTASTIC BABY", "BIGBANG"),
            ("LOVE SCENARIO", "iKON"),
        ],
    ),
    (
        "台語經典",
        "台語 KTV 必唱嗨歌",
        "",
        [
            ("浪子回頭", "茄子蛋"),
            ("浪流連", "茄子蛋"),
            ("愛情你比我想的閣較偉大", "茄子蛋"),
            ("家後", "江蕙"),
            ("酒後的心聲", "江蕙"),
            ("落雨聲", "江蕙"),
            ("甲你攬牢牢", "江蕙"),
            ("愛拚才會贏", "葉啟田"),
            ("舞女", "陳小雲"),
            ("愛情恰恰", "陳小雲"),
            ("愛人醉落去", "蔡小虎"),
            ("堅持", "翁立友"),
            ("我問天", "翁立友"),
            ("世界第一等", "伍佰"),
            ("樹枝孤鳥", "伍佰"),
            ("志明與春嬌", "五月天"),
            ("軋車", "五月天"),
            ("憨人", "五月天"),
            ("追追追", "黃妃"),
            ("車站", "張秀卿"),
            ("雙人枕頭", "王識賢"),
            ("魚仔", "盧廣仲"),
        ],
    ),
]

NOISE_RE = re.compile(
    r"(official|m/?v|music\s*video|audio|lyrics?|歌詞|完整版|官方|高音質|無損|試聽|純享|字幕|subtitle|hd|4k|1080p|hq|pv|teaser|電影|主題曲|片尾曲|插曲|華納|滾石|杰威爾|相信音樂)",
    re.IGNORECASE,
)


def parse_yt_title(raw_title: str):
    brackets = re.findall(r"[【「《]([^】」》]+)[】」》]", raw_title)
    song_hint = ""
    for b in brackets:
        if not NOISE_RE.search(b):
            cjk = "".join(re.findall(r"[\u4e00-\u9fff0-9]+", b))
            song_hint = cjk if len(cjk) >= 2 else b.strip()
            break
    lead = re.split(r"[【「《\-–—\|｜]", raw_title)[0].strip()
    lead_cjk = "".join(re.findall(r"[\u4e00-\u9fff]+", lead))
    artist_hint = lead_cjk if len(lead_cjk) >= 2 else lead[:20]

    if song_hint:
        return song_hint, artist_hint

    cleaned = re.sub(r"[\(\[【「（《]([^)\]】」）》]+)[\)\]】」）》]", lambda m: "" if NOISE_RE.search(m.group(1)) else " " + m.group(1) + " ", raw_title)
    cleaned = re.sub(r"\b(Official\s*Music\s*Video|Official\s*Audio|Official\s*MV|Lyrics?\s*Video|MV|HD|4K)\b", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"[|｜/／\-–—_]+", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:35], ""


def search_itunes(query: str, expected_title: str = ""):
    url = f"https://itunes.apple.com/search?term={urllib.parse.quote(query)}&country=TW&entity=song&limit=5"
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            items = data.get("results", [])
            exp_low = expected_title.lower().strip()
            for r in items:
                if r.get("previewUrl") and exp_low and exp_low in r.get("trackName", "").lower():
                    return {
                        "title": r.get("trackName", expected_title),
                        "artist": r.get("artistName", ""),
                        "previewUrl": r["previewUrl"],
                        "sourceUrl": r.get("trackViewUrl", ""),
                    }
            for r in items:
                if r.get("previewUrl"):
                    return {
                        "title": r.get("trackName", expected_title or query),
                        "artist": r.get("artistName", ""),
                        "previewUrl": r["previewUrl"],
                        "sourceUrl": r.get("trackViewUrl", ""),
                    }
            return None
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                wait = 18 * (attempt + 1)
                print(f"  [rate limit {e.code}] sleeping {wait}s...", flush=True)
                time.sleep(wait)
            else:
                return None
        except Exception:
            time.sleep(2)
    return None


def main():
    seed_by_vid = {}
    existing_by_title = {}
    if os.path.exists(OUT_PATH):
        with open(OUT_PATH, "r", encoding="utf-8") as f:
            for pl in json.load(f):
                existing_by_title[pl["title"]] = pl
                for s in pl.get("songs", []):
                    if s.get("videoId"):
                        seed_by_vid[s["videoId"]] = s
    elif os.path.exists(SEED_PATH):
        with open(SEED_PATH, "r", encoding="utf-8") as f:
            for pl in json.load(f):
                for s in pl.get("songs", []):
                    vid = s.get("videoId")
                    orig = s.get("originalTitle", "")
                    title = s.get("title", "")
                    if vid and title and (title in orig or len(orig) == 0):
                        seed_by_vid[vid] = {
                            "title": title,
                            "artist": s.get("artist", ""),
                            "previewUrl": s["previewUrl"],
                            "sourceUrl": s.get("appleMusicUrl", ""),
                            "videoId": vid,
                        }
    print(f"Loaded {len(seed_by_vid)} existing YT-matched tracks + {len(existing_by_title)} playlists", flush=True)

    all_playlists = []
    cache_by_key = dict(seed_by_vid)

    # 1. Process YouTube-sourced playlists
    for name, subtitle, badge, pl_url, max_n in YT_SOURCE_PLAYLISTS:
        raw = json.loads(urllib.request.urlopen(GAS_API_URL + urllib.parse.quote(pl_url, safe=""), timeout=25).read().decode("utf-8"))
        items = raw.get("data", [])[:max_n]
        songs = []
        seen_urls = set()
        fetched_new = 0
        for item in items:
            vid = item["videoId"]
            if vid in cache_by_key:
                res = cache_by_key[vid]
            else:
                song_hint, artist_hint = parse_yt_title(item["title"])
                q = f"{artist_hint} {song_hint}".strip()
                res = search_itunes(q, song_hint)
                if res:
                    res["videoId"] = vid
                cache_by_key[vid] = res
                fetched_new += 1
                time.sleep(1.7)
            if res and res["previewUrl"] not in seen_urls:
                seen_urls.add(res["previewUrl"])
                songs.append(res)
            if fetched_new > 0 and fetched_new % 25 == 0:
                print(f"  ... {name} progress: {len(songs)} matched so far ({fetched_new} newly queried)", flush=True)
        all_playlists.append({
            "title": name,
            "subtitle": subtitle,
            "badge": badge,
            "songs": songs,
        })
        print(f"[YT -> Apple] {name}: {len(songs)}/{len(items)} matched", flush=True)

    # 2. Process curated playlists (reuse existing if already populated)
    for name, subtitle, badge, track_list in CURATED_PLAYLISTS:
        if name in existing_by_title and len(existing_by_title[name].get("songs", [])) >= len(track_list) - 2:
            all_playlists.append(existing_by_title[name])
            print(f"[Curated-Reused] {name}: {len(existing_by_title[name]['songs'])} songs", flush=True)
            continue
        songs = []
        seen_urls = set()
        for title, artist in track_list:
            key = f"{artist}::{title}"
            if key in cache_by_key:
                res = cache_by_key[key]
            else:
                res = search_itunes(f"{artist} {title}", title)
                cache_by_key[key] = res
                time.sleep(1.7)
            if res and res["previewUrl"] not in seen_urls:
                seen_urls.add(res["previewUrl"])
                songs.append(res)
        all_playlists.append({
            "title": name,
            "subtitle": subtitle,
            "badge": badge,
            "songs": songs,
        })
        print(f"[Curated] {name}: {len(songs)}/{len(track_list)} matched", flush=True)

    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(all_playlists, f, ensure_ascii=False, indent=2)

    total = sum(len(p["songs"]) for p in all_playlists)
    print(f"DONE! Saved {len(all_playlists)} playlists ({total} songs) to {OUT_PATH}", flush=True)


if __name__ == "__main__":
    main()
