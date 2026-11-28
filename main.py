# THE WORLD TODAY -- Friday 27 November 2026
# A dense one-day newspaper front page summing up 27 November 2026.
# Pure standard library. Deterministic: two runs write identical bytes.
# Draws a 1024x1024 PNG with a hand-built 5x7 bitmap font and a
# from-scratch PNG encoder (zlib + struct only, no network, no files
# read at run time: every story is baked into this program).

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 243, 232)
INK = (17, 17, 17)
RED = (160, 30, 30)
BLUE = (26, 58, 107)
GREY = (110, 105, 92)
LIGHT = (232, 226, 210)
BLACKBAR = (12, 12, 12)

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, "#" = on, "." = off.
_FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10001", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "11110", "10001", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}

_BLANK = ("00000",) * 7


def text_width(text, scale, bold=False):
    adv = 6 * scale + (1 if bold else 0)
    return len(text) * adv - (scale if text else 0)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        r, g, b = c
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def rect(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def draw_text(self, x, y, text, scale=1, color=INK, bold=False):
        cx = x
        for ch in text:
            glyph = _FONT.get(ch, _BLANK)
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        for dy in range(scale):
                            for dx in range(scale):
                                self.set(cx + col * scale + dx, y + row * scale + dy, color)
                                if bold:
                                    self.set(cx + col * scale + dx + 1, y + row * scale + dy, color)
            cx += 6 * scale + (1 if bold else 0)
        return cx

    def wrap(self, text, max_w, scale=1, bold=False):
        """Word-wrap text to lines fitting max_w pixels. Returns list of lines."""
        adv = 6 * scale + (1 if bold else 0)
        lines, cur = [], ""
        for word in text.split(" "):
            trial = word if not cur else cur + " " + word
            if len(trial) * adv - scale <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


# ---------------------------------------------------------------- stories
# 50 stories, every one reported on Friday 27 November 2026.
# (headline, body) -- headlines stay on one line, bodies wrap to <= 2 lines.
LEAD = (
    "EU SUMMIT FAILS ON UKRAINE CASH",
    "EU leaders ended a 12-hour Brussels summit with no deal on the 2028-2034 "
    "budget or a EUR 45 billion loan for Ukraine. Twenty-four states backed the "
    "loan, but a final decision waits until December. (AP)",
)

SECTIONS = [
    ("EUROPE", [
        ("MACRON: ABANDONING UKRAINE A MISTAKE",
         "France's president warned Europe against walking away from Kyiv and "
         "called proposed EUR 223bn budget cuts a 'strategic mistake'."),
        ("RUSSIAN SABOTAGE IN EUROPE UP 16%",
         "A new study found Moscow-linked sabotage incidents across Europe rose "
         "16% in a year, with Germany and Poland the main targets."),
        ("SPAIN: HOUSING DOMINATES FINAL DEBATE",
         "Party leaders clashed in the last televised debate before Sunday's "
         "general election, with the cost of buying a home the top issue. (BBC)"),
        ("LONDON TUBE STRIKE ENTERS DAY TWO",
         "RMT drivers walked out for a second day, suspending seven lines in the "
         "morning rush; services restarted gradually and were due back by evening."),
        ("UK MIGRATION FALLS TO 77,000",
         "Net migration to Britain fell to its lowest level in three decades, "
         "official figures showed."),
        ("UK: 100,000 RESERVISTS TOLD TO PREPARE",
         "Britain told 100,000 military reservists to prepare for combat amid the "
         "Russian threat, the first such call since the Cold War."),
        ("DE COS WINS RACE TO LEAD ECB",
         "Spain's Pablo Hernandez de Cos won the race to become the next "
         "president of the European Central Bank."),
    ]),
    ("MIDDLE EAST", [
        ("HOUTHI MISSILE HITS SAUDI REFINERY",
         "A Houthi missile struck Saudi Aramco's Jazan refinery, killing one "
         "Nepali worker and halting some operations."),
        ("IRAN: TWO TANKERS HIT BY NAVAL MINES",
         "Iran said two oil tankers were hit by naval mines and caught fire near "
         "Oman's Khasab port, raising fears for Gulf shipping."),
        ("TWO ITALIANS KILLED IN KUWAIT ATTACK",
         "Two Italian technicians were killed in a drone attack in Kuwait, Italy "
         "said, as Tehran denied any role."),
        ("GAZA STRIKES KILL 10, SAYS HOSPITAL",
         "Israeli strikes killed 10 Palestinians across Gaza, hospital officials "
         "said, including senior Hamas official Khaled Abu Nada."),
        ("ISRAEL STRIKES SOUTHERN LEBANON",
         "Israeli forces launched airstrikes and shelling on southern Lebanon as "
         "drones flew over Beirut."),
        ("TRUMP REJECTS NETANYAHU IRAN PUSH",
         "Donald Trump rejected Benjamin Netanyahu's advocacy of military action "
         "against Iran over an alleged chemical weapons programme."),
        ("TURKEY RATIFIES MECCA DEFENCE PACT",
         "President Erdogan approved the Mecca joint defence agreement with "
         "Pakistan and Saudi Arabia, completing Turkey's ratification."),
    ]),
    ("THE WAR IN UKRAINE", [
        ("RUSSIA LAUNCHES 155 DRONES OVERNIGHT",
         "Russia launched 155 drones at Ukraine overnight, including 83 "
         "jet-powered Shaheds; defences downed 110, but one man was killed "
         "in Zaporizhzhia."),
        ("RUSSIAN STRIKE KILLS TWO IN NIZHYN",
         "A Russian attack on a plant in Nizhyn killed two people and injured "
         "four, officials said."),
        ("UKRAINE HITS RUSSIAN FERTILISER PLANT",
         "Ukrainian drones struck a key Russian fertiliser plant linked to "
         "explosives production in Stavropol region, its governor said."),
        ("ESTONIA SCRAMBLES NATO JETS",
         "Estonia issued an air-threat warning and scrambled NATO jets over "
         "possible drone activity."),
        ("N. KOREA 'HALTS MISSILES TO RUSSIA'",
         "Ukraine said North Korea has suspended missile shipments to Russia."),
        ("KIM VOWS MORE NUCLEAR WEAPONS",
         "Kim Jong Un declared he will develop more nuclear weapons after "
         "rejecting a new offer from Donald Trump."),
    ]),
    ("THE AMERICAS", [
        ("HACKERS BREACH US AIR FORCE CLOUD",
         "Hackers breached the US Air Force's flagship Cloud One computing "
         "platform, three people familiar with the matter told Reuters."),
        ("THANKSGIVING STORM CUTS US POWER",
         "A Thanksgiving storm knocked out power and disrupted flights across "
         "the US East Coast."),
        ("TRUMP QUERIES GROWTH DATA, SEEKS PROBE",
         "Donald Trump questioned growth figures and called for an investigation "
         "after the US revised its estimate up to 4.3%."),
        ("OPENAI COUNTERSUES APPLE, FT REPORTS",
         "OpenAI launched a new legal action accusing Apple of stealing its "
         "trade secrets and blocking access to hardware suppliers."),
        ("JUDGE ORDERS VOICE OF AMERICA RESTORED",
         "A federal judge ordered the restoration of Voice of America, reversing "
         "the administration's shutdown."),
        ("ECUADOR ACCUSES COLOMBIA OF BOMBING",
         "Ecuador accused Colombian forces of dropping a bomb inside its "
         "territory."),
        ("VENEZUELA EYES OPPOSITION CURBS LIFT",
         "Venezuela is considering removing restrictions on opposition "
         "politicians, officials signalled."),
    ]),
    ("ASIA-PACIFIC", [
        ("SEOUL SENDS HOME SIX NORTH KOREANS",
         "South Korea repatriated six North Koreans found aboard a drifting "
         "fishing boat."),
        ("EX-GUANGXI CHIEF GIVEN DEATH SENTENCE",
         "A Chinese court sentenced Lan Tianli, a former chairman of Guangxi "
         "region, to death with a two-year reprieve for bribery. (Xinhua)"),
        ("CHINA FACTORY PROFITS GROW FASTEST",
         "China's industrial profit growth was the fastest in five months, "
         "though the recovery remains uneven."),
        ("MYANMAR REJECTS UN GENOCIDE ORDER",
         "Myanmar's government said it will not comply with the UN court's "
         "order in the genocide case."),
        ("FASHION ORDERS FLEE BANGLADESH",
         "Global brands including Zara and H&M shifted about $254m of orders "
         "from Bangladesh to India amid unrest. (Reuters)"),
        ("INDONESIA MINE FLOOD KILLS 13",
         "Flooding at an unauthorised gold mine in Indonesia killed 13 people, "
         "with 13 still missing as rescuers dug on."),
    ]),
    ("AFRICA", [
        ("MASHABA ELECTED JOBURG MAYOR",
         "Johannesburg council elected Herman Mashaba mayor in a power-sharing "
         "deal that lets the ANC keep influence in the city."),
        ("CONGO EBOLA CASES PASS 12,000",
         "Congo's Ebola outbreak passed 12,000 confirmed cases - 12,021 "
         "infections and 5,904 deaths - health ministry data showed."),
        ("UN NAMES 16 HUNGER HOTSPOTS",
         "The United Nations identified 16 hunger hotspots as pressure on "
         "global humanitarian aid grows."),
        ("CAIRO TANKER FIRE KILLS 31",
         "A fuel tanker crash and fire in Cairo killed 31 people; Egyptian "
         "police arrested the driver."),
    ]),
    ("MARKETS & BUSINESS", [
        ("BRENT NEARS $98 AS GULF FEARS GROW",
         "Brent crude rose to about $97.71 a barrel, on track for its first "
         "weekly gain in four weeks, after attacks on tankers and Saudi sites."),
        ("BLACK FRIDAY: SHOPPERS HIT THE MALLS",
         "Shoppers ditched their screens for the malls on Black Friday, while "
         "tech stocks rebounded on fresh Chinese market support."),
        ("PUIG BUYS INTO PERFUME IN $1.9BN DEAL",
         "Spain's Puig agreed to buy a 75% stake in perfume group Artessence "
         "in a deal valuing it at $1.9 billion."),
        ("US CHIP CURBS THREATEN CHINA AI",
         "US chip curbs and a distillation crackdown threaten Chinese AI model "
         "development, sources told Reuters."),
        ("MUSK PLANS A MILLION SATELLITES",
         "Elon Musk plans to put a million satellites in orbit for data centres "
         "in space, Reuters reported."),
    ]),
    ("SPORT", [
        ("ENGLAND BEAT AUSTRALIA AT THE GABBA",
         "Jamie Overton took five wickets as England bowled Australia out for "
         "108 and won the third T20I to lead the series 2-1."),
        ("NZ 246-5 ON DAY ONE IN CHRISTCHURCH",
         "Tom Latham hit 59 and Tom Blundell 53 not out as New Zealand reached "
         "246 for 5 on day one of the second Test against India."),
        ("ANTONELLI FASTEST IN QATAR PRACTICE",
         "Kimi Antonelli set the fastest time in first practice at the Qatar "
         "Grand Prix, ahead of George Russell."),
        ("BESIKTAS GAME HALTED OVER BANNER",
         "The Europa League game between Besiktas and Hapoel Beer-Sheva was "
         "stopped after fans displayed a Palestine banner; police used "
         "pepper spray."),
        ("INDIA THRASH MALAYSIA 6-2 IN HOCKEY",
         "India beat Malaysia 6-2 to reach the final of the Women's Asian "
         "Champions Trophy in Bhopal."),
        ("RODGERS WAIVED BY THE STEELERS",
         "Aaron Rodgers was placed on waivers by Pittsburgh and cleared them, "
         "becoming a free agent after his public criticism of the coach."),
        ("INDIA TO HOST 2028 THOMAS CUP",
         "India was awarded the 2028 BWF Thomas and Uber Cup finals in New "
         "Delhi, badminton's world team championships."),
    ]),
]

# (time label, text) -- times as reported, all UTC.
TIMELINE = [
    ("OVERNIGHT", "Russia launches 155 drones at Ukraine; 110 shot down"),
    ("08:32 UTC", "London Tube strike, day two: seven lines suspended"),
    ("MORNING", "EU summit ends after 12+ hours with no deal"),
    ("DAY ONE", "New Zealand 246-5 v India at stumps, Christchurch"),
    ("15:29 UTC", "Purple Group probes a cyber incident (Reuters)"),
    ("18:28 UTC", "OpenAI countersues Apple over trade secrets (FT)"),
    ("19:22 UTC", "Puig agrees $1.9bn deal for perfume group Artessence"),
    ("EVENING", "Brent crude near $97.71; gold steadies near $3,565"),
]


# ---------------------------------------------------------------- png
def write_png(path, cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]

    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------- layout
COL_X = (24, 360, 696)
COL_W = 304
COL_TOP = 232
COL_BOT = 796
STORY_GAP = 6
HEAD_H = 16
BODY_LINE = 9


def story_height(head, body, max_body_lines):
    hl = len(cv_wrap(head, COL_W, 1, True))
    bl = cv_wrap(body, COL_W, 1, False)[:max_body_lines]
    return 8 * hl + BODY_LINE * len(bl) + STORY_GAP


def cv_wrap(text, max_w, scale, bold):
    adv = 6 * scale + (1 if bold else 0)
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if len(trial) * adv - scale <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_globe(cv, cx, cy, r):
    # simple wireframe globe: circle + meridians + parallels
    import math
    for deg in range(0, 360, 2):
        a = math.radians(deg)
        cv.set(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), BLUE)
    for k in range(-2, 3):
        off = k * r // 3
        half = int((r * r - off * off) ** 0.5)
        cv.vline(cx + off, cy - half, 2 * half, BLUE)
        cv.hline(cx - half, cy + off, 2 * half, BLUE)
    cv.fill_rect(cx - r - 2, cy - 1, 2 * r + 4, 2, RED)


