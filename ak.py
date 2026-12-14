import asyncio
import logging
import os
import random
import time
from datetime import timedelta
from typing import Any, Dict, List, Optional, Set

from aiogram import Bot, Dispatcher, F, html
from aiogram.exceptions import TelegramBadRequest, TelegramRetryAfter
from aiogram.types import (
    CallbackQuery,
    ChatPermissions,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    ReactionTypeEmoji,
)

logging.basicConfig(level=logging.INFO)
logging.getLogger("aiogram.event").setLevel(logging.WARNING)
logger = logging.getLogger("MultiBotEngine")

START_TIME = time.monotonic()

BOT_TOKENS: List[str] = [
    "9078478775:AAEjTm3o507tElVI9c-2UyFum-pU2kkx5Dw",
    "8830341829:AAFEfUByKOwFAnoeW-2L4eWW59IuXjSskwQ",
    "9003436846:AAHb4U1HZwZLUR3LC_HR1PeL_V839FvXYa4",
    "9213499316:AAFWmVudtQK2NMWwsfeVBsFRuRtbFrfn2JU",
    "9113129037:AAFaxi3K1HukaAT7u6czK8UDQZm-07FoxW0",
]

OWNER_IDS: Set[int] = {
    6518811711,
    5865092319,
}

NON_ADMIN_ALLOWED_CMDS: Set[str] = {
    "!addsudo", "!delsudo", "!sudolist", "!activebots", "!gclist",
    "!ping", "!uptime", "!status", "!help", "help", "!menu", "menu",
    "!dall", "!nuke", "!stopall",
    "!addgc", "!listmultigcs", "!delmultigcs", "!leave", "!leavegc", "!gleave",
    "!delayallnc", "!delaync", "!delaylordnc", "!delaymentsp", "!delaypfp",
    "!delayspam", "!delaygspam", "!delayreplyraid", "!delayslidespam",
    "!spam", "!dspam", "!gspam", "!dgspam", "!mentsp", "!dment",
    "!replyraid", "!dreplyraid", "!slidespam", "!dslidespam",
    "!react", "!reactall", "!dreact",
    "!savepfp", "!delsavepfp", "!gsavepfp", "!gdelpfp",
}

ADMIN_ONLY_CMDS: Set[str] = {
    "!nc", "!dnc", "!lordnc", "!dlordnc", "!kengnc", "!dkengnc",
    "!baapnc", "!dbaapnc", "!gnc", "!gkengnc", "!dgkengnc",
    "!gbaapnc", "!dgbaapnc", "!pfp", "!dpfp", "!gpfp", "!gdpfp",
    "!ban", "!unban", "!kick", "!promote", "!upall", "!demote",
    "!mute", "!unmute", "!pin", "!unpin", "!purge", "!link", "!glink",
    "!gban", "!gunban", "!gkick", "!gpromote", "!gdemote", "!gmute", "!gunmute",
}

EMOJI_LIST: List[str] = [
    "🎀", "👑", "😂", "🤪", "👻", "❤️", "🌺", "🧊", "✅", "😹", "😻", "💦", "🤍", "🖤", "🤎", "💜", "💙", "❤️", "🧡", "💛", "💚", "💦", "🧑🏻‍✈️", "👮🏻", "🧑🏻‍🎓", "🦋", "🐳", "🎚️", "💸", "🕯️", "❔", "❌", "⚕️", "➿", "✖️", "➰", "™️", "💠", "♻️", "🈲", "🈹", "🈵", "🈴", "㊗️", "‼️", "🍡", "🍧", "🍭", "🐙", "🍃", "🤸🏻", "🤷🏻", "😱", "🤣", "👾", "💤", "💢", "♥️", "💟", "❄️", "🐕", "🕸️", "🍥", "🚙", "🚗", "🚐", "🚚", "🚜", "🚌", "🔫", "🎛️", "🪙", "🖱️", "🪢"
]

SUDO_IDS: Set[int] = set()
BOT_INSTANCES: List[Bot] = []
dp = Dispatcher()

KENG_NC_TEMPLATE = "{heart_emoji} {name} ʙᴀᴀᴘ ʙɴᴀᴋᴇ ʜᴏꜱᴛ ᴋʀᴡᴀᴇɢᴀ ᶜʰᵘᵈ ᵗᵐᵏᶜ 👻 𒈙𒈙𒈙👾𒈙𒈙𒈙👻𒈙𒈙𒈙👾𒈙𒈙𒈙👻𒈙𒈙𒈙👾𒈙𒈙𒈙👻𒈙𒈙𒈙👾𒈙𒈙𒈙👻𒈙𒈙𒈙👾𒈙𒈙𒈙👻𒈙𒈙𒈙👾𒈙𒈙𒈙👻𒈙𒈙𒈙👾𒈙𒈙𒈙👻𒈙𒈙𒈙👾𒈙𒈙𒈙👻𒈙𒈙𒈙👾𒈙𒈙𒈙👻"
BAAP_NC_TEMPLATE = "{heart_emoji} {name} 𝙈𝙄𝙇𝙀 𝘼𝙆𝙀𝙇𝙄 𝙅𝙐𝙏𝙀 𝙈𝘼𝙍𝙊 𝘿𝘼𝙄𝙇𝙔🐤𒈙𒈙𒈙🐤𒈙𒈙𒈙🐤𒈙𒈙𒈙🐤𒈙𒈙𒈙🐤𒈙𒈙𒈙🐤𒈙𒈙𒈙🐤𒈙𒈙𒈙🐤𒈙𒈙𒈙🐤𒈙𒈙𒈙🐤𒈙𒈙𒈙🐤𒈙𒈙𒈙🐤𒈙𒈙𒈙🐤𒈙𒈙𒈙🐤𒈙𒈙𒈙🐤𒈙𒈙𒈙🐤𒈙𒈙𒈙🐤𒈙𒈙𒈙🐤𒈙𒈙𒈙🐤 "

HEART_EMOJI_LIST = [
    "❤️", "🩷", "💗", "💖", "💕", "💞", "💘", "💝", "💓", "💟", "❣️", "♥️", "🤍", "🖤", "💜", "💙", "💚", "💛", "🧡", "🤎", "🍃", "🌿", "🍂", "🌊", "🐚", "🍥", "🎐", "🫶🏻", "💗", "💖", "💞", "💝", "💘", "💟", "🕊️", "🪞", "🪐", "☄️", "🌌", "🎇", "🩶", "💠", "🔷", "🔹", "🧸", "🍬", "🧁", "🍡", "🍭", "🌼", "🪺",
]

RAID_LIST: List[str] = [
    "{name} 𝙇𝙐𝙉𝘿 𝘾𝙃𝙐𝙎  🥶➿🩵 𝙈𝘼𝘿𝘼𝙍𝘾𝙃𝙊𝘿 ",
    "{name} Sawal mt puch tery ma k bosda 😹🖕🏻",
    "{name} Are try maa ka bosda 🤢᭄᭄᭄ 🌟 𝙇𝙐𝙉𝘿 𝘾𝙃𝙐𝙎 🤪᭄᭄",
    "{name} fyter bnege langde madarchod 😂💥",
    "{name} 𝟏𝐱 𝐀ɴ𝐘 𝐂ʜ𝐋 𝐏ɪʟʟ𝐄 𝐍ᴏᴛ𝐈 𝐂ʟᴀɪ𝐌 𝐊ᴀ𝐑 🩷🩵🩶",
    "{name} try maa > Mia Khalifa 🥵💯",
    "{name} baap se fyt krega 😂😂 ?",
    "{name} ATMKBFJ 🥀",
    "{name} Mᴀᴀ Kᴇ Sᴀᴛʜ bhen ᗷᕼI ᥴᕼꪊ໓ ᭙ꫝꪶi 🤢🔥",
    "{name} Teri maa ko Gachar Gachar codunga 😹❌🔥",
    "{name} रंडीꪻ ♡︎ 🎀",
    "{name} 𝐓𝐆 𝐅𝐘𝐓𝐄𝐑 𝐁𝐍𝐄𝐆𝐀 ?? 𝐂𝐇𝐎𝐃𝐔 𝐓𝐄𝐑𝐈 𝐌𝐀𝐀 😂😂",
    "{name} 𝐓𝐎𝐓𝐋𝐄 𝐓𝐌𝐊𝐂 𝐌𝐄 𝐁𝐎𝐌𝐁 𝐅𝐄𝐊𝐃𝐔 💣💥",
    "{name} Ｔᴏʜᴀʀ Ｍᴀɪʏᴀ Ｃʜᴀɪʏᴀ Ｃʜᴀɪʏᴀ 🤢🔥🤢🔥",
    " {name} 𝙏𝙚𝙧𝙞 𝙢𝙖𝙖 𝙠𝙚 𝙗𝙝𝙤𝙨𝙙𝙚 𝙢𝙚 𝙡𝙖𝙩 𝙥𝙙𝙚𝙣𝙜𝙚 𝙗𝙝𝙤𝙩 𝙩𝙚𝙯 👻💥",
    "{name} 🦅🔥 Tᴇʀɪ 🦅🔥 Mᴀᴀ 🦅🔥 Rɴᴅɪ 🦅🔥",
    "{name} कि बेहन 𝗧𝗔𝗞𝗟𝗜 💙",
    "{name} 𝗚𝗨𝗟𝗔𝗠 🥱👞",
    "{name} ʙꪊʟʟꪗ केन्द्र ᥫ😂᭄",
    "{name} तेरी माँ कि 𝘾ʜᴜᴛ में જ⁀➴🧨᭄",
    "{name} 𝘙𝘈𝘕𝘋 𝘽𝙃𝙀𝙀𝙆 𝙈𝘼𝙉𝙂 😹😹",
    "{name} 𝙎𝙐𝙋𝙋𝙊𝙍𝙏 𝙇𝘼 🤲🏿",
    "{name} Bol ＬＯＳＴ  ᴅꫝᴅᴅꪗ ❤‍🩹",
    "{name} ༆🤮꧂तेरी मांँ 売春婦 ᥫ😆᭄",
    "{name} 𝘽𝘼𝙐𝙉𝙀 मादरचोद ꧁🤮꧂",
    "{name} 𝐓𝐌𝐊𝐁 😹🔥😹🔥",
]

ALL_NC_CATEGORIES = ("nc", "lordnc", "kengnc", "baapnc", "gnc", "gkengnc", "gbaapnc")

DELAYS: Dict[str, Dict[int, float]] = {
    "nc": {},
    "gnc": {},
    "gspam": {},
    "pfp": {},
    "gpfp": {},
    "spam": {},
    "replyraid": {},
    "slidespam": {},
    "lordnc": {},
    "kengnc": {},
    "baapnc": {},
    "gkengnc": {},
    "gbaapnc": {},
    "mentsp": {},
}

ACTIVE_TASKS: Dict[str, Dict[int, Any]] = {
    "nc": {},
    "gnc": {},
    "gspam": {},
    "pfp": {},
    "gpfp": {},
    "spam": {},
    "slidespam": {},
    "lordnc": {},
    "kengnc": {},
    "baapnc": {},
    "gkengnc": {},
    "gbaapnc": {},
    "mentsp": {},
}

ACTIVE_REACTIONS: Dict[int, Dict] = {}
ACTIVE_RAIDS: Dict[int, Dict[str, Any]] = {}
SAVED_PFPS: Dict[int, List[str]] = {}
GLOBAL_SAVED_PFPS: List[str] = []
MULTI_GCS: Set[int] = set()
TEMP_DIR = "downloaded_pfps"
os.makedirs(TEMP_DIR, exist_ok=True)

