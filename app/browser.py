import asyncio
from playwright.async_api import async_playwright, Page, Browser, BrowserContext

_playwright = None
_browser: Browser = None
_context: BrowserContext = None
_page: Page = None


async def init_browser():
    """Launch headless Chromium. Call once at agent startup."""
    global _playwright, _browser, _context, _page

    _playwright = await async_playwright().start()
    _browser = await _playwright.chromium.launch(
        headless=True,
        args=[
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--disable-blink-features=AutomationControlled",  # Anti-bot bypass
        ]
    )
    _context = await _browser.new_context(
        viewport={"width": 1280, "height": 800},
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        java_script_enabled=True,
    )
    _page = await _context.new_page()
    print("[Browser] Chromium headless started.")


async def close_browser():
    """Cleanup Playwright resources."""
    global _playwright, _browser
    if _browser:
        await _browser.close()
    if _playwright:
        await _playwright.stop()
    print("[Browser] Closed.")


# ─── Tool Functions ────────────────────────────────────────────────────────────

async def open_website(url: str) -> str:
    await _page.goto(url, wait_until="domcontentloaded", timeout=30000)
    title = await _page.title()
    return f"Opened: {url} | Title: {title}"


async def google_search(query: str) -> str:
    await _page.goto("https://www.google.com", wait_until="domcontentloaded")
    await _page.fill("input[name='q']", query)
    await _page.keyboard.press("Enter")
    await _page.wait_for_load_state("domcontentloaded")
    results = await _page.inner_text("#search") if await _page.query_selector("#search") else "No results found"
    return results[:1500]  # Cap output size


async def click(selector: str) -> str:
    try:
        await _page.click(selector, timeout=10000)
        await _page.wait_for_load_state("domcontentloaded")
        return f"Clicked: {selector}"
    except Exception as e:
        return f"Click failed on '{selector}': {e}"


async def type_text(selector: str, text: str) -> str:
    try:
        await _page.fill(selector, text)
        return f"Typed '{text}' into {selector}"
    except Exception as e:
        return f"Type failed on '{selector}': {e}"


async def wait(seconds: int) -> str:
    await asyncio.sleep(seconds)
    return f"Waited {seconds}s"


async def extract_text(selector: str) -> str:
    try:
        el = await _page.query_selector(selector)
        if el:
            text = await el.inner_text()
            return text[:2000]  # Cap output
        return f"Selector '{selector}' not found"
    except Exception as e:
        return f"Extract failed: {e}"


async def scroll(direction: str = "down") -> str:
    delta = 600 if direction == "down" else -600
    await _page.evaluate(f"window.scrollBy(0, {delta})")
    return f"Scrolled {direction}"


async def screenshot() -> str:
    path = "/tmp/agent_screenshot.png"
    await _page.screenshot(path=path)
    return f"Screenshot saved: {path}"


async def go_back() -> str:
    await _page.go_back(wait_until="domcontentloaded")
    return f"Navigated back to: {_page.url}"


# ─── Dispatcher ───────────────────────────────────────────────────────────────

TOOL_MAP = {
    "open_website": open_website,
    "google_search": google_search,
    "click": click,
    "type_text": type_text,
    "wait": wait,
    "extract_text": extract_text,
    "scroll": scroll,
    "screenshot": screenshot,
    "go_back": go_back,
}


async def execute_tool(action: dict) -> str:
    """
    Route action dict to correct browser tool.
    action = { "action": "click", "args": { "selector": "#btn" } }
    Returns observation string.
    """
    tool_name = action.get("action")
    args = action.get("args", {})

    if tool_name == "finish":
        return f"DONE: {action.get('result', '')}"

    fn = TOOL_MAP.get(tool_name)
    if not fn:
        return f"Unknown tool: {tool_name}"

    try:
        return await fn(**args)
    except TypeError as e:
        return f"Tool '{tool_name}' bad args {args}: {e}"
    except Exception as e:
        return f"Tool '{tool_name}' error: {e}"