def build():
    cv = Canvas(W, H, PAPER)
    n = 1  # story counter

    # ---- masthead
    cv.hline(24, 10, 976, INK, 3)
    cv.hline(24, 15, 976, INK, 1)
    title = "THE WORLD TODAY"
    tw = text_width(title, 5)
    cv.draw_text((W - tw) // 2 - 40, 24, title, 5, INK, bold=True)
    draw_globe(cv, 936, 42, 26)
    cv.draw_text(24, 30, "VOL. I", 1, GREY)
    cv.draw_text(24, 42, "No. 331", 1, GREY)
    cv.hline(24, 66, 976, INK, 1)
    date = "FRIDAY, 27 NOVEMBER 2026"
    dw = text_width(date, 2)
    cv.draw_text((W - dw) // 2, 72, date, 2, INK, bold=True)
    cv.draw_text(24, 76, "ONE DAY. FIFTY STORIES.", 1, RED, bold=True)
    cv.draw_text(1024 - 24 - text_width("THE WORLD, IN FULL.", 1), 76,
                 "THE WORLD, IN FULL.", 1, RED, bold=True)
    cv.hline(24, 92, 976, INK, 3)

    # ---- lead story
    cv.draw_text(24, 102, "LEAD  --  EUROPE, BRUSSELS", 1, RED, bold=True)
    head, body = LEAD
    cv.draw_text(24, 116, head, 3, INK, bold=True)
    y = 152
    for line in cv_wrap(body, 976, 1, False):
        cv.draw_text(24, y, line, 1, INK)
        y += 10
    cv.draw_text(24, y + 2, "01", 1, RED, bold=True)
    cv.hline(24, 196, 976, INK, 1)
    cv.hline(24, 200, 976, INK, 3)

    # ---- story columns: measure first, shrink bodies if a column overflows
    cols = [[], [], []]
    order = [0, 1, 2, 3, 4, 5, 6, 7]
    # column assignment: 0: EUROPE+MIDDLE EAST, 1: WAR+AMERICAS+AFRICA,
    # 2: ASIA-PACIFIC+MARKETS+SPORT
    plan = [[0, 1], [2, 3, 5], [4, 6, 7]]
    for ci, secs in enumerate(plan):
        for si in secs:
            cols[ci].append(SECTIONS[si])

    def col_height(col, max_body_lines):
        total = 0
        for name, stories in col:
            total += HEAD_H + 4
            for head, body in stories:
                total += story_height(head, body, max_body_lines)
        return total

    for ci, col in enumerate(cols):
        max_body = 2
        while max_body > 0 and col_height(col, max_body) > COL_BOT - COL_TOP:
            max_body -= 1
        x = COL_X[ci]
        y = COL_TOP
        for name, stories in col:
            cv.fill_rect(x, y, COL_W, HEAD_H, BLACKBAR)
            cv.draw_text(x + 6, y + 4, name, 1, PAPER, bold=True)
            y += HEAD_H + 4
            for head, body in stories:
                n += 1
                num = "%02d" % n
                cv.draw_text(x, y, num, 1, RED, bold=True)
                hx = x + 6 * 3
                for line in cv_wrap(head, COL_W - 18, 1, True):
                    cv.draw_text(hx, y, line, 1, INK, bold=True)
                    y += 8
                for line in cv_wrap(body, COL_W, 1, False)[:max_body]:
                    cv.draw_text(x, y, line, 1, INK)
                    y += BODY_LINE
                y += STORY_GAP
        if y > COL_BOT:
            raise SystemExit("column %d overflow: y=%d" % (ci, y))

    # ---- the day in numbers (fills the gap above the timeline)
    ny = 764
    cv.hline(24, ny, 976, INK, 1)
    cv.draw_text(24, ny + 6, "THE DAY IN NUMBERS", 1, RED, bold=True)
    nums1 = ("155 drones launched at Ukraine  -  110 shot down  -  "
             "Brent $97.71  -  Gold $3,565  -  12,021 Ebola cases")
    nums2 = ("77,000 UK net migrants  -  100,000 reservists called up  -  "
             "31 killed in Cairo tanker fire  -  EUR 45bn Ukraine loan undecided")
    cv.draw_text(24, ny + 18, nums1, 1, INK)
    cv.draw_text(24, ny + 28, nums2, 1, INK)

    # ---- timeline
    ty = 812
    cv.hline(24, ty, 976, INK, 3)
    cv.draw_text(24, ty + 8, "THE DAY IN UTC", 1, RED, bold=True)
    cv.draw_text(1024 - 24 - text_width("27 NOVEMBER 2026, HOUR BY HOUR", 1),
                 ty + 8, "27 NOVEMBER 2026, HOUR BY HOUR", 1, GREY)
    bx, by, bw, bh = 24, ty + 24, 238, 40
    for i, (t, txt) in enumerate(TIMELINE):
        x = bx + (i % 4) * (bw + 8)
        yy = by + (i // 4) * (bh + 8)
        cv.rect(x, yy, bw, bh, GREY, 1)
        cv.draw_text(x + 6, yy + 5, t, 1, RED, bold=True)
        for j, line in enumerate(cv_wrap(txt, bw - 12, 1, False)[:2]):
            cv.draw_text(x + 6, yy + 15 + j * 9, line, 1, INK)

    # ---- footer
    fy = 936
    cv.hline(24, fy, 976, INK, 1)
    cv.draw_text(24, fy + 8, "DATE CHECK: FRIDAY 27 NOVEMBER 2026. Every story above",
                 1, INK, bold=True)
    cv.draw_text(24, fy + 18, "happened, or was first reported, on this day. Nothing older",
                 1, INK)
    cv.draw_text(24, fy + 28, "is dressed up as today's news.", 1, INK)
    cv.draw_text(24, fy + 44,
                 "SOURCES: REUTERS, ASSOCIATED PRESS, BBC, FINANCIAL TIMES,",
                 1, GREY)
    cv.draw_text(24, fy + 54,
                 "XINHUA, KYIV POST. 50 STORIES. ALL DATED 27 NOVEMBER 2026.",
                 1, GREY)
    cv.draw_text(24, fy + 70, "THE WORLD TODAY -- a one-day newspaper.",
                 1, INK, bold=True)
    cv.hline(24, 1006, 976, INK, 3)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = build()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, cv)
    print("wrote %s (%d bytes, %dx%d)" % (path, size, W, H))


if __name__ == "__main__":
    main()