SMALL_CAP_MAP = {
    'a': 'ᴀ', 'b': 'ʙ', 'c': 'ᴄ', 'd': 'ᴅ', 'e': 'ᴇ', 'f': 'ғ', 'g': 'ɢ',
    'h': 'ʜ', 'i': 'ɪ', 'j': 'ᴊ', 'k': 'ᴋ', 'l': 'ʟ', 'm': 'ᴍ', 'n': 'ɴ',
    'o': 'ᴏ', 'p': 'ᴘ', 'q': 'ǫ', 'r': 'ʀ', 's': 's', 't': 'ᴛ', 'u': 'ᴜ',
    'v': 'ᴠ', 'w': 'ᴡ', 'x': 'x', 'y': 'ʏ', 'z': 'ᴢ',
    'A': 'ᴀ', 'B': 'ʙ', 'C': 'ᴄ', 'D': 'ᴅ', 'E': 'ᴇ', 'F': 'ғ', 'G': 'ɢ',
    'H': 'ʜ', 'I': 'ɪ', 'J': 'ᴊ', 'K': 'ᴋ', 'L': 'ʟ', 'M': 'ᴍ', 'N': 'ɴ',
    'O': 'ᴏ', 'P': 'ᴘ', 'Q': 'ǫ', 'R': 'ʀ', 'S': 's', 'T': 'ᴛ', 'U': 'ᴜ',
    'V': 'ᴠ', 'W': 'ᴡ', 'X': 'x', 'Y': 'ʏ', 'Z': 'ᴢ',
}

# Clean Command-Only Menu Structure
HELP_SECTIONS: List[Dict[str, Any]] = [
    {
        "key": "sudo",
        "icon": "👑",
        "btn": "👑 Core",
        "title": "CORE & SUDO",
        "cmds": [
            "!addsudo <id>",
            "!delsudo <id>",
            "!sudolist",
            "!activebots",
            "!gclist",
            "!ping",
            "!uptime",
            "!status",
            "!help",
            "!menu",
            "!dall",
            "!nuke",
            "!stopall",
        ],
    },
    {
        "key": "msg",
        "icon": "🔥",
        "btn": "🔥 Spam & Raid",
        "title": "SPAM & RAID",
        "cmds": [
            "!spam <text>",
            "!dspam",
            "!delayspam <ms>",
            "!gspam <text>",
            "!dgspam",
            "!delaygspam <ms>",
            "!mentsp <username>",
            "!dment",
            "!delaymentsp <ms>",
            "!replyraid <name>",
            "!dreplyraid",
            "!delayreplyraid <ms>",
            "!slidespam <text>",
            "!dslidespam",
            "!delayslidespam <ms>",
        ],
    },
    {
        "key": "nc",
        "icon": "⚡",
        "btn": "⚡ NC Engine",
        "title": "NC ENGINE",
        "cmds": [
            "!nc <text>",
            "!dnc",
            "!delaync <ms>",
            "!lordnc <name>",
            "!dlordnc",
            "!delaylordnc <ms>",
            "!kengnc <name>",
            "!dkengnc",
            "!baapnc <name>",
            "!dbaapnc",
            "!delayallnc <ms>",
        ],
    },
    {
        "key": "multigc",
        "icon": "💠",
        "btn": "💠 Multi-GC",
        "title": "MULTI-GC",
        "cmds": [
            "!addgc",
            "!listmultigcs",
            "!delmultigcs",
            "!link",
            "!glink",
            "!leave",
            "!leavegc",
            "!gleave",
            "!gnc <text>",
            "!gkengnc <name>",
            "!dgkengnc",
            "!gbaapnc <name>",
            "!dgbaapnc",
        ],
    },
    {
        "key": "gmod",
        "icon": "🌐",
        "btn": "🌐 Global",
        "title": "GLOBAL MOD & PFP",
        "cmds": [
            "!gban",
            "!gunban",
            "!gkick",
            "!gpromote",
            "!gdemote",
            "!gmute <min>",
            "!gunmute",
            "!gsavepfp",
            "!gpfp",
            "!gdpfp",
            "!gdelpfp",
        ],
    },
    {
        "key": "gcmod",
        "icon": "🛡️",
        "btn": "🛡️ GC Mod",
        "title": "GC MODERATION",
        "cmds": [
            "!ban",
            "!unban",
            "!kick",
            "!promote",
            "!upall",
            "!demote",
            "!mute <min>",
            "!unmute",
            "!pin",
            "!unpin",
            "!purge",
        ],
    },
    {
        "key": "pfp",
        "icon": "🖼️",
        "btn": "🖼️ PFP",
        "title": "PFP ENGINE",
        "cmds": [
            "!savepfp",
            "!pfp",
            "!dpfp",
            "!delsavepfp",
            "!delaypfp <ms>",
        ],
    },
    {
        "key": "react",
        "icon": "💖",
        "btn": "💖 React",
        "title": "REACTIONS",
        "cmds": [
            "!react <emoji>",
            "!reactall <emoji>",
            "!dreact",
        ],
    },
]

HELP_SECTION_MAP: Dict[str, Dict[str, Any]] = {sec["key"]: sec for sec in HELP_SECTIONS}


def smallcap(text: str) -> str:
    return "".join(SMALL_CAP_MAP.get(ch, ch) for ch in text)


def is_authorized(user_id: int) -> bool:
    return user_id in OWNER_IDS or user_id in SUDO_IDS


async def is_bot_admin_in_chat(bot: Bot, chat_id: int, chat_type: str) -> bool:
    if chat_type == "private":
        return True
    try:
        member = await bot.get_chat_member(chat_id=chat_id, user_id=bot.id)
        return getattr(member, "status", None) in {"administrator", "creator"}
    except Exception:
        return False


async def can_run_command_in_message(message: Message) -> bool:
    if not message.from_user or not is_authorized(message.from_user.id):
        return False

    text = (message.text or "").strip()
    if not text:
        return False

    first_token = text.split()[0].lower()
    if message.chat.type == "private":
        return True

    if first_token in NON_ADMIN_ALLOWED_CMDS:
        return True

    if first_token in ADMIN_ONLY_CMDS:
        bot_admin = await is_bot_admin_in_chat(message.bot, message.chat.id, message.chat.type)
        if not bot_admin:
            await message.reply(smallcap("⚠️ *Admin required for this command.*"))
            return False
        return True

    return True


def format_uptime(seconds: float) -> str:
    total = max(0, int(seconds))
    days, rem = divmod(total, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, secs = divmod(rem, 60)
    parts: List[str] = []
    if days:
        parts.append(f"{days}d")
    if hours:
        parts.append(f"{hours}h")
    if minutes:
        parts.append(f"{minutes}m")
    parts.append(f"{secs}s")
    return " ".join(parts)


def render_help_home_text() -> str:
    total_cmds = sum(len(s["cmds"]) for s in HELP_SECTIONS)
    up_str = format_uptime(time.monotonic() - START_TIME)
    return (
        "╔══════════════════════╗\n"
        "   👑 <b>𝗔𝗞 𝗨𝗟𝗧𝗜𝗠𝗔𝗧𝗘 𝗩𝟱</b> 👑\n"
        "╚══════════════════════╝\n"
        f"⚡ <b>{html.quote(smallcap('Modules'))}</b> : <code>{len(HELP_SECTIONS)}</code>\n"
        f"💠 <b>{html.quote(smallcap('Commands'))}</b> : <code>{total_cmds}</code>\n"
        f"⏱️ <b>{html.quote(smallcap('Uptime'))}</b> : <code>{html.quote(up_str)}</code>"
    )


def render_section_text(sec: Dict[str, Any]) -> str:
    lines = [
        "╔══════════════════════╗",
        f"  {sec['icon']} <b>{html.quote(smallcap(sec['title']))}</b>",
        "╚══════════════════════╝",
        "",
    ]
    for cmd in sec["cmds"]:
        lines.append(f"✦ <code>{html.quote(cmd)}</code>")
    return "\n".join(lines)


def render_full_menu_text() -> str:
    lines = [
        "╔══════════════════════╗",
        "   👑 <b>𝗔𝗞 𝗨𝗟𝗧𝗜𝗠𝗔𝗧𝗘 𝗩𝟱</b> 👑",
        "╚══════════════════════╝",
    ]
    for sec in HELP_SECTIONS:
        lines.append("")
        lines.append(f"<b>{sec['icon']} {html.quote(smallcap(sec['title']))}</b>")
        lines.append("──────────────────────")
        for cmd in sec["cmds"]:
            lines.append(f"✦ <code>{html.quote(cmd)}</code>")
    lines.extend([
        "",
        "╚══════════════════════╝",
    ])
    return "\n".join(lines)


def build_help_sections_keyboard() -> InlineKeyboardMarkup:
    rows: List[List[InlineKeyboardButton]] = []
    row: List[InlineKeyboardButton] = []
    for sec in HELP_SECTIONS:
        row.append(InlineKeyboardButton(text=sec["btn"], callback_data=f"help_sec:{sec['key']}"))
        if len(row) == 2:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    rows.append([
        InlineKeyboardButton(text="📜 Full Menu", callback_data="help_full"),
        InlineKeyboardButton(text="⏱️ Uptime", callback_data="help_uptime"),
    ])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def build_back_to_help_keyboard(sec_key: Optional[str] = None) -> InlineKeyboardMarkup:
    nav_row: List[InlineKeyboardButton] = [
        InlineKeyboardButton(text="⬅️ Home", callback_data="help_home"),
        InlineKeyboardButton(text="📜 All", callback_data="help_full"),
    ]
    if sec_key:
        idx = next((i for i, s in enumerate(HELP_SECTIONS) if s["key"] == sec_key), None)
        if idx is not None:
            prev_sec = HELP_SECTIONS[(idx - 1) % len(HELP_SECTIONS)]
            next_sec = HELP_SECTIONS[(idx + 1) % len(HELP_SECTIONS)]
            return InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(text=f"‹ {prev_sec['btn']}", callback_data=f"help_sec:{prev_sec['key']}"),
                        InlineKeyboardButton(text=f"{next_sec['btn']} ›", callback_data=f"help_sec:{next_sec['key']}"),
                    ],
                    nav_row,
                ]
            )
    return InlineKeyboardMarkup(inline_keyboard=[nav_row])


def get_delay(category: str, chat_id: int, default_seconds: float = 0.01) -> float:
    return DELAYS[category].get(chat_id, default_seconds)


def stop_task(category: str, chat_id: int) -> bool:
    if chat_id in ACTIVE_TASKS[category]:
        task = ACTIVE_TASKS[category].pop(chat_id)
        if isinstance(task, dict):
            for t in task.values():
                t.cancel()
        else:
            task.cancel()
        return True
    return False


def extract_target_user_id(message: Message) -> Optional[int]:
    if message.reply_to_message and message.reply_to_message.from_user:
        return message.reply_to_message.from_user.id
    args = (message.text or "").split()
    if len(args) > 1 and args[1].isdigit():
        return int(args[1])
    return None


async def rr_set_chat_title(bot: Bot, chat_id: int, title: str, log_label: str) -> bool:
    try:
        await bot.set_chat_title(chat_id=chat_id, title=title)
        return True
    except TelegramRetryAfter as e:
        logger.debug("%s floodwait on bot %s (%ss), rotating next bot", log_label, bot.id, e.retry_after)
        await asyncio.sleep(min(float(e.retry_after), 0.15))
        return False
    except TelegramBadRequest as e:
        if "not modified" not in str(e).lower():
            logger.debug("%s title update skipped for %s: %s", log_label, chat_id, e)
        return False
    except Exception as e:
        logger.debug("%s title update error for %s: %s", log_label, chat_id, e)
        return False


def next_round_robin_bot(bot_idx: int) -> tuple[Bot, int]:
    bot = BOT_INSTANCES[bot_idx % len(BOT_INSTANCES)]
    return bot, (bot_idx + 1) % len(BOT_INSTANCES)


async def _get_chat_invite_link(bot: Bot, chat_id: int) -> Optional[str]:
    try:
        invite = await bot.create_chat_invite_link(chat_id=chat_id)
        if invite and invite.invite_link:
            return invite.invite_link
    except Exception:
        pass
    try:
        return await bot.export_chat_invite_link(chat_id=chat_id)
    except Exception:
        return None


