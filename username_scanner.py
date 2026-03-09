import sys
import json
import time
import datetime
import threading
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed


GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
RESET  = "\033[0m"

SITES = {
    "GitHub":          ("https://github.com/{}",                        200),
    "GitLab":          ("https://gitlab.com/{}",                        200),
    "Twitter/X":       ("https://twitter.com/{}",                       200),
    "Instagram":       ("https://www.instagram.com/{}/",                200),
    "TikTok":          ("https://www.tiktok.com/@{}",                   200),
    "YouTube":         ("https://www.youtube.com/@{}",                  200),
    "Reddit":          ("https://www.reddit.com/user/{}",               200),
    "Pinterest":       ("https://www.pinterest.com/{}/",                200),
    "Tumblr":          ("https://{}.tumblr.com",                        200),
    "Medium":          ("https://medium.com/@{}",                       200),
    "Dev.to":          ("https://dev.to/{}",                            200),
    "Hashnode":        ("https://hashnode.com/@{}",                     200),
    "HackerNews":      ("https://news.ycombinator.com/user?id={}",      200),
    "ProductHunt":     ("https://www.producthunt.com/@{}",              200),
    "Twitch":          ("https://www.twitch.tv/{}",                     200),
    "Steam":           ("https://steamcommunity.com/id/{}",             200),
    "Roblox":          ("https://www.roblox.com/user.aspx?username={}", 200),
    "Replit":          ("https://replit.com/@{}",                       200),
    "Codepen":         ("https://codepen.io/{}",                        200),
    "Kaggle":          ("https://www.kaggle.com/{}",                    200),
    "LeetCode":        ("https://leetcode.com/{}",                      200),
    "HackerRank":      ("https://www.hackerrank.com/{}",                200),
    "Codeforces":      ("https://codeforces.com/profile/{}",            200),
    "NPM":             ("https://www.npmjs.com/~{}",                    200),
    "PyPI":            ("https://pypi.org/user/{}/",                    200),
    "Behance":         ("https://www.behance.net/{}",                   200),
    "Dribbble":        ("https://dribbble.com/{}",                      200),
    "Flickr":          ("https://www.flickr.com/people/{}",             200),
    "500px":           ("https://500px.com/p/{}",                       200),
    "Unsplash":        ("https://unsplash.com/@{}",                     200),
    "Vimeo":           ("https://vimeo.com/{}",                         200),
    "SoundCloud":      ("https://soundcloud.com/{}",                    200),
    "Spotify":         ("https://open.spotify.com/user/{}",             200),
    "Last.fm":         ("https://www.last.fm/user/{}",                  200),
    "Bandcamp":        ("https://{}.bandcamp.com",                      200),
    "Patreon":         ("https://www.patreon.com/{}",                   200),
    "Ko-fi":           ("https://ko-fi.com/{}",                         200),
    "LinkedIn":        ("https://www.linkedin.com/in/{}",               200),
    "About.me":        ("https://about.me/{}",                          200),
    "Gravatar":        ("https://en.gravatar.com/{}",                   200),
    "Keybase":         ("https://keybase.io/{}",                        200),
    "Mastodon":        ("https://mastodon.social/@{}",                  200),
    "Telegram":        ("https://t.me/{}",                              200),
    "Discord":         ("https://discord.com/users/{}",                 200),
    "Slack":           ("https://{}.slack.com",                         200),
    "StackOverflow":   ("https://stackoverflow.com/users/{}",           200),
    "Quora":           ("https://www.quora.com/profile/{}",             200),
    "Goodreads":       ("https://www.goodreads.com/{}",                 200),
    "Duolingo":        ("https://www.duolingo.com/profile/{}",          200),
    "Chess.com":       ("https://www.chess.com/member/{}",              200),
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/120.0.0.0 Safari/537.36"
}

print_lock = threading.Lock()


def check_site(site_name, url_template, expected_status, username):
    url = url_template.format(username)
    try:
        resp = requests.get(url, headers=HEADERS, timeout=8, allow_redirects=True)
        found = resp.status_code == expected_status

  
        if found:
            body = resp.text.lower()
            not_found_hints = [
                "page not found", "user not found", "doesn't exist",
                "no user", "404", "account suspended", "this account",
                "sorry, this page", "profile not found"
            ]
            if any(hint in body for hint in not_found_hints):
                found = False

        return site_name, url, found, resp.status_code, None

    except requests.exceptions.Timeout:
        return site_name, url, False, None, "timeout"
    except requests.exceptions.ConnectionError:
        return site_name, url, False, None, "connection error"
    except Exception as e:
        return site_name, url, False, None, str(e)