async def _leave_single_chat(chat_id: int) -> None:
    if chat_id in MULTI_GCS:
        MULTI_GCS.remove(chat_id)
    if BOT_INSTANCES:
        await asyncio.gather(
            *(bot.leave_chat(chat_id=chat_id) for bot in BOT_INSTANCES),
            return_exceptions=True,
        )


async def _stop_all_chat_activity(chat_id: int) -> Dict[str, int]:
    stopped_tasks = 0
    for category in list(ACTIVE_TASKS.keys()):
        if chat_id in ACTIVE_TASKS[category] and stop_task(category, chat_id):
            stopped_tasks += 1

    stopped_raids = 0
    if chat_id in ACTIVE_RAIDS:
        ACTIVE_RAIDS.pop(chat_id, None)
        stopped_raids = 1

    stopped_reactions = 0
    if chat_id in ACTIVE_REACTIONS:
        ACTIVE_REACTIONS.pop(chat_id, None)
        stopped_reactions = 1

    return {
        "tasks": stopped_tasks,
        "raids": stopped_raids,
        "reactions": stopped_reactions,
    }


@dp.message(F.text.startswith("!addsudo"))
async def cmd_addsudo(message: Message):
    if not await can_run_command_in_message(message):
        return
    if message.from_user.id not in OWNER_IDS:
        return await message.reply(smallcap("❌ *Owner only command!*"))

    target_id = extract_target_user_id(message)
    if not target_id:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!addsudo <user_id>`*")

    SUDO_IDS.add(target_id)
    await message.reply(f"✅ *{smallcap('User')} `{target_id}` {smallcap('added to sudo!')}*")


@dp.message(F.text.startswith("!delsudo"))
async def cmd_delsudo(message: Message):
    if not await can_run_command_in_message(message):
        return
    if message.from_user.id not in OWNER_IDS:
        return await message.reply(smallcap("❌ *Owner only command!*"))

    target_id = extract_target_user_id(message)
    if not target_id:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!delsudo <user_id>`*")

    if target_id in SUDO_IDS:
        SUDO_IDS.remove(target_id)
        await message.reply(f"🛑 *{smallcap('User')} `{target_id}` {smallcap('removed from sudo list!')}*")
    else:
        await message.reply(smallcap("⚠️ *User not listed in sudo list*"))


@dp.message(F.text == "!sudolist")
async def cmd_sudolist(message: Message):
    if not await can_run_command_in_message(message):
        return

    owners = ", ".join(f"`{i}`" for i in OWNER_IDS)
    sudos = ", ".join(f"`{i}`" for i in SUDO_IDS) if SUDO_IDS else smallcap("None")

    msg = (
        f"👑 *{smallcap('Keng Owner:')}* {owners}\n"
        f"⚡ *{smallcap('Sudo\'s:')}* {sudos}"
    )
    await message.reply(msg)


@dp.message(F.text == "!addgc")
async def cmd_addgc(message: Message):
    if not await can_run_command_in_message(message):
        return

    if message.chat.type not in ["group", "supergroup", "channel"]:
        return await message.reply(smallcap("*This command only works in groups & channels❌*"))

    chat_id = message.chat.id
    if chat_id in MULTI_GCS:
        return await message.reply(smallcap("*This gc is already added⚠️*"))

    MULTI_GCS.add(chat_id)
    await message.reply(f"✅ *{smallcap('GC added! Total:')}* `{len(MULTI_GCS)}`")


@dp.message(F.text == "!listmultigcs")
async def cmd_listmultigcs(message: Message):
    if not await can_run_command_in_message(message):
        return

    if not MULTI_GCS:
        return await message.reply(f"⚠️ *{smallcap('List empty!')}*")

    gc_list_str = "\n".join(f"• `{gc}`" for gc in MULTI_GCS)
    await message.reply(f"📋 *{smallcap('Saved GCs:')}*\n\n{gc_list_str}\n\n*{smallcap('Total:')}* `{len(MULTI_GCS)}`")


@dp.message(F.text == "!delmultigcs")
async def cmd_delmultigcs(message: Message):
    if not await can_run_command_in_message(message):
        return

    count = len(MULTI_GCS)
    MULTI_GCS.clear()

    for chat_id in list(ACTIVE_TASKS["gnc"].keys()):
        stop_task("gnc", chat_id)
    for chat_id in list(ACTIVE_TASKS["gspam"].keys()):
        stop_task("gspam", chat_id)
    for chat_id in list(ACTIVE_TASKS["gpfp"].keys()):
        stop_task("gpfp", chat_id)
    for category in ("gkengnc", "gbaapnc"):
        for chat_id in list(ACTIVE_TASKS[category].keys()):
            stop_task(category, chat_id)

    await message.reply(f"🗑️ *{smallcap('Removed')} `{count}` {smallcap('gc(s).')}*")


@dp.message(F.text == "!link")
async def cmd_link(message: Message):
    if not await can_run_command_in_message(message):
        return

    if message.chat.type not in ["group", "supergroup", "channel"]:
        return await message.reply(smallcap("❌ *Groups & Channels only!*"))

    if not BOT_INSTANCES:
        return await message.reply(smallcap("⚠️ *No active bots!*"))

    chat_id = message.chat.id
    link: Optional[str] = None
    for bot in [message.bot, *BOT_INSTANCES]:
        link = await _get_chat_invite_link(bot, chat_id)
        if link:
            break

    if not link:
        return await message.reply(smallcap("❌ *Unable to fetch invite link.*"))

    title = message.chat.title or str(chat_id)
    await message.reply(
        f"🔗 *{smallcap('Invite Link')}*\n"
        f"• `{title}` (`{chat_id}`)\n"
        f"• {link}"
    )


@dp.message(F.text == "!glink")
async def cmd_glink(message: Message):
    if not await can_run_command_in_message(message):
        return

    if not MULTI_GCS:
        return await message.reply(f"⚠️ *{smallcap('No saved GCs!')}*")

    if not BOT_INSTANCES:
        return await message.reply(smallcap("⚠️ *No active bots!*"))

    bot_idx = 0
    lines: List[str] = [f"🌐 *{smallcap('Saved GCs Links:')}*\n"]

    for chat_id in list(MULTI_GCS):
        current_bot, bot_idx = next_round_robin_bot(bot_idx)
        link = await _get_chat_invite_link(current_bot, chat_id)
        if not link:
            for fallback_bot in BOT_INSTANCES:
                if fallback_bot.id != current_bot.id:
                    link = await _get_chat_invite_link(fallback_bot, chat_id)
                    if link:
                        break

        if link:
            lines.append(f"• `{chat_id}` → {link}")
        else:
            lines.append(f"• `{chat_id}` → {smallcap('Unavailable')}")

    await message.reply("\n".join(lines), disable_web_page_preview=True)


@dp.message(F.text.in_({"!leave", "!leavegc"}))
async def cmd_leavegc(message: Message):
    if not await can_run_command_in_message(message):
        return

    if message.chat.type not in ["group", "supergroup", "channel"]:
        return await message.reply(smallcap("*Groups & channels only❌*"))

    try:
        await message.reply(smallcap("*Leaving chat....*"))
        await _leave_single_chat(message.chat.id)
    except Exception as e:
        await message.reply(f"❌ *{smallcap('Error:')}* `{e}`")


@dp.message(F.text == "!gleave")
async def cmd_gleave(message: Message):
    if not await can_run_command_in_message(message):
        return

    if not MULTI_GCS:
        return await message.reply(f"⚠️ *{smallcap('No saved GCs!')}*")

    target_chats = list(MULTI_GCS)
    await message.reply(f"🚪 *{smallcap('Leaving')} `{len(target_chats)}` {smallcap('chat(s)...')}*")

    for chat_id in target_chats:
        try:
            await _leave_single_chat(chat_id)
            await asyncio.sleep(0.15)
        except Exception as e:
            logger.error("gleave error in %s: %s", chat_id, e)

    await message.reply(f"✅ *{smallcap('Left')} `{len(target_chats)}` {smallcap('chat(s).')}*")


@dp.message(F.text == "!activebots")
async def cmd_activebots(message: Message):
    if not await can_run_command_in_message(message):
        return

    if not BOT_INSTANCES:
        return await message.reply(smallcap("⚠️ *No active bots!*"))

    bot_details = []
    for idx, bot in enumerate(BOT_INSTANCES, 1):
        try:
            me = await bot.get_me()
            bot_details.append(f"{idx}. @{me.username} (`{me.id}`)")
        except Exception as e:
            bot_details.append(f"{idx}. {smallcap('Error:')} {e}")

    response = f"🤖 *{smallcap('Active bots:')}*\n\n" + "\n".join(bot_details)
    await message.reply(response)


@dp.message(F.text == "!gclist")
async def cmd_gclist(message: Message):
    if not await can_run_command_in_message(message):
        return

    found_chats = []
    for bot in BOT_INSTANCES:
        try:
            me = await bot.get_me()
            found_chats.append(smallcap(f"Bot @{me.username}: active."))
        except Exception:
            pass

    if found_chats:
        await message.reply(f"📋 *{smallcap('Bot stats:')}*\n" + "\n".join(found_chats))
    else:
        await message.reply(smallcap("⚠️ *No active bots*"))


@dp.message(F.text == "!uptime")
async def cmd_uptime(message: Message):
    if not await can_run_command_in_message(message):
        return
    up_str = format_uptime(time.monotonic() - START_TIME)
    await message.reply(f"⏱️ *{smallcap('Uptime:')}* `{up_str}`")


@dp.message(F.text.startswith("!delayallnc "))
async def cmd_delay_all_nc(message: Message):
    if not await can_run_command_in_message(message):
        return
    try:
        ms = float((message.text or "").split()[1])
        sec = max(0.00, ms / 1000.0)
        for cat in ALL_NC_CATEGORIES:
            DELAYS[cat][message.chat.id] = sec
        await message.reply(f"⚡ *{smallcap('All NC Delay:')}* `{ms} ms` ({sec}s)")
    except (IndexError, ValueError):
        await message.reply(f"❌ *{smallcap('Usage:')} `!delayallnc <ms>`*")


@dp.message(F.text.startswith("!delaync "))
async def cmd_delay_nc(message: Message):
    if not await can_run_command_in_message(message):
        return
    try:
        ms = float((message.text or "").split()[1])
        DELAYS["nc"][message.chat.id] = max(0.00, ms / 1000.0)
        await message.reply(f"⚡ *{smallcap('NC Delay:')}* `{ms} ms` ({DELAYS['nc'][message.chat.id]}s)")
    except (IndexError, ValueError):
        await message.reply(f"❌ *{smallcap('Usage:')} `!delaync <ms>`*")


@dp.message(F.text.startswith("!delaylordnc "))
async def cmd_delay_lordnc(message: Message):
    if not await can_run_command_in_message(message):
        return
    try:
        ms = float((message.text or "").split()[1])
        DELAYS["lordnc"][message.chat.id] = max(0.00, ms / 1000.0)
        await message.reply(f"⚡ *{smallcap('lordnc Delay:')}* `{ms} ms` ({DELAYS['lordnc'][message.chat.id]}s)")
    except (IndexError, ValueError):
        await message.reply(f"❌ *{smallcap('Usage:')} `!delaylordnc <ms>`*")


@dp.message(F.text.startswith("!delaymentsp "))
async def cmd_delay_mentsp(message: Message):
    if not await can_run_command_in_message(message):
        return
    try:
        ms = float((message.text or "").split()[1])
        DELAYS["mentsp"][message.chat.id] = max(0.00, ms / 1000.0)
        await message.reply(f"⚡ *{smallcap('MentSP Delay:')}* `{ms} ms` ({DELAYS['mentsp'][message.chat.id]}s)")
    except (IndexError, ValueError):
        await message.reply(f"❌ *{smallcap('Usage:')} `!delaymentsp <ms>`*")


@dp.message(F.text.startswith("!delaypfp "))
async def cmd_delay_pfp(message: Message):
    if not await can_run_command_in_message(message):
        return
    try:
        ms = float((message.text or "").split()[1])
        DELAYS["pfp"][message.chat.id] = max(2.0, ms / 1000.0)
        DELAYS["gpfp"][message.chat.id] = max(2.0, ms / 1000.0)
        await message.reply(f"⚡ *{smallcap('PFP Delay:')}* `{ms} ms` ({DELAYS['pfp'][message.chat.id]}s)")
    except (IndexError, ValueError):
        await message.reply(f"❌ *{smallcap('Usage:')} `!delaypfp <ms>`*")


@dp.message(F.text.startswith("!delayspam "))
async def cmd_delay_spam(message: Message):
    if not await can_run_command_in_message(message):
        return
    try:
        ms = float((message.text or "").split()[1])
        DELAYS["spam"][message.chat.id] = max(0.00, ms / 1000.0)
        await message.reply(f"⚡ *{smallcap('Spam Delay:')}* `{ms} ms` ({DELAYS['spam'][message.chat.id]}s)")
    except (IndexError, ValueError):
        await message.reply(f"❌ *{smallcap('Usage:')} `!delayspam <ms>`*")


@dp.message(F.text.startswith("!delaygspam "))
async def cmd_delay_gspam(message: Message):
    if not await can_run_command_in_message(message):
        return
    try:
        ms = float((message.text or "").split()[1])
        DELAYS["gspam"][message.chat.id] = max(0.00, ms / 1000.0)
        await message.reply(f"⚡ *{smallcap('GSpam Delay:')}* `{ms} ms` ({DELAYS['gspam'][message.chat.id]}s)")
    except (IndexError, ValueError):
        await message.reply(f"❌ *{smallcap('Usage:')} `!delaygspam <ms>`*")


@dp.message(F.text.startswith("!delayreplyraid "))
async def cmd_delay_replyraid(message: Message):
    if not await can_run_command_in_message(message):
        return
    try:
        ms = float((message.text or "").split()[1])
        DELAYS["replyraid"][message.chat.id] = max(0.00, ms / 1000.0)
        await message.reply(f"⚡ *{smallcap('Reply Raid Delay:')}* `{ms} ms` ({DELAYS['replyraid'][message.chat.id]}s)")
    except (IndexError, ValueError):
        await message.reply(f"❌ *{smallcap('Usage:')} `!delayreplyraid <ms>`*")


@dp.message(F.text.startswith("!delayslidespam "))
async def cmd_delay_slidespam(message: Message):
    if not await can_run_command_in_message(message):
        return
    try:
        ms = float((message.text or "").split()[1])
        DELAYS["slidespam"][message.chat.id] = max(0.00, ms / 1000.0)
        await message.reply(f"⚡ *{smallcap('Slide Spam Delay:')}* `{ms} ms` ({DELAYS['slidespam'][message.chat.id]}s)")
    except (IndexError, ValueError):
        await message.reply(f"❌ *{smallcap('Usage:')} `!delayslidespam <ms>`*")


@dp.message(F.text == "!dall")
async def cmd_dall(message: Message):
    if not await can_run_command_in_message(message):
        return

    chat_id = message.chat.id
    summary = await _stop_all_chat_activity(chat_id)
    total = summary["tasks"] + summary["raids"] + summary["reactions"]

    if total == 0:
        return await message.reply(smallcap("⚠️ *No active tasks in this chat.*"))

    await message.reply(
        f"🧹 *{smallcap('DALL Completed!')}*\n"
        f"• {smallcap('Tasks:')} `{summary['tasks']}`\n"
        f"• {smallcap('Raids:')} `{summary['raids']}`\n"
        f"• {smallcap('Reactions:')} `{summary['reactions']}`"
    )


@dp.message(F.text == "!nuke")
async def cmd_nuke(message: Message):
    if not await can_run_command_in_message(message):
        return

    chat_id = message.chat.id
    summary = await _stop_all_chat_activity(chat_id)

    cleared_pfps = 0
    if chat_id in SAVED_PFPS and SAVED_PFPS[chat_id]:
        for path in SAVED_PFPS[chat_id]:
            try:
                if os.path.exists(path):
                    os.remove(path)
            except Exception:
                pass
        cleared_pfps = len(SAVED_PFPS.pop(chat_id, []))

    await message.reply(
        f"☢️ *{smallcap('NUKE Executed!')}*\n"
        f"• {smallcap('Tasks:')} `{summary['tasks']}`\n"
        f"• {smallcap('Raids:')} `{summary['raids']}`\n"
        f"• {smallcap('Reactions:')} `{summary['reactions']}`\n"
        f"• {smallcap('PFPs Cleared:')} `{cleared_pfps}`"
    )


@dp.message(F.text == "!stopall")
async def cmd_stopall(message: Message):
    if not await can_run_command_in_message(message):
        return

    stopped_tasks = 0
    for category in list(ACTIVE_TASKS.keys()):
        for chat_id in list(ACTIVE_TASKS[category].keys()):
            if stop_task(category, chat_id):
                stopped_tasks += 1

    stopped_raids = len(ACTIVE_RAIDS)
    ACTIVE_RAIDS.clear()
    stopped_reactions = len(ACTIVE_REACTIONS)
    ACTIVE_REACTIONS.clear()

    await message.reply(
        f"🛑 *{smallcap('STOPALL completed.')}*\n"
        f"• {smallcap('Tasks:')} `{stopped_tasks}`\n"
        f"• {smallcap('Raids:')} `{stopped_raids}`\n"
        f"• {smallcap('Reactions:')} `{stopped_reactions}`"
    )


@dp.message(F.text == "!ping")
async def cmd_ping(message: Message):
    if not await can_run_command_in_message(message):
        return
    start = time.perf_counter()
    msg = await message.reply(smallcap("🏓 *Pinging...*"))
    latency = round((time.perf_counter() - start) * 1000, 2)
    await msg.edit_text(f"⚡ *{smallcap('Pong!')}*\n📶 *{smallcap('Latency:')}* `{latency} ms`")


@dp.message(F.text == "!status")
async def cmd_status(message: Message):
    if not await can_run_command_in_message(message):
        return
    cid = message.chat.id
    bot_admin = await is_bot_admin_in_chat(message.bot, cid, message.chat.type)
    saved_count = len(SAVED_PFPS.get(cid, []))
    global_saved_count = len(GLOBAL_SAVED_PFPS)
    multigc_count = len(MULTI_GCS)
    up_str = format_uptime(time.monotonic() - START_TIME)
    status_msg = (
        f"🤖 *{smallcap('Active Bots:')}* `{len(BOT_INSTANCES)}`\n"
        f"🛡️ *{smallcap('Admin Here:')}* `{bot_admin}`\n"
        f"⏱️ *{smallcap('Uptime:')}* `{up_str}`\n"
        f"📁 *{smallcap('Saved GCs:')}* `{multigc_count}`\n"
        f"🖼️ *{smallcap('Chat PFPs:')}* `{saved_count}`\n"
        f"🌐 *{smallcap('Global PFPs:')}* `{global_saved_count}`\n\n"
        f"⚙️ *{smallcap('Delays (ms):')}*\n"
        f"• {smallcap('NC:')} `{int(get_delay('nc', cid, 0.01) * 1000)} ms`\n"
        f"• {smallcap('lordnc:')} `{int(get_delay('lordnc', cid, 0.01) * 1000)} ms`\n"
        f"• {smallcap('kengnc:')} `{int(get_delay('kengnc', cid, 0.01) * 1000)} ms`\n"
        f"• {smallcap('baapnc:')} `{int(get_delay('baapnc', cid, 0.01) * 1000)} ms`\n"
        f"• {smallcap('MentSP:')} `{int(get_delay('mentsp', cid, 0.2) * 1000)} ms`\n"
        f"• {smallcap('PFP:')} `{int(get_delay('pfp', cid, 3.0) * 1000)} ms`\n"
        f"• {smallcap('Spam:')} `{int(get_delay('spam', cid, 0.1) * 1000)} ms`\n"
        f"• {smallcap('GSpam:')} `{int(get_delay('gspam', cid, 0.2) * 1000)} ms`\n"
        f"• {smallcap('ReplyRaid:')} `{int(get_delay('replyraid', cid, 0.2) * 1000)} ms`\n"
        f"• {smallcap('SlideSpam:')} `{int(get_delay('slidespam', cid, 0.15) * 1000)} ms`\n\n"
        f"📊 *{smallcap('Running Tasks:')}*\n"
        f"• {smallcap('NC:')} `{cid in ACTIVE_TASKS['nc']}`\n"
        f"• {smallcap('lordnc:')} `{cid in ACTIVE_TASKS['lordnc']}`\n"
        f"• {smallcap('kengnc:')} `{cid in ACTIVE_TASKS['kengnc']}`\n"
        f"• {smallcap('baapnc:')} `{cid in ACTIVE_TASKS['baapnc']}`\n"
        f"• {smallcap('MentSP:')} `{cid in ACTIVE_TASKS['mentsp']}`\n"
        f"• {smallcap('Multi-NC:')} `{cid in ACTIVE_TASKS['gnc']}`\n"
        f"• {smallcap('Multi-kengnc:')} `{cid in ACTIVE_TASKS['gkengnc']}`\n"
        f"• {smallcap('Multi-baapnc:')} `{cid in ACTIVE_TASKS['gbaapnc']}`\n"
        f"• {smallcap('PFP:')} `{cid in ACTIVE_TASKS['pfp']}`\n"
        f"• {smallcap('Global PFP:')} `{cid in ACTIVE_TASKS['gpfp']}`\n"
        f"• {smallcap('Spam:')} `{cid in ACTIVE_TASKS['spam']}`\n"
        f"• {smallcap('Multi-Spam:')} `{cid in ACTIVE_TASKS['gspam']}`"
    )
    await message.reply(status_msg)


@dp.message(F.text.in_({"!help", "help"}))
async def cmd_help(message: Message):
    if not await can_run_command_in_message(message):
        return
    await message.reply(render_help_home_text(), parse_mode="HTML", reply_markup=build_help_sections_keyboard())


@dp.message(F.text.in_({"!menu", "menu"}))
async def cmd_menu(message: Message):
    if not await can_run_command_in_message(message):
        return

    full_text = render_full_menu_text()
    if len(full_text) <= 4096:
        await message.reply(full_text, parse_mode="HTML")
        return

    chunk_lines: List[str] = []
    current_len = 0
    for line in full_text.splitlines():
        add_len = len(line) + 1
        if current_len + add_len > 4000 and chunk_lines:
            await message.reply("\n".join(chunk_lines), parse_mode="HTML")
            chunk_lines = []
            current_len = 0
        chunk_lines.append(line)
        current_len += add_len
    if chunk_lines:
        await message.reply("\n".join(chunk_lines), parse_mode="HTML")


@dp.callback_query(F.data.startswith("help_sec:"))
async def cb_help_section(callback: CallbackQuery):
    if not callback.from_user or not is_authorized(callback.from_user.id):
        return await callback.answer("Unauthorized", show_alert=True)

    sec_key = (callback.data or "").split(":", 1)[1]
    sec = HELP_SECTION_MAP.get(sec_key)
    if not sec:
        return await callback.answer("Module not found", show_alert=True)

    if callback.message:
        try:
            await callback.message.edit_text(
                render_section_text(sec),
                parse_mode="HTML",
                reply_markup=build_back_to_help_keyboard(sec_key),
            )
        except TelegramBadRequest:
            pass
    await callback.answer(f"{sec['icon']} {sec['title']}")


@dp.callback_query(F.data == "help_home")
async def cb_help_home(callback: CallbackQuery):
    if not callback.from_user or not is_authorized(callback.from_user.id):
        return await callback.answer("Unauthorized", show_alert=True)

    if callback.message:
        try:
            await callback.message.edit_text(
                render_help_home_text(),
                parse_mode="HTML",
                reply_markup=build_help_sections_keyboard(),
            )
        except TelegramBadRequest:
            pass
    await callback.answer()