def print_result(site_name, url, found, status, error, index, total):
    with print_lock:
        progress = f"{DIM}[{index}/{total}]{RESET}"
        if found:
            print(f"  {GREEN}✔  {BOLD}{site_name:<18}{RESET} {GREEN}{url}{RESET} {progress}")
        elif error:
            print(f"  {DIM}⚡  {site_name:<18} {error}{RESET} {progress}")
        else:
            print(f"  {RED}✘  {DIM}{site_name:<18}{RESET}{DIM} not found{RESET} {progress}")



def print_banner():
    print(f"""
{CYAN}{BOLD}
  ██████╗ ███████╗██╗███╗   ██╗████████╗
  ██╔══██╗██╔════╝██║████╗  ██║╚══██╔══╝
  ██║  ██║███████╗██║██╔██╗ ██║   ██║   
  ██║  ██║╚════██║██║██║╚██╗██║   ██║   
  ██████╔╝███████║██║██║ ╚████║   ██║   
  ╚═════╝ ╚══════╝╚═╝╚═╝  ╚═══╝   ╚═╝  
{RESET}{DIM}  Username Scanner — checks {len(SITES)} sites at once{RESET}
""")



def print_summary(username, found_sites, total, elapsed):
    print(f"\n  {'═'*50}")
    print(f"  {BOLD}📊 Results for: {CYAN}{username}{RESET}")
    print(f"  {'═'*50}")
    print(f"  ✅ Found on  : {GREEN}{BOLD}{len(found_sites)}{RESET} / {total} sites")
    print(f"  ⏱  Time taken: {elapsed:.2f}s")
    print(f"  {'═'*50}\n")

    if found_sites:
        print(f"  {BOLD}🔗 Active profiles:{RESET}\n")
        for name, url in sorted(found_sites, key=lambda x: x[0]):
            print(f"    {GREEN}▸{RESET} {BOLD}{name:<18}{RESET} {url}")
    else:
        print(f"  {YELLOW}  No profiles found for '{username}'{RESET}")

    print()



def save_report(username, found_sites, total, elapsed):
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"osint_{username}_{timestamp}.json"
    report = {
        "username":    username,
        "scanned_at":  datetime.datetime.now().isoformat(),
        "total_sites": total,
        "found_count": len(found_sites),
        "elapsed_sec": round(elapsed, 2),
        "profiles":    [{"site": n, "url": u} for n, u in sorted(found_sites)],
    }
    with open(filename, "w") as f:
        json.dump(report, f, indent=2)
    print(f"  {DIM}💾 Report saved → {filename}{RESET}\n")
    return filename



def scan(username):
    print_banner()
    print(f"  {BOLD}🔍 Scanning username:{RESET} {CYAN}{username}{RESET}")
    print(f"  {DIM}Checking {len(SITES)} sites with 20 threads...\n{RESET}")
    print(f"  {'─'*50}")

    found_sites = []
    total = len(SITES)
    done  = 0
    start = time.time()

    with ThreadPoolExecutor(max_workers=20) as executor:
        futures = {
            executor.submit(check_site, name, url, status, username): name
            for name, (url, status) in SITES.items()
        }
        for future in as_completed(futures):
            done += 1
            site_name, url, found, status, error = future.result()
            print_result(site_name, url, found, status, error, done, total)
            if found:
                found_sites.append((site_name, url))

    elapsed = time.time() - start
    print(f"\n  {'─'*50}")
    print_summary(username, found_sites, total, elapsed)
    save_report(username, found_sites, total, elapsed)

def main():
    if len(sys.argv) < 2:
        print(f"\n  {YELLOW}Usage:{RESET}  python username_scanner.py <username>")
        print(f"  {DIM}Example: python username_scanner.py elonmusk{RESET}\n")
        sys.exit(1)

    username = sys.argv[1].strip()
    if not username:
        print(f"  {RED}Error: username cannot be empty{RESET}")
        sys.exit(1)

    scan(username)

if __name__ == "__main__":
    main()