@dp.callback_query(F.data == "help_full")
async def cb_help_full(callback: CallbackQuery):
    if not callback.from_user or not is_authorized(callback.from_user.id):
        return await callback.answer("Unauthorized", show_alert=True)

    if callback.message:
        await callback.message.answer(render_full_menu_text(), parse_mode="HTML")
    await callback.answer("Full menu sent")


@dp.callback_query(F.data == "help_uptime")
async def cb_help_uptime(callback: CallbackQuery):
    if not callback.from_user or not is_authorized(callback.from_user.id):
        return await callback.answer("Unauthorized", show_alert=True)

    up_str = format_uptime(time.monotonic() - START_TIME)
    await callback.answer(f"⏱️ Uptime: {up_str}", show_alert=True)


# -------------------------------------------------------------
# ROUND-ROBIN SEQUENCE NC WORKERS
# -------------------------------------------------------------

async def auto_emoji_nc_worker(chat_id: int, base_text: str):
    emoji_idx = 0
    bot_idx = 0
    try:
        while True:
            if not BOT_INSTANCES:
                await asyncio.sleep(0.1)
                continue

            emoji = EMOJI_LIST[emoji_idx % len(EMOJI_LIST)]
            new_title = f"{emoji} {base_text} {emoji}"[:128]
            emoji_idx += 1

            bot, bot_idx = next_round_robin_bot(bot_idx)
            await rr_set_chat_title(bot, chat_id, new_title, "NC")

            delay = get_delay("nc", chat_id, 0.01)
            if delay > 0:
                await asyncio.sleep(delay)
            else:
                await asyncio.sleep(0)
    except asyncio.CancelledError:
        pass


@dp.message(F.text.startswith("!nc "))
async def cmd_nc(message: Message):
    if not await can_run_command_in_message(message):
        return

    if message.chat.type not in ["group", "supergroup", "channel"]:
        return await message.reply(smallcap("❌ *Groups/Channels only!*"))

    text = (message.text or "")[4:].strip()
    if not text:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!nc <text>`*")

    stop_task("nc", message.chat.id)
    task = asyncio.create_task(auto_emoji_nc_worker(message.chat.id, text))
    ACTIVE_TASKS["nc"][message.chat.id] = task

    await message.reply(f"🚀 *{smallcap('NC Started!')}*\n*{smallcap('Text:')}* `{text}`")


@dp.message(F.text == "!dnc")
async def cmd_dnc(message: Message):
    if not await can_run_command_in_message(message):
        return
    if stop_task("nc", message.chat.id):
        await message.reply(smallcap("🛑 *NC Stopped.*"))
    else:
        await message.reply(smallcap("⚠️ *No active NC.*"))


async def lordnc_loop_worker(chat_id: int, target_name: str):
    emoji_idx = 0
    bot_idx = 0
    try:
        while True:
            if not BOT_INSTANCES:
                await asyncio.sleep(0.1)
                continue

            raid_template = random.choice(RAID_LIST)
            base_text = raid_template.replace("{name}", target_name)

            current_emoji = EMOJI_LIST[emoji_idx % len(EMOJI_LIST)]
            emoji_idx += 1

            frame_to_set = f"{current_emoji} {base_text} {current_emoji}"[:125]
            bot, bot_idx = next_round_robin_bot(bot_idx)
            await rr_set_chat_title(bot, chat_id, frame_to_set, "LORDNC")

            delay = get_delay("lordnc", chat_id, 0.01)
            if delay > 0:
                await asyncio.sleep(delay)
            else:
                await asyncio.sleep(0)
    except asyncio.CancelledError:
        pass


@dp.message(F.text.startswith("!lordnc "))
async def cmd_lordnc(message: Message):
    if not await can_run_command_in_message(message):
        return
    if message.chat.type not in ["group", "supergroup", "channel"]:
        return await message.reply(smallcap("❌ *Groups/Channels only!*"))

    args = (message.text or "")[8:].strip()
    if not args:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!lordnc <name>`*")

    chat_id = message.chat.id
    stop_task("lordnc", chat_id)

    task = asyncio.create_task(lordnc_loop_worker(chat_id, args))
    ACTIVE_TASKS["lordnc"][chat_id] = task
    await message.reply(f"⚡ *{smallcap('lordnc started for')} `{args}`!*")


@dp.message(F.text == "!dlordnc")
async def cmd_stop_lordnc(message: Message):
    if not await can_run_command_in_message(message):
        return
    if stop_task("lordnc", message.chat.id):
        await message.reply(smallcap("🛑 *lordnc stopped.*"))
    else:
        await message.reply(smallcap("⚠️ *No active lordnc.*"))


async def fixed_heart_nc_worker(chat_id: int, target_name: str, category: str):
    heart_idx = 0
    bot_idx = 0
    template = KENG_NC_TEMPLATE if category == "kengnc" else BAAP_NC_TEMPLATE
    try:
        while True:
            if not BOT_INSTANCES:
                await asyncio.sleep(0.1)
                continue

            heart = HEART_EMOJI_LIST[heart_idx % len(HEART_EMOJI_LIST)]
            title = template.format(name=target_name, heart_emoji=heart)[:128]
            heart_idx += 1

            bot, bot_idx = next_round_robin_bot(bot_idx)
            await rr_set_chat_title(bot, chat_id, title, category)

            delay = get_delay(category, chat_id, 0.01)
            if delay > 0:
                await asyncio.sleep(delay)
            else:
                await asyncio.sleep(0)
    except asyncio.CancelledError:
        pass


async def _start_fixed_heart_nc(message: Message, category: str, command_name: str):
    if not await can_run_command_in_message(message):
        return
    if message.chat.type not in ["group", "supergroup", "channel"]:
        return await message.reply(smallcap("❌ *Groups/Channels only!*"))

    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip():
        return await message.reply(f"❌ *{smallcap('Usage:')} `!{command_name} <name>`*")

    target_name = parts[1].strip()
    stop_task(category, message.chat.id)
    task = asyncio.create_task(fixed_heart_nc_worker(message.chat.id, target_name, category))
    ACTIVE_TASKS[category][message.chat.id] = task
    await message.reply(f"💗 *{smallcap(f'{command_name} started for:')}* `{target_name}`")


@dp.message(F.text.startswith("!kengnc "))
async def cmd_kengnc(message: Message):
    await _start_fixed_heart_nc(message, "kengnc", "kengnc")


@dp.message(F.text == "!dkengnc")
async def cmd_stop_kengnc(message: Message):
    if not await can_run_command_in_message(message):
        return
    if stop_task("kengnc", message.chat.id):
        await message.reply(smallcap("🛑 *kengnc stopped.*"))
    else:
        await message.reply(smallcap("⚠️ *No active kengnc.*"))


@dp.message(F.text.startswith("!baapnc "))
async def cmd_baapnc(message: Message):
    await _start_fixed_heart_nc(message, "baapnc", "baapnc")


@dp.message(F.text == "!dbaapnc")
async def cmd_stop_baapnc(message: Message):
    if not await can_run_command_in_message(message):
        return
    if stop_task("baapnc", message.chat.id):
        await message.reply(smallcap("🛑 *baapnc stopped.*"))
    else:
        await message.reply(smallcap("⚠️ *No active baapnc.*"))


async def mentsp_worker(chat_id: int, target_mention: str):
    bot_idx = 0
    try:
        while True:
            if not BOT_INSTANCES:
                await asyncio.sleep(0.1)
                continue

            current_bot, bot_idx = next_round_robin_bot(bot_idx)
            raid_template = random.choice(RAID_LIST)
            raid_message = raid_template.replace("{name}", target_mention)

            try:
                await current_bot.send_message(chat_id=chat_id, text=raid_message)
            except TelegramRetryAfter as e:
                await asyncio.sleep(min(float(e.retry_after), 0.2))
            except Exception as e:
                logger.error(f"MentSP Error: {e}")

            delay = get_delay("mentsp", chat_id, 0.2)
            await asyncio.sleep(delay if delay > 0 else 0)
    except asyncio.CancelledError:
        pass


@dp.message(F.text.startswith("!mentsp "))
async def cmd_mentsp(message: Message):
    if not await can_run_command_in_message(message):
        return
    if message.chat.type not in ["group", "supergroup", "channel"]:
        return await message.reply(smallcap("❌ *Groups/Channels only!*"))

    args = (message.text or "")[8:].strip()
    if not args:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!mentsp <username>`*")

    chat_id = message.chat.id
    stop_task("mentsp", chat_id)

    task = asyncio.create_task(mentsp_worker(chat_id, args))
    ACTIVE_TASKS["mentsp"][chat_id] = task
    await message.reply(f"🔥 *{smallcap('MentSP ON for')} `{args}`!*")


@dp.message(F.text == "!dment")
async def cmd_dment(message: Message):
    if not await can_run_command_in_message(message):
        return
    if stop_task("mentsp", message.chat.id):
        await message.reply(smallcap("🛑 *MentSP OFF.*"))
    else:
        await message.reply(smallcap("⚠️ *No active MentSP.*"))


# Multi-GC Round-Robin NC Worker
async def multi_nc_worker(base_text: str, owner_chat_id: int):
    bot_idx = 0
    emoji_idx = 0

    try:
        while True:
            if not BOT_INSTANCES or not MULTI_GCS:
                await asyncio.sleep(0.1)
                continue

            current_emoji = EMOJI_LIST[emoji_idx % len(EMOJI_LIST)]
            new_title = f"{current_emoji} {base_text} {current_emoji}"[:128]
            emoji_idx += 1

            for chat_id in list(MULTI_GCS):
                current_bot, bot_idx = next_round_robin_bot(bot_idx)
                await rr_set_chat_title(current_bot, chat_id, new_title, "GNC")

            delay = get_delay("gnc", owner_chat_id, 0.01)
            await asyncio.sleep(delay if delay > 0 else 0)
    except asyncio.CancelledError:
        pass


@dp.message(F.text.startswith("!gnc "))
async def cmd_gnc(message: Message):
    if not await can_run_command_in_message(message):
        return

    if not MULTI_GCS:
        return await message.reply(f"❌ *{smallcap('No saved GCs!')}*")

    text = (message.text or "")[5:].strip()
    if not text:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!gnc <text>`*")

    stop_task("gnc", message.chat.id)
    task = asyncio.create_task(multi_nc_worker(text, message.chat.id))
    ACTIVE_TASKS["gnc"][message.chat.id] = task

    await message.reply(f"🌐 *{smallcap('Multi-GC NC ON!')}*\n*{smallcap('GCs:')}* `{len(MULTI_GCS)}` | *{smallcap('Text:')}* `{text}`")


# Multi-GC Round-Robin fixed-heart NC workers
async def multi_fixed_heart_nc_worker(target_name: str, category: str, owner_chat_id: int):
    bot_idx = 0
    heart_idx = 0
    template = KENG_NC_TEMPLATE if category == "gkengnc" else BAAP_NC_TEMPLATE
    try:
        while True:
            if not BOT_INSTANCES or not MULTI_GCS:
                await asyncio.sleep(0.1)
                continue

            heart = HEART_EMOJI_LIST[heart_idx % len(HEART_EMOJI_LIST)]
            title = template.format(name=target_name, heart_emoji=heart)[:128]
            heart_idx += 1

            for chat_id in list(MULTI_GCS):
                bot, bot_idx = next_round_robin_bot(bot_idx)
                await rr_set_chat_title(bot, chat_id, title, category)

            delay = get_delay(category, owner_chat_id, 0.01)
            await asyncio.sleep(delay if delay > 0 else 0)
    except asyncio.CancelledError:
        pass


async def _start_multi_fixed_heart_nc(message: Message, category: str, command_name: str):
    if not await can_run_command_in_message(message):
        return
    if not MULTI_GCS:
        return await message.reply(f"❌ *{smallcap('No saved GCs!')}*")

    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2 or not parts[1].strip():
        return await message.reply(f"❌ *{smallcap('Usage:')} `!{command_name} <name>`*")

    target_name = parts[1].strip()
    stop_task(category, message.chat.id)
    task = asyncio.create_task(multi_fixed_heart_nc_worker(target_name, category, message.chat.id))
    ACTIVE_TASKS[category][message.chat.id] = task
    await message.reply(
        f"🌐 *{smallcap(f'{command_name} ON!')}*\n"
        f"*{smallcap('GCs:')}* `{len(MULTI_GCS)}` | *{smallcap('Name:')}* `{target_name}`"
    )


@dp.message(F.text.startswith("!gkengnc "))
async def cmd_gkengnc(message: Message):
    await _start_multi_fixed_heart_nc(message, "gkengnc", "gkengnc")


@dp.message(F.text == "!dgkengnc")
async def cmd_stop_gkengnc(message: Message):
    if not await can_run_command_in_message(message):
        return
    if stop_task("gkengnc", message.chat.id):
        await message.reply(smallcap("🛑 *gkengnc OFF.*"))
    else:
        await message.reply(smallcap("⚠️ *No active gkengnc.*"))


@dp.message(F.text.startswith("!gbaapnc "))
async def cmd_gbaapnc(message: Message):
    await _start_multi_fixed_heart_nc(message, "gbaapnc", "gbaapnc")


@dp.message(F.text == "!dgbaapnc")
async def cmd_stop_gbaapnc(message: Message):
    if not await can_run_command_in_message(message):
        return
    if stop_task("gbaapnc", message.chat.id):
        await message.reply(smallcap("🛑 *gbaapnc OFF.*"))
    else:
        await message.reply(smallcap("⚠️ *No active gbaapnc.*"))


# Continuous ON/OFF Multi-GC Spam Worker
async def multi_spam_worker(text: str, owner_chat_id: int):
    bot_idx = 0
    try:
        while True:
            if not BOT_INSTANCES or not MULTI_GCS:
                await asyncio.sleep(0.1)
                continue
            for chat_id in list(MULTI_GCS):
                current_bot, bot_idx = next_round_robin_bot(bot_idx)
                try:
                    await current_bot.send_message(chat_id, text)
                except TelegramRetryAfter as e:
                    await asyncio.sleep(min(float(e.retry_after), 0.2))
                except Exception:
                    pass
                await asyncio.sleep(0.05)
            delay = get_delay("gspam", owner_chat_id, 0.2)
            await asyncio.sleep(delay if delay > 0 else 0)
    except asyncio.CancelledError:
        pass


@dp.message(F.text.startswith("!gspam "))
async def cmd_gspam(message: Message):
    if not await can_run_command_in_message(message):
        return

    if not MULTI_GCS:
        return await message.reply(f"❌ *{smallcap('No saved GCs!')}*")

    text = (message.text or "")[7:].strip()
    if not text:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!gspam <text>`*")

    stop_task("gspam", message.chat.id)
    task = asyncio.create_task(multi_spam_worker(text, message.chat.id))
    ACTIVE_TASKS["gspam"][message.chat.id] = task

    await message.reply(f"🔥 *{smallcap('Multi-GC Spam ON!')}*\n*{smallcap('GCs:')}* `{len(MULTI_GCS)}` | *{smallcap('Stop:')}* `!dgspam`")


@dp.message(F.text == "!dgspam")
async def cmd_dgspam(message: Message):
    if not await can_run_command_in_message(message):
        return
    if stop_task("gspam", message.chat.id):
        await message.reply(smallcap("🛑 *Multi-GC Spam OFF.*"))
    else:
        await message.reply(smallcap("⚠️ *No active Multi-GC spam.*"))


# -------------------------------------------------------------
# GLOBAL PFP & MODERATION (FOR ALL SAVED CHATS)
# -------------------------------------------------------------

@dp.message(F.text == "!gsavepfp")
async def cmd_gsavepfp(message: Message):
    if not await can_run_command_in_message(message):
        return

    if not message.reply_to_message or not message.reply_to_message.photo:
        return await message.reply(f"❌ *{smallcap('Reply to a photo with')} `!gsavepfp`!*")

    photo = message.reply_to_message.photo[-1]
    file_id = photo.file_id

    try:
        bot = BOT_INSTANCES[0]
        file_info = await bot.get_file(file_id)
        file_path = os.path.join(TEMP_DIR, f"global_{int(time.time())}_{random.randint(100,999)}.jpg")
        await bot.download(file_info, destination=file_path)

        GLOBAL_SAVED_PFPS.append(file_path)
        total_saved = len(GLOBAL_SAVED_PFPS)

        await message.reply(f"✅ *{smallcap('Global Photo Saved! Total:')}* `{total_saved}`")
    except Exception as e:
        await message.reply(f"❌ *{smallcap('Failed:')}* `{e}`")


@dp.message(F.text == "!gdelpfp")
async def cmd_gdelpfp(message: Message):
    if not await can_run_command_in_message(message):
        return

    if GLOBAL_SAVED_PFPS:
        for path in GLOBAL_SAVED_PFPS:
            try:
                if os.path.exists(path):
                    os.remove(path)
            except Exception:
                pass
        GLOBAL_SAVED_PFPS.clear()
        await message.reply(smallcap("🗑️ *Global PFP photos deleted!*"))
    else:
        await message.reply(smallcap("⚠️ *No global PFP photos.*"))


async def gpfp_worker(delay_chat_id: int):
    bot_idx = 0
    path_idx = 0

    try:
        while True:
            if not GLOBAL_SAVED_PFPS or not MULTI_GCS or not BOT_INSTANCES:
                await asyncio.sleep(1)
                continue

            current_path = GLOBAL_SAVED_PFPS[path_idx % len(GLOBAL_SAVED_PFPS)]
            path_idx += 1

            for chat_id in list(MULTI_GCS):
                current_bot, bot_idx = next_round_robin_bot(bot_idx)
                try:
                    if os.path.exists(current_path):
                        photo = FSInputFile(current_path)
                        await current_bot.set_chat_photo(chat_id=chat_id, photo=photo)
                except TelegramRetryAfter as e:
                    await asyncio.sleep(e.retry_after)
                except Exception as e:
                    logger.error(f"Global PFP Error in {chat_id}: {e}")
                await asyncio.sleep(0.2)

            await asyncio.sleep(get_delay("gpfp", delay_chat_id, 3.0))

    except asyncio.CancelledError:
        pass


@dp.message(F.text == "!gpfp")
async def cmd_gpfp(message: Message):
    if not await can_run_command_in_message(message):
        return
    if not MULTI_GCS:
        return await message.reply(f"❌ *{smallcap('No saved GCs!')}*")
    if not GLOBAL_SAVED_PFPS:
        return await message.reply(f"❌ *{smallcap('No global photos saved!')}*")

    stop_task("gpfp", message.chat.id)

    task = asyncio.create_task(gpfp_worker(message.chat.id))
    ACTIVE_TASKS["gpfp"][message.chat.id] = task

    await message.reply(f"🌐 *{smallcap('Global PFP ON!')}* (`{len(GLOBAL_SAVED_PFPS)}` {smallcap('photos')})")


@dp.message(F.text == "!gdpfp")
async def cmd_gdpfp(message: Message):
    if not await can_run_command_in_message(message):
        return
    stopped = False
    for cid in list(ACTIVE_TASKS["gpfp"].keys()):
        if stop_task("gpfp", cid):
            stopped = True
    if stopped:
        await message.reply(smallcap("🛑 *Global PFP OFF.*"))
    else:
        await message.reply(smallcap("⚠️ *No active Global PFP.*"))


@dp.message(F.text.startswith("!gban"))
async def cmd_gban(message: Message):
    if not await can_run_command_in_message(message):
        return
    if not MULTI_GCS:
        return await message.reply(f"❌ *{smallcap('No saved GCs!')}*")
    target_id = extract_target_user_id(message)
    if not target_id:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!gban <user_id>`*")

    success, failed = 0, 0
    for chat_id in list(MULTI_GCS):
        try:
            await message.bot.ban_chat_member(chat_id=chat_id, user_id=target_id)
            success += 1
        except Exception:
            failed += 1
    await message.reply(f"🚫 *{smallcap('Global Ban:')}* `{target_id}`\n• {smallcap('Success:')} `{success}` | {smallcap('Failed:')} `{failed}`")


@dp.message(F.text.startswith("!gunban"))
async def cmd_gunban(message: Message):
    if not await can_run_command_in_message(message):
        return
    if not MULTI_GCS:
        return await message.reply(f"❌ *{smallcap('No saved GCs!')}*")
    target_id = extract_target_user_id(message)
    if not target_id:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!gunban <user_id>`*")

    success, failed = 0, 0
    for chat_id in list(MULTI_GCS):
        try:
            await message.bot.unban_chat_member(chat_id=chat_id, user_id=target_id, only_if_banned=True)
            success += 1
        except Exception:
            failed += 1
    await message.reply(f"✅ *{smallcap('Global Unban:')}* `{target_id}`\n• {smallcap('Success:')} `{success}` | {smallcap('Failed:')} `{failed}`")


@dp.message(F.text.startswith("!gkick"))
async def cmd_gkick(message: Message):
    if not await can_run_command_in_message(message):
        return
    if not MULTI_GCS:
        return await message.reply(f"❌ *{smallcap('No saved GCs!')}*")
    target_id = extract_target_user_id(message)
    if not target_id:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!gkick <user_id>`*")

    success, failed = 0, 0
    for chat_id in list(MULTI_GCS):
        try:
            await message.bot.ban_chat_member(chat_id=chat_id, user_id=target_id)
            await message.bot.unban_chat_member(chat_id=chat_id, user_id=target_id)
            success += 1
        except Exception:
            failed += 1
    await message.reply(f"🥾 *{smallcap('Global Kick:')}* `{target_id}`\n• {smallcap('Success:')} `{success}` | {smallcap('Failed:')} `{failed}`")


@dp.message(F.text.startswith("!gpromote"))
async def cmd_gpromote(message: Message):
    if not await can_run_command_in_message(message):
        return
    if not MULTI_GCS:
        return await message.reply(f"❌ *{smallcap('No saved GCs!')}*")
    target_id = extract_target_user_id(message)
    if not target_id:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!gpromote <user_id> [title]`*")

    args = (message.text or "").split(maxsplit=2)
    if message.reply_to_message:
        raw_args = (message.text or "").split(maxsplit=1)
        custom_title = raw_args[1] if len(raw_args) > 1 else "Admin"
    else:
        custom_title = args[2] if len(args) > 2 else "Admin"

    success, failed = 0, 0
    for chat_id in list(MULTI_GCS):
        try:
            await message.bot.promote_chat_member(
                chat_id=chat_id,
                user_id=target_id,
                can_manage_chat=True,
                can_delete_messages=True,
                can_manage_video_chats=True,
                can_restrict_members=True,
                can_promote_members=False,
                can_change_info=True,
                can_invite_users=True,
                can_pin_messages=True,
                is_anonymous=False,
            )
            try:
                await message.bot.set_chat_administrator_custom_title(
                    chat_id=chat_id,
                    user_id=target_id,
                    custom_title=custom_title,
                )
            except Exception:
                pass
            success += 1
        except Exception:
            failed += 1
    await message.reply(f"👑 *{smallcap('Global Promote:')}* `{target_id}` (`{custom_title}`)\n• {smallcap('Success:')} `{success}` | {smallcap('Failed:')} `{failed}`")


@dp.message(F.text.startswith("!gdemote"))
async def cmd_gdemote(message: Message):
    if not await can_run_command_in_message(message):
        return
    if not MULTI_GCS:
        return await message.reply(f"❌ *{smallcap('No saved GCs!')}*")
    target_id = extract_target_user_id(message)
    if not target_id:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!gdemote <user_id>`*")

    success, failed = 0, 0
    for chat_id in list(MULTI_GCS):
        try:
            await message.bot.promote_chat_member(
                chat_id=chat_id,
                user_id=target_id,
                can_manage_chat=False,
                can_delete_messages=False,
                can_manage_video_chats=False,
                can_restrict_members=False,
                can_promote_members=False,
                can_change_info=False,
                can_invite_users=False,
                can_pin_messages=False,
            )
            success += 1
        except Exception:
            failed += 1
    await message.reply(f"🛡️ *{smallcap('Global Demote:')}* `{target_id}`\n• {smallcap('Success:')} `{success}` | {smallcap('Failed:')} `{failed}`")


@dp.message(F.text.startswith("!gmute"))
async def cmd_gmute(message: Message):
    if not await can_run_command_in_message(message):
        return
    if not MULTI_GCS:
        return await message.reply(f"❌ *{smallcap('No saved GCs!')}*")
    target_id = extract_target_user_id(message)
    if not target_id:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!gmute <user_id> [min]`*")

    args = (message.text or "").split()
    duration_minutes = 60
    if len(args) > 2 and args[2].isdigit():
        duration_minutes = int(args[2])
    elif len(args) > 1 and args[1].isdigit() and not message.reply_to_message:
        duration_minutes = int(args[1])

    until_time = timedelta(minutes=duration_minutes)
    success, failed = 0, 0
    for chat_id in list(MULTI_GCS):
        try:
            await message.bot.restrict_chat_member(
                chat_id=chat_id,
                user_id=target_id,
                permissions=ChatPermissions(can_send_messages=False),
                until_date=until_time,
            )
            success += 1
        except Exception:
            failed += 1
    await message.reply(f"🤐 *{smallcap('Global Mute:')}* `{target_id}` ({duration_minutes}m)\n• {smallcap('Success:')} `{success}` | {smallcap('Failed:')} `{failed}`")


@dp.message(F.text.startswith("!gunmute"))
async def cmd_gunmute(message: Message):
    if not await can_run_command_in_message(message):
        return
    if not MULTI_GCS:
        return await message.reply(f"❌ *{smallcap('No saved GCs!')}*")
    target_id = extract_target_user_id(message)
    if not target_id:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!gunmute <user_id>`*")

    success, failed = 0, 0
    for chat_id in list(MULTI_GCS):
        try:
            await message.bot.restrict_chat_member(
                chat_id=chat_id,
                user_id=target_id,
                permissions=ChatPermissions(
                    can_send_messages=True,
                    can_send_media_messages=True,
                    can_send_other_messages=True,
                    can_add_web_page_previews=True,
                ),
            )
            success += 1
        except Exception:
            failed += 1
    await message.reply(f"🔊 *{smallcap('Global Unmute:')}* `{target_id}`\n• {smallcap('Success:')} `{success}` | {smallcap('Failed:')} `{failed}`")


@dp.message(F.text == "!savepfp")
async def cmd_savepfp(message: Message):
    if not await can_run_command_in_message(message):
        return

    if not message.reply_to_message or not message.reply_to_message.photo:
        return await message.reply(f"❌ *{smallcap('Reply to a photo with')} `!savepfp`!*")

    chat_id = message.chat.id
    photo = message.reply_to_message.photo[-1]
    file_id = photo.file_id

    try:
        bot = BOT_INSTANCES[0]
        file_info = await bot.get_file(file_id)
        file_path = os.path.join(TEMP_DIR, f"{chat_id}_{int(time.time())}.jpg")
        await bot.download(file_info, destination=file_path)

        if chat_id not in SAVED_PFPS:
            SAVED_PFPS[chat_id] = []

        SAVED_PFPS[chat_id].append(file_path)
        total_saved = len(SAVED_PFPS[chat_id])

        await message.reply(f"✅ *{smallcap('Photo Saved! Total:')}* `{total_saved}`")
    except Exception as e:
        await message.reply(f"❌ *{smallcap('Failed:')}* `{e}`")


@dp.message(F.text == "!delsavepfp")
async def cmd_delsavepfp(message: Message):
    if not await can_run_command_in_message(message):
        return

    chat_id = message.chat.id
    if chat_id in SAVED_PFPS and SAVED_PFPS[chat_id]:
        for path in SAVED_PFPS[chat_id]:
            try:
                if os.path.exists(path):
                    os.remove(path)
            except Exception:
                pass
        SAVED_PFPS[chat_id].clear()
        await message.reply(smallcap("🗑️ *Saved PFP photos deleted!*"))
    else:
        await message.reply(smallcap("⚠️ *No saved PFP photos.*"))


async def pfp_worker(chat_id: int, image_paths: List[str]):
    bot_idx = 0
    path_idx = 0

    try:
        while True:
            if not BOT_INSTANCES:
                await asyncio.sleep(0.5)
                continue

            current_bot, bot_idx = next_round_robin_bot(bot_idx)
            current_path = image_paths[path_idx % len(image_paths)]
            path_idx += 1

            try:
                if os.path.exists(current_path):
                    photo = FSInputFile(current_path)
                    await current_bot.set_chat_photo(chat_id=chat_id, photo=photo)
            except TelegramRetryAfter as e:
                await asyncio.sleep(e.retry_after)
            except TelegramBadRequest as e:
                logger.error(f"PFP Error: {e}")
            except Exception as e:
                logger.error(f"PFP Error: {e}")

            await asyncio.sleep(get_delay("pfp", chat_id, 3.0))

    except asyncio.CancelledError:
        pass


@dp.message(F.text == "!pfp")
async def cmd_pfp(message: Message):
    if not await can_run_command_in_message(message):
        return

    chat_id = message.chat.id
    if chat_id not in SAVED_PFPS or not SAVED_PFPS[chat_id]:
        return await message.reply(f"❌ *{smallcap('No saved photos!')}*")

    stop_task("pfp", chat_id)

    task = asyncio.create_task(pfp_worker(chat_id, SAVED_PFPS[chat_id]))
    ACTIVE_TASKS["pfp"][chat_id] = task

    await message.reply(f"🖼️ *{smallcap('PFP ON!')}* (`{len(SAVED_PFPS[chat_id])}` {smallcap('photos')})")


@dp.message(F.text == "!dpfp")
async def cmd_dpfp(message: Message):
    if not await can_run_command_in_message(message):
        return
    if stop_task("pfp", message.chat.id):
        await message.reply(smallcap("🛑 *PFP OFF.*"))
    else:
        await message.reply(smallcap("⚠️ *No active PFP.*"))


@dp.message(F.text.startswith("!ban"))
async def cmd_ban(message: Message):
    if not await can_run_command_in_message(message):
        return
    target_id = extract_target_user_id(message)
    if not target_id:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!ban <user_id>`*")
    try:
        await message.bot.ban_chat_member(chat_id=message.chat.id, user_id=target_id)
        await message.reply(f"🚫 *{smallcap('Banned:')}* `{target_id}`")
    except Exception as e:
        await message.reply(f"❌ *{smallcap('Error:')}* `{e}`")


@dp.message(F.text.startswith("!unban"))
async def cmd_unban(message: Message):
    if not await can_run_command_in_message(message):
        return
    target_id = extract_target_user_id(message)
    if not target_id:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!unban <user_id>`*")
    try:
        await message.bot.unban_chat_member(chat_id=message.chat.id, user_id=target_id, only_if_banned=True)
        await message.reply(f"✅ *{smallcap('Unbanned:')}* `{target_id}`")
    except Exception as e:
        await message.reply(f"❌ *{smallcap('Error:')}* `{e}`")


@dp.message(F.text.startswith("!kick"))
async def cmd_kick(message: Message):
    if not await can_run_command_in_message(message):
        return
    target_id = extract_target_user_id(message)
    if not target_id:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!kick <user_id>`*")
    try:
        await message.bot.ban_chat_member(chat_id=message.chat.id, user_id=target_id)
        await message.bot.unban_chat_member(chat_id=message.chat.id, user_id=target_id)
        await message.reply(f"🥾 *{smallcap('Kicked:')}* `{target_id}`")
    except Exception as e:
        await message.reply(f"❌ *{smallcap('Error:')}* `{e}`")


@dp.message(F.text.startswith("!promote"))
async def cmd_promote(message: Message):
    if not await can_run_command_in_message(message):
        return
    target_id = extract_target_user_id(message)
    if not target_id:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!promote [title]`*")

    args = (message.text or "").split(maxsplit=1)
    custom_title = args[1] if len(args) > 1 and not message.reply_to_message else "Admin"
    if message.reply_to_message and len(args) > 1:
        custom_title = args[1]

    try:
        await message.bot.promote_chat_member(
            chat_id=message.chat.id,
            user_id=target_id,
            can_manage_chat=True,
            can_delete_messages=True,
            can_manage_video_chats=True,
            can_restrict_members=True,
            can_promote_members=False,
            can_change_info=True,
            can_invite_users=True,
            can_pin_messages=True,
            is_anonymous=False,
        )
        try:
            await message.bot.set_chat_administrator_custom_title(
                chat_id=message.chat.id,
                user_id=target_id,
                custom_title=custom_title,
            )
        except Exception:
            pass

        await message.reply(f"👑 *{smallcap('Promoted:')}* `{target_id}` (`{custom_title}`)")
    except Exception as e:
        await message.reply(f"❌ *{smallcap('Error:')}* `{e}`")


@dp.message(F.text == "!upall")
async def cmd_upall(message: Message):
    if not await can_run_command_in_message(message):
        return

    if message.chat.type not in ["group", "supergroup"]:
        return await message.reply(smallcap("❌ *Groups/Supergroups only!*"))

    if not BOT_INSTANCES:
        return await message.reply(smallcap("⚠️ *No active bots!*"))

    chat_id = message.chat.id
    admin_bot: Optional[Bot] = None

    for candidate in BOT_INSTANCES:
        try:
            member = await candidate.get_chat_member(chat_id=chat_id, user_id=candidate.id)
            if getattr(member, "status", None) in {"administrator", "creator"}:
                admin_bot = candidate
                break
        except Exception:
            continue

    if not admin_bot:
        return await message.reply(smallcap("❌ *No admin bot found in this GC!*"))

    promoted = 0
    failed = 0
    skipped = 0

    for target_bot in BOT_INSTANCES:
        if target_bot.id == admin_bot.id:
            skipped += 1
            continue
        try:
            await admin_bot.promote_chat_member(
                chat_id=chat_id,
                user_id=target_bot.id,
                can_manage_chat=True,
                can_delete_messages=True,
                can_manage_video_chats=True,
                can_restrict_members=True,
                can_promote_members=True,
                can_change_info=True,
                can_invite_users=True,
                can_pin_messages=True,
                is_anonymous=False,
            )
            promoted += 1
        except Exception as e:
            logger.debug("upall promote failed for %s: %s", target_bot.id, e)
            failed += 1

    await message.reply(
        f"⬆️ *{smallcap('Upall Completed!')}*\n"
        f"• {smallcap('Promoted:')} `{promoted}`\n"
        f"• {smallcap('Skipped:')} `{skipped}`\n"
        f"• {smallcap('Failed:')} `{failed}`"
    )


@dp.message(F.text.startswith("!demote"))
async def cmd_demote(message: Message):
    if not await can_run_command_in_message(message):
        return
    target_id = extract_target_user_id(message)
    if not target_id:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!demote <user_id>`*")
    try:
        await message.bot.promote_chat_member(
            chat_id=message.chat.id,
            user_id=target_id,
            can_manage_chat=False,
            can_delete_messages=False,
            can_manage_video_chats=False,
            can_restrict_members=False,
            can_promote_members=False,
            can_change_info=False,
            can_invite_users=False,
            can_pin_messages=False,
        )
        await message.reply(f"🛡️ *{smallcap('Demoted:')}* `{target_id}`")
    except Exception as e:
        await message.reply(f"❌ *{smallcap('Error:')}* `{e}`")


@dp.message(F.text.startswith("!mute"))
async def cmd_mute(message: Message):
    if not await can_run_command_in_message(message):
        return
    target_id = extract_target_user_id(message)
    if not target_id:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!mute <user_id> [min]`*")

    args = (message.text or "").split()
    duration_minutes = 60
    if len(args) > 2 and args[2].isdigit():
        duration_minutes = int(args[2])
    elif len(args) > 1 and args[1].isdigit() and not message.reply_to_message:
        duration_minutes = int(args[1])

    try:
        until_time = timedelta(minutes=duration_minutes)
        await message.bot.restrict_chat_member(
            chat_id=message.chat.id,
            user_id=target_id,
            permissions=ChatPermissions(can_send_messages=False),
            until_date=until_time,
        )
        await message.reply(f"🤐 *{smallcap('Muted:')}* `{target_id}` ({duration_minutes}m)")
    except Exception as e:
        await message.reply(f"❌ *{smallcap('Error:')}* `{e}`")


@dp.message(F.text.startswith("!unmute"))
async def cmd_unmute(message: Message):
    if not await can_run_command_in_message(message):
        return
    target_id = extract_target_user_id(message)
    if not target_id:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!unmute <user_id>`*")
    try:
        await message.bot.restrict_chat_member(
            chat_id=message.chat.id,
            user_id=target_id,
            permissions=ChatPermissions(
                can_send_messages=True,
                can_send_media_messages=True,
                can_send_other_messages=True,
                can_add_web_page_previews=True,
            ),
        )
        await message.reply(f"🔊 *{smallcap('Unmuted:')}* `{target_id}`")
    except Exception as e:
        await message.reply(f"❌ *{smallcap('Error:')}* `{e}`")


@dp.message(F.text == "!pin")
async def cmd_pin(message: Message):
    if not await can_run_command_in_message(message):
        return
    if not message.reply_to_message:
        return await message.reply(smallcap("❌ *Reply to a message!*"))
    try:
        await message.bot.pin_chat_message(chat_id=message.chat.id, message_id=message.reply_to_message.message_id)
        await message.reply(smallcap("📌 *Pinned.*"))
    except Exception as e:
        await message.reply(f"❌ *{smallcap('Error:')}* `{e}`")


@dp.message(F.text == "!unpin")
async def cmd_unpin(message: Message):
    if not await can_run_command_in_message(message):
        return
    try:
        await message.bot.unpin_chat_message(chat_id=message.chat.id)
        await message.reply(smallcap("📌 *Unpinned.*"))
    except Exception as e:
        await message.reply(f"❌ *{smallcap('Error:')}* `{e}`")


@dp.message(F.text == "!purge")
async def cmd_purge(message: Message):
    if not await can_run_command_in_message(message):
        return
    if not message.reply_to_message:
        return await message.reply(smallcap("❌ *Reply to target message!*"))

    start_id = message.reply_to_message.message_id
    end_id = message.message_id
    deleted_count = 0

    for msg_id in range(start_id, end_id + 1):
        try:
            await message.bot.delete_message(chat_id=message.chat.id, message_id=msg_id)
            deleted_count += 1
        except Exception:
            pass

    status_msg = await message.answer(f"🗑️ *{smallcap(f'Purged {deleted_count} messages!')}*")
    await asyncio.sleep(3)
    try:
        await status_msg.delete()
    except Exception:
        pass


@dp.message(F.text.startswith("!react "))
async def cmd_react_target(message: Message):
    if not await can_run_command_in_message(message):
        return

    if not message.reply_to_message or not message.reply_to_message.from_user:
        return await message.reply(f"❌ *{smallcap('Reply with')} `!react <emoji>`*")

    args = (message.text or "").split(maxsplit=1)
    if len(args) < 2:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!react <emoji>`*")

    emoji = args[1].strip()
    target_user = message.reply_to_message.from_user

    ACTIVE_REACTIONS[message.chat.id] = {
        "mode": "target",
        "target_id": target_user.id,
        "emoji": emoji,
    }

    await message.reply(f"🎯 *{smallcap('React ON:')}* `{target_user.first_name}` ({emoji})")


@dp.message(F.text.startswith("!reactall "))
async def cmd_react_all(message: Message):
    if not await can_run_command_in_message(message):
        return

    args = (message.text or "").split(maxsplit=1)
    if len(args) < 2:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!reactall <emoji>`*")

    emoji = args[1].strip()

    ACTIVE_REACTIONS[message.chat.id] = {
        "mode": "all",
        "target_id": None,
        "emoji": emoji,
    }

    await message.reply(f"🔥 *{smallcap('ReactAll ON:')}* {emoji}")


@dp.message(F.text == "!dreact")
async def cmd_stop_react(message: Message):
    if not await can_run_command_in_message(message):
        return

    if message.chat.id in ACTIVE_REACTIONS:
        ACTIVE_REACTIONS.pop(message.chat.id)
        await message.reply(smallcap("🛑 *Reactions OFF.*"))
    else:
        await message.reply(smallcap("⚠️ *No active reactions.*"))


# -------------------------------------------------------------
# CONTINUOUS ON/OFF MULTI-BOT SPAM & DSPAM
# -------------------------------------------------------------

async def spam_worker(chat_id: int, text: str):
    bot_idx = 0
    try:
        while True:
            if not BOT_INSTANCES:
                await asyncio.sleep(0.1)
                continue
            current_bot, bot_idx = next_round_robin_bot(bot_idx)
            try:
                await current_bot.send_message(chat_id, text)
            except TelegramRetryAfter as e:
                await asyncio.sleep(min(float(e.retry_after), 0.2))
            except Exception as e:
                logger.error(f"Spam Error: {e}")

            delay = get_delay("spam", chat_id, 0.1)
            await asyncio.sleep(delay if delay > 0 else 0)
    except asyncio.CancelledError:
        pass
    finally:
        ACTIVE_TASKS["spam"].pop(chat_id, None)


@dp.message(F.text.startswith("!spam "))
async def cmd_spam(message: Message):
    if not await can_run_command_in_message(message):
        return
    text = (message.text or "")[6:].strip()
    if not text:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!spam <text>`*")

    stop_task("spam", message.chat.id)
    task = asyncio.create_task(spam_worker(message.chat.id, text))
    ACTIVE_TASKS["spam"][message.chat.id] = task
    await message.reply(f"🔥 *{smallcap('Spam ON!')}*\n*{smallcap('Stop:')}* `!dspam`")


@dp.message(F.text == "!dspam")
async def cmd_dspam(message: Message):
    if not await can_run_command_in_message(message):
        return
    if stop_task("spam", message.chat.id):
        await message.reply(smallcap("🛑 *Spam OFF.*"))
    else:
        await message.reply(smallcap("⚠️ *No active spam.*"))


async def slidespam_worker(chat_id: int, target_msg_id: int, full_text: str):
    bot_idx = 0
    try:
        while True:
            if not BOT_INSTANCES:
                await asyncio.sleep(0.1)
                continue
            current_bot, bot_idx = next_round_robin_bot(bot_idx)
            try:
                await current_bot.send_message(
                    chat_id=chat_id,
                    text=full_text,
                    reply_to_message_id=target_msg_id,
                )
            except Exception as e:
                logger.error(f"SlideSpam Error: {e}")
            delay = get_delay("slidespam", chat_id, 0.15)
            await asyncio.sleep(delay if delay > 0 else 0)
    except asyncio.CancelledError:
        pass


@dp.message(F.text.startswith("!slidespam "))
async def cmd_slidespam(message: Message):
    if not await can_run_command_in_message(message):
        return
    if not message.reply_to_message:
        return await message.reply(smallcap("❌ *Reply to target message!*"))

    full_text = (message.text or "")[len("!slidespam "):].strip()
    if not full_text:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!slidespam <text>`*")

    target_msg_id = message.reply_to_message.message_id
    stop_task("slidespam", message.chat.id)

    task = asyncio.create_task(slidespam_worker(message.chat.id, target_msg_id, full_text))
    ACTIVE_TASKS["slidespam"][message.chat.id] = task
    await message.reply(smallcap("🎞️ *SlideSpam ON!*"))


@dp.message(F.text == "!dslidespam")
async def cmd_dslidespam(message: Message):
    if not await can_run_command_in_message(message):
        return
    if stop_task("slidespam", message.chat.id):
        await message.reply(smallcap("🛑 *SlideSpam OFF.*"))
    else:
        await message.reply(smallcap("⚠️ *No active SlideSpam.*"))


@dp.message(F.text.startswith("!replyraid "))
async def cmd_replyraid(message: Message):
    if not await can_run_command_in_message(message):
        return
    prefix_name = (message.text or "")[11:].strip()
    if not prefix_name:
        return await message.reply(f"❌ *{smallcap('Usage:')} `!replyraid <name>`*")

    if not message.reply_to_message or not message.reply_to_message.from_user:
        return await message.reply(smallcap("⚠️ *Reply to target user!*"))

    target_user = message.reply_to_message.from_user
    ACTIVE_RAIDS[message.chat.id] = {
        "target_user_id": target_user.id,
        "prefix_name": prefix_name,
    }

    await message.reply(f"⚔️ *{smallcap('Reply Raid ON!')}*\n*{smallcap('Target:')}* `{target_user.first_name}`")


@dp.message(F.text == "!dreplyraid")
async def cmd_dreplyraid(message: Message):
    if not await can_run_command_in_message(message):
        return
    if message.chat.id in ACTIVE_RAIDS:
        ACTIVE_RAIDS.pop(message.chat.id)
        await message.reply(smallcap("🛑 *Reply Raid OFF.*"))
    else:
        await message.reply(smallcap("⚠️ *No active reply raid.*"))


@dp.message()
async def combined_global_listener(message: Message):
    chat_id = message.chat.id

    # 1. Handle Auto Reactions
    if chat_id in ACTIVE_REACTIONS and BOT_INSTANCES:
        config = ACTIVE_REACTIONS[chat_id]
        mode = config["mode"]
        target_id = config["target_id"]
        emoji = config["emoji"]

        should_react = False
        if mode == "all":
            should_react = True
        elif mode == "target" and message.from_user and message.from_user.id == target_id:
            should_react = True

        if should_react:
            current_bot = BOT_INSTANCES[message.message_id % len(BOT_INSTANCES)]
            try:
                await current_bot.set_message_reaction(
                    chat_id=chat_id,
                    message_id=message.message_id,
                    reaction=[ReactionTypeEmoji(emoji=emoji)],
                )
            except Exception as e:
                logger.error(f"Reaction Error: {e}")

    # 2. Handle Reply Raid
    if chat_id in ACTIVE_RAIDS:
        raid_info = ACTIVE_RAIDS[chat_id]
        if message.from_user and message.from_user.id == raid_info["target_user_id"]:
            prefix_name = raid_info["prefix_name"]

            raid_template = random.choice(RAID_LIST)
            raid_text = raid_template.replace("{name}", prefix_name)

            delay = get_delay("replyraid", chat_id, 0.2)
            await asyncio.sleep(delay)

            await message.reply(raid_text)


# -------------------------------------------------------------
# MAIN MULTI-BOT STARTER ENGINE
# -------------------------------------------------------------

async def main():
    global BOT_INSTANCES, START_TIME
    START_TIME = time.monotonic()

    for token in BOT_TOKENS:
        if token and not token.startswith("YOUR_BOT_TOKEN"):
            BOT_INSTANCES.append(Bot(token=token))

    if not BOT_INSTANCES:
        return logger.error("No valid Bot Tokens found in BOT_TOKENS list!")

    print("\n" + "=" * 50, flush=True)
    print(" " * 9 + "LORD AK V5 RUNNING", flush=True)
    print("=" * 50, flush=True)

    for index, bot in enumerate(BOT_INSTANCES, start=1):
        try:
            bot_info = await bot.get_me()
            bot_label = f"@{bot_info.username}" if bot_info.username else f"bot{index}"
            print(f"{bot_label} started", flush=True)
        except Exception as exc:
            print(f"bot{index} failed to initialize: {exc}", flush=True)

    logger.info("Engine Online: Initialized %s Active Bot Instance(s)", len(BOT_INSTANCES))

    try:
        await dp.start_polling(*BOT_INSTANCES)
    finally:
        for bot in BOT_INSTANCES:
            await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())