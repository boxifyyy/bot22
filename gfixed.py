import time 
import sys 
import asyncio 
import logging 
import requests 
import json 
import aiosqlite 
import random
from random import Random 
import re 
from datetime import datetime ,timedelta 
from aiogram .fsm .state import State ,StatesGroup 
from aiogram .fsm .context import FSMContext 
from aiogram import Bot ,Dispatcher ,F 
from typing import Dict ,List ,Optional ,Tuple 
from aiogram .enums import ParseMode 
from aiogram .filters import Command ,CommandObject 
from aiogram .types import (
Message ,
CallbackQuery ,
InlineKeyboardButton ,
KeyboardButton ,
InlineKeyboardMarkup ,
Dice ,
InlineQuery ,
InlineQueryResultArticle ,
InputTextMessageContent ,
FSInputFile ,
ReplyKeyboardMarkup ,
ReplyKeyboardRemove 
)
from aiogram .types import Update 
from aiogram .fsm .storage .memory import MemoryStorage 
from tenacity import retry ,retry_if_exception_type ,stop_after_attempt ,wait_exponential ,wait_fixed 
import aiohttp 
from aiogram .dispatcher .middlewares .base import BaseMiddleware 
import pytz 
import hashlib 
import hmac 
import os
import secrets 
try :
    from aiogram .client .bot import DefaultBotProperties 
except ImportError :
    from aiogram .bot import DefaultBotProperties 
from aiogram .exceptions import TelegramBadRequest ,TelegramRetryAfter ,TelegramForbiddenError 
from aiogram .utils .keyboard import InlineKeyboardBuilder 
import math 
from typing import Union 
from aiogram import types

class DeterministicRandom(Random):
    def __init__(self, server_seed, client_seed):
        combined = server_seed + client_seed
        super().__init__(bytes.fromhex(combined))

dp = None
NORMAL_ROLL_LIMIT =1 
TRIPLE_ROLL_LIMIT =3 
leaderboard_cooldowns ={}
house_stats_cooldowns ={}
COOLDOWN_TIME =60

# Spam protection system
user_command_times = {}
MAX_COMMANDS_PER_SECOND = 2
COMMAND_WINDOW_SECONDS = 1
handled_messages = set()
MAX_HANDLED_MESSAGES = 1000
game_processing_locks = {} 
API_KEY ="your_api_key"
API_SECRET ="your_api_secret"
AFFILIATE_REFCODE ="your_affiliate_refcode"
_ffio_currencies_cache ={"data":None ,"last_fetch":0 }
FFIO_CACHE_DURATION =5000 
DEFAULT_TIP =0.0 
finalization_locks ={}
SUPPORT_USER_ID =0
class WithdrawStates (StatesGroup ):
    WAITING_AMOUNT =State ()
    WAITING_ADDRESS =State ()

pending_withdrawal_requests ={}
class UserState (StatesGroup ):
    waiting_for_support_message =State ()
    support_conversation =State ()


leaderboard_cache ={
"leaderboard_weekly":{"data":None ,"last_fetch":datetime .min },
"leaderboard_alltime":{"data":None ,"last_fetch":datetime .min }
}
LEVELS =[

{"name":"🌩️ Cumulonimbus I","wager":0 },
{"name":"🌩️ Cumulonimbus II","wager":5 },
{"name":"🌩️ Cumulonimbus III","wager":6 },
{"name":"🌩️ Cumulonimbus IV","wager":7 },
{"name":"🌩️ Cumulonimbus V","wager":9 },

{"name":"🥉 Bronze I","wager":10 },
{"name":"🥉 Bronze II","wager":167 },
{"name":"🥉 Bronze III","wager":333 },
{"name":"🥉 Bronze IV","wager":833 },
{"name":"🥉 Bronze V","wager":1669 },

{"name":"🥈 Silver I","wager":3333 },
{"name":"🥈 Silver II","wager":5067 },
{"name":"🥈 Silver III","wager":6833 },
{"name":"🥈 Silver IV","wager":8667 },
{"name":"🥈 Silver V","wager":10667 },

{"name":"🥇 Gold I","wager":13000 },
{"name":"🥇 Gold II","wager":16000 },
{"name":"🥇 Gold III","wager":19333 },
{"name":"🥇 Gold IV","wager":23000 },
{"name":"🥇 Gold V","wager":27000 },

{"name":"🏅 Platinum I","wager":31333 },
{"name":"🏅 Platinum II","wager":35833 },
{"name":"🏅 Platinum III","wager":40667 },
{"name":"🏅 Platinum IV","wager":46000 },
{"name":"🏅 Platinum V","wager":51667 },

{"name":"💎 Diamond I","wager":57667 },
{"name":"💎 Diamond II","wager":64000 },
{"name":"💎 Diamond III","wager":70500 },
{"name":"💎 Diamond IV","wager":77333 },
{"name":"💎 Diamond V","wager":84333 },

{"name":"🟢 Emerald I","wager":91667 },
{"name":"🟢 Emerald II","wager":99333 },
{"name":"🟢 Emerald III","wager":107333 },
{"name":"🟢 Emerald IV","wager":115667 },
{"name":"🟢 Emerald V","wager":124333 },

{"name":"🔴 Ruby I","wager":133333 },
{"name":"🔴 Ruby II","wager":142667 },
{"name":"🔴 Ruby III","wager":152333 },
{"name":"🔴 Ruby IV","wager":162333 },
{"name":"🔴 Ruby V","wager":172667 },

{"name":"💧 Sapphire I","wager":183333 },
{"name":"💧 Sapphire II","wager":194333 },
{"name":"💧 Sapphire III","wager":205667 },
{"name":"💧 Sapphire IV","wager":217333 },
{"name":"💧 Sapphire V","wager":229333 },

{"name":"🟣 Amethyst I","wager":241667 },
{"name":"🟣 Amethyst II","wager":254333 },
{"name":"🟣 Amethyst III","wager":267333 },
{"name":"🟣 Amethyst IV","wager":280667 },
{"name":"🟣 Amethyst V","wager":294333 },

{"name":"⚫️ Obsidian I","wager":308333 },
{"name":"⚫️ Obsidian II","wager":322667 },
{"name":"⚫️ Obsidian III","wager":337333 },
{"name":"⚫️ Obsidian IV","wager":352667 },
{"name":"⚫️ Obsidian V","wager":369000 },

{"name":"🪬 Mythic I","wager":386333 },
{"name":"🪬 Mythic II","wager":404333 },
{"name":"🪬 Mythic III","wager":423333 },
{"name":"🪬 Mythic IV","wager":443333 },
{"name":"🪬 Mythic V","wager":464333 },

{"name":"⭐️ Legendary I","wager":486000 },
{"name":"⭐️ Legendary II","wager":508333 },
{"name":"⭐️ Legendary III","wager":531667 },
{"name":"⭐️ Legendary IV","wager":556000 },
{"name":"⭐️ Legendary V","wager":581000 },

{"name":"✨ Ethereal I","wager":616667 },
{"name":"✨ Ethereal II","wager":667000 },
{"name":"✨ Ethereal III","wager":725000 },
{"name":"✨ Ethereal IV","wager":800000 },
{"name":"✨ Ethereal V","wager":883333 },

{"name":"🏆 Top Tier","wager":1000000 }
]
logging .basicConfig (
level =logging .WARNING ,
stream =sys .stdout ,
format ='%(asctime)s %(levelname)s %(message)s'
)
tz =pytz .timezone ("US/Eastern")
eastern =pytz .timezone ("US/Eastern")

BOT_TOKEN ="8630992776:AAF8szXD3tdE5afyhhzOG7da30ys9ED71hc"
BOT_USERNAME ="your_bot_username"
DB_PATH ="GAMES.db"
user_game_locks ={}
COIN_IDS ={
"BTC":"bitcoin",
"ETH":"ethereum",
"LTC":"litecoin",
"TON":"the-open-network",
"SOL":"solana",
"USDT-ERC20":"tether",
"TRX":"tron"
}
_last_prices ={}
_last_fetch_time =0 
FETCH_INTERVAL =random .randint (120 ,250 )
CRYPTO_PRICES_FILE =r"cryptoprices.txt"
MERCHANT_API_KEY ="your_merchant_api_key"
PAYOUT_API_KEY ="your_payout_api_key"
ACCEPTED_DEPOSIT_COINS =["LTC","ETH","BTC","TON","SOL","USDT-ERC20","TRX"]

HOUSE_USER_ID =0 
HEADS_GIF ="CAACAgUAAyEFAATLabTFAAIFk2kbtzl5X_7qEreHbXIVKSpTHCTKAAImGgAC3nLYVMa4CBrMltGqNgQ"
TAILS_GIF ="CAACAgUAAyEFAATLabTFAAIFlGkbtzoRItH_KwoxeRHXD0G9cFKJAAKXHAACmw3ZVIYd5tFO3Q2sNgQ"
bet_details_cache ={}
coinflip_verify_cache ={}
original_messages ={}
ADMIN_IDS =[0]

WIN_CHANNEL_ID =0
TRANSACTION_CHANNEL =0
WITHDRAWAL_REQUEST_CHANNEL ="@your_channel"

MIN_BET =0.02 
MAX_BET =5000 

BUTTON_COOLDOWN =10 

LTC_ADDRESS_REGEX =r'^(ltc1|[LM3])[a-zA-HJ-NP-Z0-9]{25,40}$'
BOT_ACTIVE =True 

WITHDRAWAL_FEE_PERCENT =0.01 
FIXED_FEE =0.07 
MIN_WITHDRAWAL =0.9 

deposit_whitelabels ={}
DEPOSIT_POLL_INTERVAL =20 

triple_rolls ={}
triple_roll_tasks ={}

TURN_TIMEOUT =30 
COINFLIP_TIMEOUT =30 
turn_timeout_tasks ={}

pending_withdrawals ={}
current_round_rolls ={}

game_lock =asyncio.Lock ()

def now_est ():
    return datetime .now (pytz .utc ).astimezone (eastern )
bot = None
bot_instance = None
async def check_state (message :Message ,state :FSMContext ):
    current_state =await state .get_state ()
    await reply_with_retry(message, f"Current state: {current_state}")
def tip_cooldown (func ):
    """Decorator to enforce cooldown on tip-related functions"""
    async def wrapper (*args ,**kwargs ):

        import inspect 
        sig =inspect .signature (func )
        valid_kwargs ={k :v for k ,v in kwargs .items ()if k in sig .parameters }


        user_id =None 
        for arg in args :
            if hasattr (arg ,'from_user')and hasattr (arg .from_user ,'id'):
                user_id =arg .from_user .id 
                break 
            elif isinstance (arg ,(int ,str ))and str (arg ).isdigit ():
                user_id =int (arg )
                break 

        if not user_id :

            user_id =valid_kwargs .get ('user_id')or valid_kwargs .get ('tipper_id')

        if user_id :
            current_time =time .time ()
            if user_id in tip_cooldowns and current_time -tip_cooldowns [user_id ]<TIP_COOLDOWN :
                if hasattr (args [0 ],'answer'):
                    await args [0 ].answer ("erorr",show_alert =True )
                return None 

        result =await func (*args ,**valid_kwargs )

        if user_id and result is not None :
            tip_cooldowns [user_id ]=time .time ()

        return result 
    return wrapper 
async def set_min_bet (message :Message ,command :CommandObject ):
    global MIN_BET 

    if not is_admin (message .from_user .id ):
        return 

    if not command .args :
        await reply_with_retry(message, "Usage: /min &lt;amount&gt;")
        return 

    try :
        new_min =float (command .args )
        if new_min <0 :
            await reply_with_retry(message, "❌ Minimum bet cannot be negative.")
            return 

        MIN_BET =new_min 
        await reply_with_retry(message, f"✅ Minimum bet updated to {MIN_BET}")
    except ValueError :
        await reply_with_retry(message, "❌ Invalid amount. Please provide a valid number.")

async def set_max_bet (message :Message ,command :CommandObject ):
    global MAX_BET ,MIN_BET 

    if not is_admin (message .from_user .id ):
        return 

    if not command .args :
        await message .reply ("Usage: /max &lt;amount&gt;")
        return 

    try :
        new_max =float (command .args )
        if new_max <MIN_BET :
            await message .reply (f"❌ Maximum bet cannot be less than minimum bet ({MIN_BET}).")
            return 

        MAX_BET =new_max 
        await message .reply (f"✅ Maximum bet updated to {MAX_BET}")
    except ValueError :
        await message .reply ("❌ Invalid amount. Please provide a valid number.")
tip_cooldowns ={}
def get_user_level (total_wagered :float )->dict :
    """Get user's current level based on total wagered amount"""
    current_level =None 
    next_level =None 

    for i ,level in enumerate (LEVELS ):
        if total_wagered >=level ["wager"]:
            current_level =level 
            if i +1 <len (LEVELS ):
                next_level =LEVELS [i +1 ]
        else :
            if not next_level :
                next_level =level 
            break 

    return {
    "current":current_level ,
    "next":next_level ,
    "progress":calculate_level_progress (total_wagered ,current_level ,next_level )
    }
def calculate_level_progress (total_wagered :float ,current_level :dict ,next_level :dict )->float :
    """Calculate progress percentage to next level"""
    if not next_level :
        return 100.0 

    if not current_level :
        return (total_wagered /next_level ["wager"])*100 

    current_threshold =current_level ["wager"]
    next_threshold =next_level ["wager"]

    if next_threshold <=current_threshold :
        return 100.0 

    progress =((total_wagered -current_threshold )/(next_threshold -current_threshold ))*100 
    return min (100.0 ,max (0.0 ,progress ))
def format_number (num :float )->str :
    if num .is_integer ():
        return f"{int(num):,}"
    return f"{num:,.2f}"

def is_admin (user_id :int |None )->bool :
    if not user_id :
        return False 
    return user_id in ADMIN_IDS 
@retry (
retry =retry_if_exception_type ((TelegramBadRequest ,TelegramRetryAfter ,aiohttp .ClientError )),
stop =stop_after_attempt (20 ),
wait =wait_exponential (multiplier =1 ,min =1 ,max =15 )
)
async def send_dice_with_retry (chat_id :int ,emoji :str ,reply_to_message_id :int =None )->Message :
    for attempt in range(5):
        try:
            result = await bot.send_dice(chat_id=chat_id, emoji=emoji, reply_to_message_id=reply_to_message_id)
            return result
        except TelegramRetryAfter as e:
            if attempt < 4:
                await asyncio.sleep(e.retry_after + 1)
            else:
                raise
        except Exception as e:
            if attempt < 4:
                await asyncio.sleep(2)
            else:
                raise

async def send_message_with_retry(chat_id, text, reply_markup=None, parse_mode=None, max_retries=5):
    for attempt in range(max_retries):
        try:
            return await bot.send_message(chat_id=chat_id, text=text, reply_markup=reply_markup, parse_mode=parse_mode)
        except TelegramRetryAfter as e:
            if attempt < max_retries - 1:
                await asyncio.sleep(e.retry_after + 1)
            else:
                raise
        except Exception as e:
            if attempt < max_retries - 1:
                await asyncio.sleep(2)
            else:
                raise

async def reply_with_retry(message, text, parse_mode=ParseMode.HTML, reply_markup=None, max_retries=5):
    for attempt in range(max_retries):
        try:
            return await message.reply(text, parse_mode=parse_mode, reply_markup=reply_markup)
        except TelegramRetryAfter as e:
            if attempt < max_retries - 1:
                await asyncio.sleep(e.retry_after + 1)
            else:
                raise
        except Exception as e:
            if attempt < max_retries - 1:
                await asyncio.sleep(2)
            else:
                raise

async def send_sticker_with_retry(chat_id, sticker, reply_to_message_id=None, max_retries=5):
    for attempt in range(max_retries):
        try:
            return await bot.send_sticker(chat_id=chat_id, sticker=sticker, reply_to_message_id=reply_to_message_id)
        except TelegramRetryAfter as e:
            if attempt < max_retries - 1:
                await asyncio.sleep(e.retry_after + 1)
            else:
                raise
        except Exception as e:
            if attempt < max_retries - 1:
                await asyncio.sleep(2)
            else:
                raise

async def send_animation_with_retry(chat_id, animation, reply_to_message_id=None, max_retries=5):
    for attempt in range(max_retries):
        try:
            # Try send_video first for MP4 files
            return await bot.send_video(chat_id=chat_id, video=animation, reply_to_message_id=reply_to_message_id)
        except TelegramRetryAfter as e:
            if attempt < max_retries - 1:
                await asyncio.sleep(e.retry_after + 1)
            else:
                raise
        except TelegramBadRequest as e:
            error_msg = str(e).lower()
            # If video fails with file identifier error, try different methods
            if "wrong file identifier" in error_msg or "can't use file" in error_msg:
                # Try as animation
                try:
                    return await bot.send_animation(chat_id=chat_id, animation=animation, reply_to_message_id=reply_to_message_id)
                except Exception as anim_error:
                    # Try as document as last resort
                    try:
                        return await bot.send_document(chat_id=chat_id, document=animation, reply_to_message_id=reply_to_message_id)
                    except Exception:
                        # If all methods fail, log and raise the original error
                        logging.warning(f"All methods failed to send video. Original error: {e}, Animation error: {anim_error}")
                        raise
            if attempt < max_retries - 1:
                await asyncio.sleep(2)
            else:
                raise
        except Exception as e:
            if attempt < max_retries - 1:
                await asyncio.sleep(2)
            else:
                raise

async def schedule_turn_timeout (game_id :int ,player_id :int ,msg :Message ):



    async def timeout_action ():
        await asyncio.sleep (TURN_TIMEOUT )
        game =await get_game_by_id (game_id )
        if not game or game ["status"]not in ("waiting","ongoing"):
            return 
        current_game =await get_game_by_id (game_id )
        if not current_game or current_game ["status"]not in ("waiting","ongoing"):
            return 

        if str (player_id )!=current_game .get ("current_turn",""):
            return 
        if game ["is_vs_bot"]:
            if player_id ==game ["creator_id"]:
                new_score =game ["acceptor_points"]+1 
                await update_game (game_id ,acceptor_points =new_score )
                if new_score >=game ["mode"]:
                    await finalize_winner (game_id ,"acceptor",msg )
        else :
            if player_id ==game ["creator_id"]:
                new_score =game ["acceptor_points"]+1 
                await update_game (game_id ,acceptor_points =new_score )
            else :
                new_score =game ["creator_points"]+1 
                await update_game (game_id ,creator_points =new_score )

            game =await get_game_by_id (game_id )
            if game :
                if game ["creator_points"]>=game ["mode"]:
                    await finalize_winner (game_id ,"creator",msg )
                elif game ["acceptor_points"]>=game ["mode"]:
                    await finalize_winner (game_id ,"acceptor",msg )

    task =asyncio.create_task (timeout_action ())
    turn_timeout_tasks [(game_id ,player_id )]=task 
coinflip_timeout_tasks ={}
async def schedule_coinflip_timeout (game_id :int ):

    task =coinflip_timeout_tasks .pop (game_id ,None )
    if task :
        task .cancel ()

    async def timeout_action ():
        await asyncio.sleep (COINFLIP_TIMEOUT )
        async with aiosqlite .connect (DB_PATH )as db :
            await db .execute ("PRAGMA journal_mode=WAL")
            cursor =await db .execute ("SELECT status FROM games WHERE id = ?",(game_id ,))
            row =await cursor .fetchone ()
            await cursor .close ()
            if row and row [0 ]=="waiting":
                await db .execute ("UPDATE games SET status = 'expired' WHERE id = ?",(game_id ,))
                await db .commit ()

    task =asyncio.create_task (timeout_action ())
    coinflip_timeout_tasks [game_id ]=task 

def cancel_turn_timeout (game_id :int ,player_id :int ):
    key =(game_id ,player_id )
    task =turn_timeout_tasks .pop (key ,None )
    if task :
        task .cancel ()

async def log_transaction (**kwargs ):
    try :
        async with aiosqlite .connect (DB_PATH ,timeout =30 )as db :
            await db .execute ("PRAGMA journal_mode=WAL")
            await db .execute (
            """
                INSERT INTO balance_logs ("user_id", log_date, amount, note)
                VALUES (?, ?, ?, ?)
                """,
            (kwargs ["user_id"],kwargs ["created_at"],kwargs ["amount"],kwargs ["transaction_type"])
            )
            await db .commit ()
        logging .info (f"Transaction logged: {kwargs}")
    except Exception as e :
        logging .error (f"Error logging transaction: {e}")
async def init_db ():
    async with aiosqlite .connect (DB_PATH ,timeout =30 )as db :

        await db .execute ("PRAGMA journal_mode=WAL")
        await db .execute ("PRAGMA cache_size=-40000")
        await db .execute ("PRAGMA mmap_size=536870912")


        cursor =await db .execute ("PRAGMA page_size")
        current_page_size =(await cursor .fetchone ())[0 ]
        await cursor .close ()
        if current_page_size !=8192 :
            await db .execute ("PRAGMA page_size=8192")
            await db .execute ("VACUUM")
            logging .warning ("VACUUM completed")


        await db .execute ("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                "user_id" INTEGER UNIQUE,
                username TEXT,
                full_name TEXT,
                join_date TEXT,
                first_game_date TEXT,
                balance REAL DEFAULT 0.0 NOT NULL CHECK (balance >= 0),
                wins INTEGER DEFAULT 0,
                losses INTEGER DEFAULT 0,
                games_played INTEGER DEFAULT 0,
                total_wagered REAL DEFAULT 0.0,
                total_won REAL DEFAULT 0.0,
                total_lost REAL DEFAULT 0.0,
                last_weekly_reset INTEGER DEFAULT 0,
                weekly_wagered REAL DEFAULT 0.0,
                weekly_bonus_claimed INTEGER DEFAULT 0,
                blocked INTEGER DEFAULT 0,
                demo INTEGER DEFAULT 0,
                referred_by INTEGER DEFAULT NULL,
                nonce INTEGER DEFAULT 0
            )
        """)
        cursor =await db .execute ("PRAGMA table_info(users)")
        columns ={row [1 ]for row in await cursor .fetchall ()}

        if "referred_by"not in columns :
            await db .execute ("ALTER TABLE users ADD COLUMN referred_by INTEGER DEFAULT NULL")

        if "last_weekly_reset"not in columns :
            await db .execute ("ALTER TABLE users ADD COLUMN last_weekly_reset INTEGER DEFAULT 0")

        if "nonce"not in columns :
            await db .execute ("ALTER TABLE users ADD COLUMN nonce INTEGER DEFAULT 0")

        await cursor .close ()

        await db .execute ("""
            CREATE TABLE IF NOT EXISTS referrals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                referrer_id INTEGER NOT NULL,
                referred_id INTEGER NOT NULL UNIQUE,
                earnings REAL DEFAULT 0.0,
                FOREIGN KEY(referrer_id) REFERENCES users(user_id),
                FOREIGN KEY(referred_id) REFERENCES users(user_id)
            )
        """)

        await db .execute ("""
            CREATE TABLE IF NOT EXISTS games (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER,
                status TEXT,
                mode INTEGER,
                bet_amount REAL,
                creator_id INTEGER,
                acceptor_bet REAL DEFAULT 0,
                game_type TEXT,
                creator_symbol TEXT,
                acceptor_symbol TEXT,
                acceptor_id INTEGER,
                creator_points INTEGER DEFAULT 0,
                acceptor_points INTEGER DEFAULT 0,
                is_vs_bot INTEGER DEFAULT 0,
                temp_roll INTEGER DEFAULT -1,
                date_created TEXT,
                game_emoji TEXT DEFAULT '🎲',
                game_mode TEXT DEFAULT 'normal',
                current_turn TEXT
            )
        """)

        cursor = await db.execute("PRAGMA table_info(games)")
        game_columns = {row[1] for row in await cursor.fetchall()}
        await cursor.close()
        
        if "game_type" not in game_columns:
            await db.execute("ALTER TABLE games ADD COLUMN game_type TEXT DEFAULT NULL")
            await db.commit()
            logging.info("Added game_type column to games table")

        await db .execute ("""
            CREATE TABLE IF NOT EXISTS button_cooldowns (
                user_id INTEGER,
                button_key TEXT,
                last_click REAL,
                PRIMARY KEY (user_id, button_key)
            )
        """)

        await db .execute ("""
            CREATE TABLE IF NOT EXISTS matches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                "user_id" INTEGER,
                match_date TEXT,
                result TEXT,
                game_info TEXT,
                FOREIGN KEY("user_id") REFERENCES users("user_id")
            )
        """)


        await db .execute ("""
            CREATE TABLE IF NOT EXISTS wallet (
                "user_id" INTEGER,
                coin TEXT,
                address TEXT,
                amount REAL,
                track_id TEXT,
                expired_at INTEGER,
                created_at INTEGER,
                status TEXT DEFAULT 'new',
                order_id TEXT,
                token TEXT,
                PRIMARY KEY ("user_id", track_id),
                FOREIGN KEY("user_id") REFERENCES users("user_id")
            )
        """)


        await db .execute ("""
            CREATE TABLE IF NOT EXISTS withdrawals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                "user_id" INTEGER,
                amount REAL,
                address TEXT,
                txid TEXT,
                status TEXT,
                created_at TEXT,
                FOREIGN KEY("user_id") REFERENCES users("user_id")
            )
        """)

        await db .execute ("""
            CREATE TABLE IF NOT EXISTS pending_withdrawal_requests (
                request_id TEXT PRIMARY KEY,
                user_id INTEGER,
                amount REAL,
                address TEXT,
                username TEXT,
                full_name TEXT,
                message_id INTEGER,
                created_at TEXT,
                FOREIGN KEY("user_id") REFERENCES users("user_id")
            )
        """)


        await db .execute ("""
            CREATE TABLE IF NOT EXISTS balance_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                "user_id" INTEGER,
                log_date TEXT,
                amount REAL,
                note TEXT,
                FOREIGN KEY("user_id") REFERENCES users("user_id")
            )
        """)


        await db .execute ("""
            CREATE TABLE IF NOT EXISTS house_stats_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                "user_id" INTEGER,
                log_date TEXT,
                win_rate REAL,
                note TEXT,
                FOREIGN KEY("user_id") REFERENCES users("user_id")
            )
        """)


        now_str =now_est ().isoformat ()
        await db .execute ("""
            INSERT OR IGNORE INTO users ("user_id", username, full_name, join_date, balance)
            VALUES (?, '@house', 'The House', ?, 0.0)
        """,(HOUSE_USER_ID ,now_str ))

        await db .commit ()
        
        # Initialize bonus codes

@retry (
retry =retry_if_exception_type (aiosqlite .OperationalError ),
stop =stop_after_attempt (5 ),
wait =wait_exponential (multiplier =1 ,min =2 ,max =10 )
)
async def get_user (user_id :int ):
    async with aiosqlite .connect (DB_PATH )as db :
        cursor =await db .execute ("""
            SELECT user_id, username, full_name,
                   join_date, first_game_date,
                   balance, wins, losses, games_played,
                   total_wagered, total_won, total_lost,
                   last_weekly_reset, weekly_wagered, weekly_bonus_claimed,
                   blocked, demo, referred_by, nonce
            FROM users
            WHERE user_id = ?
        """,(user_id ,))
        row =await cursor .fetchone ()
        await cursor .close ()

    if row :
        return {
        "user_id":row [0 ],
        "username":row [1 ],
        "full_name":row [2 ],
        "join_date":row [3 ],
        "first_game_date":row [4 ],
        "balance":float (row [5 ]),
        "wins":row [6 ],
        "losses":row [7 ],
        "games_played":row [8 ],
        "total_wagered":float (row [9 ]),
        "total_won":float (row [10 ]),
        "total_lost":float (row [11 ]),
        "last_weekly_reset":row [12 ],
        "weekly_wagered":float (row [13 ]),
        "weekly_bonus_claimed":row [14 ],
        "blocked":row [15 ],
        "demo":row [16 ],
        "referred_by":row [17 ],
        "nonce":row [18 ]
        }
    return None 
@retry (
retry =retry_if_exception_type (aiosqlite .OperationalError ),
stop =stop_after_attempt (5 ),
wait =wait_exponential (multiplier =1 ,min =1 ,max =5 )
)
async def create_user (user_id :int ,username =None ,full_name =None ):
    now_str =now_est ().isoformat ()
    async with aiosqlite .connect (DB_PATH )as db :
        await db .execute ("""
            INSERT OR IGNORE INTO users (
                user_id, username, full_name, join_date,
                balance, wins, losses, games_played,
                total_wagered, total_won, total_lost,
                last_weekly_reset, weekly_wagered, weekly_bonus_claimed,
                blocked, demo, referred_by, nonce
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,(
        user_id ,username or "",full_name or "",now_str ,
        0.0 ,0 ,0 ,0 ,0.0 ,0.0 ,0.0 ,0 ,0.0 ,0 ,0 ,0 ,None ,0 
        ))
        await db .commit ()

async def get_or_create_user (user_id :int ,tg_username =None ,tg_fullname =None ):
    usr =await get_user (user_id )
    if not usr :
        await create_user (user_id ,tg_username ,tg_fullname )
        usr =await get_user (user_id )
    changes ={}
    if tg_username and tg_username !=usr ["username"]:
        changes ["username"]=tg_username 
    if tg_fullname and tg_fullname !=usr ["full_name"]:
        changes ["full_name"]=tg_fullname 
    if changes :
        await update_user (user_id ,**changes )
    return await get_user (user_id )
@retry (
retry =retry_if_exception_type (aiosqlite .OperationalError ),
stop =stop_after_attempt (5 ),
wait =wait_exponential (multiplier =1 ,min =2 ,max =10 )
)
async def update_user (user_id :int ,**fields ):
    if not fields :
        return True 
    try :
        sets =", ".join (f"{k} = ?"for k in fields .keys ())
        vals =list (fields .values ())+[user_id ]
        q =f"UPDATE users SET {sets} WHERE user_id = ?"
        async with aiosqlite .connect (DB_PATH )as db :
            cursor =await db .execute (q ,vals )
            await db .commit ()
            return cursor .rowcount >0 
    except aiosqlite .Error as e :
        logging .error (f"Failed to update user {user_id}: {e}")
        return False 

def display_name (u :dict )->str :
    return u ["full_name"]or f"User {u['user_id']}"

async def add_match_history (user_id :int ,result :str ,game_info :str ):
    now_str =now_est ().isoformat ()
    async with aiosqlite .connect (DB_PATH )as db :
        await db .execute ("""
            INSERT INTO matches (user_id, match_date, result, game_info)
            VALUES(?, ?, ?, ?)
        """,(user_id ,now_str ,result ,game_info ))
        await db .commit ()

async def get_user_history (user_id :int ,limit =5 ):
    async with aiosqlite .connect (DB_PATH )as db :
        cursor =await db .execute ("""
            SELECT match_date, result, game_info
            FROM matches
            WHERE user_id=?
            ORDER BY id DESC
            LIMIT ?
        """,(user_id ,limit ))
        rows =await cursor .fetchall ()
        await cursor .close ()
    return rows 

async def update_user_balance (user_id :int ,new_balance :float ):
    async with aiosqlite .connect (DB_PATH )as db :
        await db .execute ("UPDATE users SET balance = ? WHERE user_id=?",(new_balance ,user_id ))
        await db .commit ()

async def check_spam_protection(user_id: int) -> bool:
    current_time = time.time()
    
    if user_id not in user_command_times:
        user_command_times[user_id] = []
    
    user_command_times[user_id] = [
        timestamp for timestamp in user_command_times[user_id] 
        if current_time - timestamp < COMMAND_WINDOW_SECONDS
    ]
    
    if len(user_command_times[user_id]) >= MAX_COMMANDS_PER_SECOND:
        return False
    
    user_command_times[user_id].append(current_time)
    return True

def check_message_deduplication(message_id: int, chat_id: int) -> bool:
    message_key = f"{chat_id}:{message_id}"
    
    if message_key in handled_messages:
        return False
    
    handled_messages.add(message_key)
    if len(handled_messages) > MAX_HANDLED_MESSAGES:
        handled_messages.clear()
    
    return True

def set_processing_lock(user_id: int, locked: bool) -> None:
    if locked:
        game_processing_locks[user_id] = True
    else:
        game_processing_locks.pop(user_id, None)

def is_processing_locked(user_id: int) -> bool:
    return game_processing_locks.get(user_id, False)
@retry (
retry =retry_if_exception_type (TelegramBadRequest ),
stop =stop_after_attempt (3 ),
wait =wait_exponential (multiplier =1 ,min =2 ,max =10 )
)
async def send_win_announcement (user :dict ,amount :float ,game_name :str ):
    try :
        channel_id =WIN_CHANNEL_ID 
        if not isinstance (user ,dict ):
            logging .error (f"Invalid user type in send_win_announcement: {type(user)}, expected dict")
            return 
        display_name =user .get ("full_name",None )
        if not display_name :
            full_name =user .get ("username",None )
            display_name =full_name if full_name else str (user .get ("user_id"," "))
        else :
            display_name =f"{display_name}"
        game_emojis ={
        "Dice":"🎲",
        "Bowling":"🎳",
        "Darts":"🎯",
        "Soccer":"⚽",
        "Basketball":"🏀",
        "Coinflip":"🪙",
        "Dice Roulette":"🎲"
        }
        emoji =game_emojis .get (game_name ,"")
        await safe_send_message (
        user_id =WIN_CHANNEL_ID ,
        text =f"🏆 <b>{display_name} won ${format_number(amount)} in {emoji} {game_name}</b>",
        parse_mode =ParseMode .HTML 
        )
    except TelegramBadRequest as e :
        logging .error (f"TelegramBadRequest in send_win_announcement for user {user.get('user_id', 'unknown')}: {e}")
    except Exception as e :
        logging .exception (f"Failed to send win announcement for user {user.get('user_id', 'unknown')} in {game_name}: {e}")
def button_cooldown (func ):
    last_called ={}
    async def wrapper (callback :CallbackQuery ):
        user_id =callback .from_user .id 
        current_time =time .time ()
        if last_called .get (user_id ,0 )+BUTTON_COOLDOWN >current_time :
            return 
        last_called [user_id ]=current_time 
        return await func (callback )
    return wrapper 
@retry (
retry =retry_if_exception_type (aiosqlite .OperationalError ),
stop =stop_after_attempt (5 ),
wait =wait_exponential (multiplier =1 ,min =2 ,max =10 )
)
async def get_game_by_id (game_id :int ):
    async with aiosqlite .connect (DB_PATH )as db :
        cursor =await db .execute ("""
            SELECT id, chat_id, status, mode, bet_amount,
                   creator_id, acceptor_id, creator_points,
                   acceptor_points, is_vs_bot, temp_roll,
                   date_created, game_emoji, game_mode
            FROM games
            WHERE id = ?
        """,(game_id ,))
        row =await cursor .fetchone ()
        await cursor .close ()
    if row :
        return {
        "id":row [0 ],
        "chat_id":row [1 ],
        "status":row [2 ],
        "mode":int (row [3 ]),
        "bet_amount":float (row [4 ]),
        "creator_id":row [5 ],
        "acceptor_id":row [6 ],
        "creator_points":row [7 ],
        "acceptor_points":row [8 ],
        "is_vs_bot":bool (row [9 ]),
        "temp_roll":row [10 ],
        "date_created":row [11 ],
        "game_emoji":row [12 ]or "🎲",
        "game_mode":row [13 ]or "normal"
        }
    return None 

async def create_game_record (emoji :str ,
creator_id :int ,
bet_amount :float ,
rounds =0 ,
game_mode ="normal",
is_vs_bot =False ,
acceptor_id =None ,
c_points =0 ,
a_points =0 ,
status ="waiting",
chat_id =0 ):
    now_str =now_est ().isoformat ()
    async with aiosqlite .connect (DB_PATH )as db :
        await db .execute ("""
            INSERT INTO games (
                chat_id,
                status, mode, bet_amount,
                creator_id, acceptor_id,
                creator_points, acceptor_points,
                is_vs_bot, temp_roll,
                date_created, game_emoji, game_mode, current_turn
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, -1, ?, ?, ?, ?)
        """,(chat_id ,status ,rounds ,bet_amount ,
        creator_id ,acceptor_id ,
        c_points ,a_points ,
        1 if is_vs_bot else 0 ,
        now_str ,emoji ,game_mode ,str (creator_id )))
        await db .commit ()

async def update_game (game_id :int ,**fields ):
    sets =", ".join (f"{k} = ?"for k in fields .keys ())
    vals =list (fields .values ())+[game_id ]
    q =f"UPDATE games SET {sets} WHERE id=?"
    async with aiosqlite .connect (DB_PATH )as db :
        await db .execute (q ,vals )
        await db .commit ()
async def update_game_safely (game_id :int ,**fields ):
    async with aiosqlite .connect (DB_PATH )as db :
        await db .execute ("BEGIN TRANSACTION")
        try :
            sets =", ".join (f"{k} = ?"for k in fields .keys ())
            vals =list (fields .values ())+[game_id ]
            await db .execute (f"UPDATE games SET {sets} WHERE id=?",vals )


            cursor =await db .execute ("SELECT changes()")
            changes =(await cursor .fetchone ())[0 ]
            await cursor .close ()

            if changes ==0 :
                await db .execute ("ROLLBACK")
                return False 

            await db .commit ()
            return True 
        except Exception as e :
            await db .execute ("ROLLBACK")
            logging .error (f"Game update failed: {e}")
            return False 
@retry (
retry =retry_if_exception_type (aiosqlite .OperationalError ),
stop =stop_after_attempt (3 ),
wait =wait_fixed (1 )
)
async def finish_game (game_id :int ,new_status :str ):
    await update_game (game_id ,status =new_status )

async def process_referral (user_id :int ,amount :float ):
    try :
        async with aiosqlite .connect (DB_PATH )as db :

            cursor =await db .execute ("SELECT referred_by FROM users WHERE user_id = ?",(user_id ,))
            row =await cursor .fetchone ()
            if not row or not row [0 ]:
                return 

            referrer_id =row [0 ]
            commission =amount *0.007 
            await db .execute ("""
                UPDATE users 
                SET balance = balance + ? 
                WHERE user_id = ?""",
            (commission ,referrer_id ))


            await db .execute ("""
                UPDATE referrals 
                SET earnings = earnings + ? 
                WHERE referred_id = ?""",
            (commission ,user_id ))


            now_str =now_est ().isoformat ()
            await db .execute ("""
                INSERT INTO balance_logs (user_id, log_date, amount, note)
                VALUES (?, ?, ?, ?)""",
            (referrer_id ,now_str ,commission ,"from refs"))

            await db .commit ()

            try :
                await safe_send_message (
                referrer_id ,
                f"🤑 <b>FREE</b> ${commission:,.3f}",
                parse_mode ="HTML"
                )
            except Exception :
                pass 

    except Exception as e :
        logging .error (f"Referral error: {e}")

async def referral_command (message :Message ):
    user =await get_or_create_user (message .from_user .id ,message .from_user .username ,message .from_user .full_name )

    async with aiosqlite .connect (DB_PATH )as db :
        cursor =await db .execute (
        "SELECT SUM(earnings) FROM referrals WHERE referrer_id = ?",
        (user ["user_id"],)
        )
        total_earnings =(await cursor .fetchone ())[0 ]or 0.0 
        await cursor .close ()

        cursor =await db .execute (
        "SELECT COUNT(*) FROM referrals WHERE referrer_id = ?",
        (user ["user_id"],)
        )
        referred_count =(await cursor .fetchone ())[0 ]or 0 
        await cursor .close ()

    referral_link =f"https://t.me/{BOT_USERNAME}?start={user['user_id']}"
    response =(
    f"🤝 <b>Earn</b> <code>10%</code> <b>of the playing fees from others!</b>\n\n"
    f"👥 <b>Invited</b> • {referred_count}\n"
    f"💰 <b>Received</b> • <code>${total_earnings:,.0f}</code>\n\n"
    f"<b>Share your link</b> • {referral_link}"
    )
    if message .chat .type =='private':
        await message .answer (response ,parse_mode =ParseMode .HTML )
    else :
        await message .reply (response ,parse_mode =ParseMode .HTML )

async def get_active_game_for_chat (chat_id :int ,game_type :str =None ):
    async with aiosqlite .connect (DB_PATH )as db :
        query ="""
            SELECT id, chat_id, status, mode, bet_amount,
                   creator_id, acceptor_id, creator_points,
                   acceptor_points, is_vs_bot, temp_roll,
                   date_created, game_emoji, game_mode, current_turn
            FROM games
            WHERE chat_id = ? AND status = 'ongoing'
        """
        params =[chat_id ]
        if game_type :
            query +=" AND game_type = ?"
            params .append (game_type )

        cursor =await db .execute (query ,params )
        row =await cursor .fetchone ()
        await cursor .close ()

    if row :
        return {
        "id":row [0 ],
        "chat_id":row [1 ],
        "status":row [2 ],
        "mode":int (row [3 ]),
        "bet_amount":float (row [4 ]),
        "creator_id":row [5 ],
        "acceptor_id":row [6 ],
        "creator_points":row [7 ],
        "acceptor_points":row [8 ],
        "is_vs_bot":bool (row [9 ]),
        "temp_roll":row [10 ],
        "date_created":row [11 ],
        "game_emoji":row [12 ]or "🎲",
        "game_mode":row [13 ]or "normal",
        "current_turn":row [14 ]
        }
    return None 
async def check_deposits(bot: Bot):
    logging.info("=== CHECK_DEPOSITS FUNCTION CALLED ===")
    logging.info("Starting deposit monitoring system...")
    check_count = 0
    while True:
        try:
            check_count += 1
            logging.info(f"Checking for pending deposits... (check #{check_count})")
            async with aiosqlite.connect(DB_PATH, timeout=30) as db:
                await db.execute("PRAGMA journal_mode=WAL")
                cursor = await db.execute(
                    'SELECT "user_id", coin, track_id, address, order_id, token FROM wallet WHERE status IN (\'new\', \'confirming\')'
                )
                deposits = await cursor.fetchall()
                logging.info(f"Found {len(deposits)} pending deposits to check")
                
                # Debug: Show all deposits being checked
                if deposits:
                    for deposit in deposits:
                        user_id, coin, track_id, address, order_id, token = deposit
                        logging.info(f"Checking deposit: user_id={user_id}, coin={coin}, track_id={track_id}, address={address[:10]}...")
                else:
                    logging.info("No pending deposits found in database")
                
                for user_id, coin, track_id, address, order_id, token in deposits:
                    try:
                        cursor = await db.execute(
                            'SELECT status, expired_at FROM wallet WHERE track_id = ?',
                            (track_id,)
                        )
                        wallet_row = await cursor.fetchone()
                        if not wallet_row:
                            continue

                        status_now, expired_at = wallet_row
                        if status_now == "paid":
                            continue

                        if int(time.time()) > expired_at:
                            await db.execute(
                                'DELETE FROM wallet WHERE track_id = ?',
                                (track_id,)
                            )
                            await db.commit()
                            try:
                                await bot.send_message(
                                    user_id,
                                    f"<i>Depo Department</i>\n\nexpired",
                                    parse_mode="HTML"
                                )
                            except TelegramBadRequest as e:
                                if "business connection not found" in str(e):
                                    pass
                                else:
                                    raise
                            continue
                        crypto_price = await get_crypto_price(coin)
                        if crypto_price <= 0:
                            logging.error(f"Invalid {coin} price: {crypto_price}")
                            continue

                        # Handle all currencies (LTC, BTC, ETH) using OxaPay
                        status_url = f'https://api.oxapay.com/v1/payment/{track_id}'
                        headers = {
                            'merchant_api_key': MERCHANT_API_KEY,
                            'Content-Type': 'application/json'
                        }
                        
                        try:
                            async with aiohttp.ClientSession() as session:
                                async with session.get(status_url, headers=headers, timeout=10) as response:
                                    if response.status == 200:
                                        data = await response.json()
                                        if data.get('status') == 200:
                                            payment_data = data.get('data', {})
                                            payment_status = payment_data.get('status', '')
                                            
                                            # Check if payment is expired
                                            expired_at = int(payment_data.get('expired_at', 0))
                                            current_timestamp = int(time.time())
                                            
                                            if expired_at < current_timestamp:
                                                await db.execute(
                                                    'DELETE FROM wallet WHERE track_id = ?',
                                                    (track_id,)
                                                )
                                                await db.commit()
                                                try:
                                                    await safe_send_message(
                                                        user_id,
                                                        "depo expired",
                                                        parse_mode="HTML"
                                                    )
                                                except TelegramBadRequest as e:
                                                    if "business connection not found" in str(e):
                                                        continue
                                                continue
                                            
                                            # Check for transactions
                                            transactions = payment_data.get('txs', [])
                                            
                                            # Check if payment is in confirming state (1 confirmation required)
                                            # Check transaction status instead of payment status
                                            if transactions and any(tx.get('status') in ['confirming', 'paying'] for tx in transactions):
                                                tx = transactions[0]
                                                confirmations = tx.get('confirmations', 0)
                                                required_confirmations = tx.get('required_confirmations', 1)
                                                
                                                # Log confirmation progress
                                                logging.info(f"Transaction {track_id}: {confirmations}/{required_confirmations} confirmations")
                                                
                                                # If we have 1 or more confirmations, process the deposit
                                                if confirmations >= 1:
                                                    received_crypto = float(tx.get('amount', 0))
                                                    crypto_currency = tx.get('currency', '')
                                                    
                                                    # Debug logging
                                                    logging.info(f"Processing deposit {track_id}: received_crypto={received_crypto}, crypto_currency={crypto_currency}, expected_coin={coin}")
                                                    
                                                    if received_crypto > 0 and crypto_currency == coin:
                                                        # Calculate USD amount using current crypto price
                                                        usd_amount = received_crypto * crypto_price
                                                        
                                                        # Update database
                                                        async with aiosqlite.connect(DB_PATH) as db:
                                                            cursor = await db.execute(
                                                                'SELECT username FROM users WHERE "user_id" = ?', (user_id,)
                                                            )
                                                            user = await cursor.fetchone()
                                                            if not user:
                                                                logging.error(f"User {user_id} not found for deposit {track_id}")
                                                                try:
                                                                    await safe_send_message(
                                                                        user_id,
                                                                        "User not found",
                                                                        parse_mode="HTML"
                                                                    )
                                                                except TelegramBadRequest as e:
                                                                    if "business connection not found" in str(e):
                                                                        await db.execute('DELETE FROM wallet WHERE track_id = ?', (track_id,))
                                                                        await db.commit()
                                                                        continue
                                                                continue
                                                            username = user[0]

                                                            await db.execute("BEGIN TRANSACTION")
                                                            await db.execute(
                                                                "UPDATE users SET balance = balance + ? WHERE user_id = ?",
                                                                (usd_amount, user_id)
                                                            )
                                                            await db.execute(
                                                                "UPDATE wallet SET status = 'paid', amount = ? WHERE track_id = ?",
                                                                (usd_amount, track_id)
                                                            )
                                                            now_str = now_est().isoformat()
                                                            await db.execute(
                                                                """
                                                                INSERT INTO balance_logs (user_id, log_date, amount, note)
                                                                VALUES (?, ?, ?, 'Deposit')
                                                                """,
                                                                (user_id, now_str, usd_amount)
                                                            )
                                                            await db.commit()

                                                        # Notify user
                                                        try:
                                                            await safe_send_message(
                                                                user_id,
                                                                f"<i>Depo Department</i>\n\n"
                                                                f"Payment received! <b>${usd_amount:,.2f}</b>",
                                                                parse_mode="HTML"
                                                            )
                                                        except TelegramBadRequest as e:
                                                            if "business connection not found" in str(e):
                                                                await db.execute('DELETE FROM wallet WHERE track_id = ?', (track_id,))
                                                                await db.commit()
                                                                continue
                                                        
                                                        # Notify transaction channel
                                                        try:
                                                            await safe_send_message(
                                                                TRANSACTION_CHANNEL,
                                                                f"✅Deposit\n<i>@{username}</i>\n"
                                                                f"<b>${usd_amount:,.2f}</b> in {coin}"
                                                            )
                                                        except Exception as e:
                                                            logging.error(f"Failed to send transaction channel message: {e}")

                                                        logging.info(f"Processed deposit {track_id} for user {user_id}: ${usd_amount:.2f} ({received_crypto} {coin}) - {confirmations} confirmations")
                                                        continue
                                                    else:
                                                        # Log why deposit wasn't processed
                                                        if received_crypto <= 0:
                                                            logging.warning(f"Deposit {track_id} not processed: received_crypto={received_crypto} (amount too low)")
                                                        elif crypto_currency != coin:
                                                            logging.warning(f"Deposit {track_id} not processed: currency mismatch - received={crypto_currency}, expected={coin}")
                                            
                                            # Note: Deposits are now processed on 1 confirmation in 'confirming' state above
                                            
                                            # Handle expired or canceled payments
                                            elif payment_status in ['expired', 'canceled']:
                                                await db.execute(
                                                    'DELETE FROM wallet WHERE track_id = ?',
                                                    (track_id,)
                                                )
                                                await db.commit()
                                                try:
                                                    await safe_send_message(
                                                        user_id,
                                                        f"depo {payment_status.lower()}",
                                                        parse_mode="HTML"
                                                    )
                                                except TelegramBadRequest as e:
                                                    if "business connection not found" in str(e):
                                                        continue
                                                continue
                                        else:
                                            error_msg = data.get('message', 'Unknown error')
                                            logging.error(f"OxaPay API error for {track_id}: {error_msg}")
                                    else:
                                        logging.error(f"OxaPay API HTTP error for {track_id}: {response.status}")
                        except Exception as e:
                            logging.error(f"Error checking OxaPay payment {track_id}: {e}")

                    except Exception as e:
                        logging.error(f"Error processing deposit {track_id}: {e}", exc_info=True)
                        continue

        except Exception as e:
            logging.error(f"Error in check_deposits: {e}", exc_info=True)

        logging.info(f"Sleeping for {DEPOSIT_POLL_INTERVAL} seconds...")
        await asyncio.sleep(DEPOSIT_POLL_INTERVAL)
@retry (
retry =retry_if_exception_type ((aiosqlite .OperationalError ,aiohttp .ClientError )),
stop =stop_after_attempt (3 ),
wait =wait_exponential (multiplier =1 ,min =2 ,max =10 )
)
async def safe_send_message (user_id :int ,text :str ,parse_mode ="HTML",**kwargs ):
    try :
        await send_message_with_retry(user_id, text, parse_mode=parse_mode, **kwargs)
        return True 
    except TelegramForbiddenError :
        logging .info (f"User {user_id} blocked the bot or hasn't started conversation")
        return False 
    except Exception as e :
        logging .error (f"Error sending message to user {user_id}: {e}")
        return False 
async def verify_ltc_deposit(bot: Bot, user_id: int, address: str, track_id: str, coin: str, txid: str = None):
    if coin == "LTC":
        # If we have a txid from OxaPay, use BlockCypher to verify it
        if txid:
            network = "ltc"
            blockcypher_tx_url = f"https://api.blockcypher.com/v1/{network}/main/txs/{txid}"
            
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(blockcypher_tx_url) as resp:
                        # Check content type before parsing JSON
                        content_type = resp.headers.get('Content-Type', '')
                        if 'application/json' not in content_type:
                            logging.error(f"BlockCypher TX API returned non-JSON response: {content_type}")
                            return
                        
                        result = await resp.json()

                        if "error" in result:
                            logging.error(f"BlockCypher TX {result['error']}")
                            return
                        
                        # Check if transaction is confirmed
                        confirmations = result.get("confirmations", 0)
                        if confirmations < 1:
                            await asyncio.sleep(3)
                            await safe_send_message(user_id, "Transaction not yet confirmed")
                            return
                        
                        # Check if this transaction is for our address
                        outputs = result.get("outputs", [])
                        amount_received = 0
                        for output in outputs:
                            if output.get("addresses") and address in output.get("addresses", []):
                                amount_received += output.get("value", 0)
                        
                        if amount_received <= 0:
                            await safe_send_message(user_id, "No transaction found for this address")
                            return
                        
                        crypto_amount = amount_received / 100000000
                        
            except Exception as blockcypher_error:
                logging.error(f"BlockCypher TX API error: {blockcypher_error}")
                await safe_send_message(user_id, "Error verifying transaction!")
                return
        else:
            # Fallback to address balance check if no txid
            network = "ltc"
            blockcypher_url = f"https://api.blockcypher.com/v1/{network}/main/addrs/{address}/balance"

            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(blockcypher_url) as resp:
                        # Check content type before parsing JSON
                        content_type = resp.headers.get('Content-Type', '')
                        if 'application/json' not in content_type:
                            logging.error(f"BlockCypher API returned non-JSON response: {content_type}")
                            return
                        
                        result = await resp.json()

                        if "error" in result:
                            logging.error(f"BlockCypher {result['error']}")
                            return

                        final_n_tx = result.get("final_n_tx", 0)
                        if final_n_tx > 1:
                            async with aiosqlite.connect(DB_PATH) as db:
                                await db.execute(
                                    'DELETE FROM wallet WHERE track_id = ?',
                                    (track_id,)
                                )
                                await db.commit()
                            await safe_send_message(user_id, "Address already used")
                            return

                        balance = result.get("total_received", 0)
                        if balance <= 0:
                            balance = result.get("unconfirmed_balance", 0)
                        
                        if balance <= 0:
                            await asyncio.sleep(3)
                            await safe_send_message(user_id, "No deposit detected")
                            return

                        crypto_amount = balance / 100000000

            except Exception as blockcypher_error:
                logging.error(f"BlockCypher API error: {blockcypher_error}")
                await safe_send_message(user_id, "Error!")
                return

        crypto_price = await get_crypto_price("LTC")
        if crypto_price <= 0:
            logging.error(f"Invalid {coin} price: {crypto_price}")
            await safe_send_message(user_id, "Error getting price!")
            return

        usd_amount = crypto_amount * crypto_price

        async with aiosqlite.connect(DB_PATH) as db:
            cursor = await db.execute(
                'SELECT username FROM users WHERE "user_id" = ?', (user_id,)
            )
            user = await cursor.fetchone()
            if not user:
                logging.error(f"User {user_id} not found for deposit {track_id}")
                await safe_send_message(user_id, "User not found!")
                return
            username = user[0]

            await db.execute("BEGIN TRANSACTION")
            await db.execute(
                "UPDATE users SET balance = balance + ? WHERE user_id = ?",
                (usd_amount, user_id)
            )
            await db.execute(
                "UPDATE wallet SET status = 'paid', amount = ? WHERE track_id = ?",
                (usd_amount, track_id)
            )
            now_str = now_est().isoformat()
            await db.execute(
                """
                INSERT INTO balance_logs (user_id, log_date, amount, note)
                VALUES (?, ?, ?, 'Deposit')
                """,
                (user_id, now_str, usd_amount)
            )
            await db.commit()

        await safe_send_message(
            user_id,
            f"<i>Depo Department</i>\n\n"
            f"Payment received! <b>${usd_amount:,.2f}</b>",
            parse_mode="HTML"
        )
        try:
            await safe_send_message(
                TRANSACTION_CHANNEL,
                f"✅Deposit\n<i>@{username}</i>\n"
                f"<b>${usd_amount:,.2f}</b>"
            )
        except Exception as e:
            logging.error(f"Failed to send transaction channel message: {e}")

        logging.info(f"Processed deposit {track_id} for user {user_id}: ${usd_amount:.2f} ({crypto_amount} {coin})")

    else:
        logging.error(f"verify_ltc_deposit called with non-LTC coin: {coin}")
        await safe_send_message(user_id, "Error: Wrong coin!")

async def cleanup_expired_emoji_games ():
    """Clean up emoji games that have been in ongoing state for too long"""
    while True :
        await asyncio.sleep (20 )
        try :
            async with aiosqlite .connect (DB_PATH )as db :

                expired_time =(datetime .now ()-timedelta (minutes =3 )).isoformat ()


                cursor =await db .execute (
                """SELECT id, creator_id, acceptor_id, bet_amount, status 
                    FROM games 
                    WHERE status = 'ongoing' 
                    AND date_created < ? 
                    AND game_emoji IN ('🎲', '🎳', '🎯', '⚽', '🏀')
                    AND game_type IS NULL""",
                (expired_time ,)
                )
                expired_games =await cursor .fetchall ()
                await cursor .close ()

                for game_id ,creator_id ,acceptor_id ,bet_amount ,status in expired_games :
                    if status !='ongoing':
                        continue 


                    await db .execute (
                    "DELETE FROM games WHERE id = ?",
                    (game_id ,)
                    )

                    logging .info (f"Deleted expired game {game_id}: refunded ${bet_amount} to players")

                await db .commit ()

        except Exception as e :
            logging .error (f"Error cleaning up expired emoji games: {e}")
async def cleanup_expired_coinflip_games ():
    """Clean up coinflip games that have been in waiting state for too long"""
    while True :
        await asyncio.sleep (300 )
        try :
            async with aiosqlite .connect (DB_PATH )as db :

                expired_time =(datetime .now ()-timedelta (minutes =10 )).isoformat ()
                await db .execute (
                "UPDATE games SET status = 'expired' WHERE status = 'waiting' AND date_created < ? AND game_type = 'coinflip'",
                (expired_time ,)
                )
                await db .commit ()
        except Exception as e :
            logging .error (f"Error cleaning up expired coinflip games: {e}")
async def coinflip_command_handler (message :Message ,command :CommandObject ):
    user_id = message.from_user.id
    
    if not check_message_deduplication(message.message_id, message.chat.id):
        return
    
    if not await check_spam_protection(user_id):
        return
    
    if is_processing_locked(user_id):
        await reply_with_retry(message, "Please wait, your previous game is still being processed.")
        return
    
    set_processing_lock(user_id, True)
    
    try:
        args = command .args .split () if command .args else []
        command_name = command .command.lower()
        
        # Handle direct heads/tails commands like /heads 2
        if command_name in ['heads', 'tails', 'head', 'tail']:
            if len(args) < 1:
                await reply_with_retry(message, 
                    "🪙 <b>Coinflip</b>\n\n"
                    "Flip the coin and try your luck!\n\n"
                    "Usage: /heads amount or /tails amount\n\n"
                    "Examples:\n"
                    "/heads 10$ - bet $10 on heads\n"
                    "/tails 10$ - bet $10 on tails"
                )
                return
            choice = "heads" if command_name in ['heads', 'head'] else "tails"
            bet_str = args[0].lower().replace('$', '')
        # Handle other commands like /c heads 2 or /c 2 heads
        elif len(args) >= 2:
            # Check if first argument is heads/tails (format: /c heads 2)
            if args [0 ].lower () in ['heads', 'tails', 'head', 'tail']:
                choice = "heads" if args [0 ].lower () in ['heads', 'head'] else "tails"
                bet_str = args [1 ].lower ().replace ('$', '')
            # Check if second argument is heads/tails (format: /c 2 heads)  
            elif args [1 ].lower () in ['heads', 'tails', 'head', 'tail']:
                choice = "heads" if args [1 ].lower () in ['heads', 'head'] else "tails"
                bet_str = args [0 ].lower ().replace ('$', '')
            else :
                await reply_with_retry(message, "Please choose heads or tails")
                return
        else:
            await reply_with_retry(message, 
                "🪙 <b>Coinflip</b>\n\n"
                "Flip the coin and try your luck!\n\n"
                "Usage: /heads amount or /tails amount\n\n"
                "Examples:\n"
                "/heads 10$ - bet $10 on heads\n"
                "/tails 10$ - bet $10 on tails"
            )
            return

        # Get user first
        user = await get_or_create_user (message .from_user .id , message .from_user .username , message .from_user .full_name )
        
        if bet_str == "all":
            bet = user ["balance"]
        elif bet_str == "half":
            bet = user ["balance"] / 2 
        else :
            bet = float (bet_str )
            
        if bet <= 0 :
            await reply_with_retry(message, "Check your bet")
            return 
        if bet < MIN_BET :
            await reply_with_retry(message, f"Minimum bet is <b>${MIN_BET:,.2f}</b>")
            return 
        if bet > MAX_BET :
            await reply_with_retry(message, f"Maximum bet is <b>${MAX_BET:,.2f}</b>")
            return 
            
        if user ["balance"] < bet :
            await reply_with_retry(message, f"Insufficient balance! You have <b>${user['balance']:,.2f}</b>")
            return 

        server_seed = secrets.token_hex (16)
        client_seed = secrets.token_hex (16)
        
        # Use the exact same algorithm as the online verification code
        combined = server_seed + client_seed
        seed_int = int(combined, 16)
        random.seed(seed_int)
        flip = random.randint(0, 1)
        result = "heads" if flip == 1 else "tails"
        
        sticker_id = HEADS_GIF if result == "heads" else TAILS_GIF
        try:
            await send_sticker_with_retry(message.chat.id, sticker_id, reply_to_message_id=message.message_id)
        except Exception as e:
            logging.warning(f"Failed to send coinflip sticker: {e}")
            # Continue with the game even if sticker fails
        
        await asyncio.sleep (3)
        
        won = choice == result
        if won :
            win_amount = bet * 1.92
            profit = win_amount - bet
            new_balance = user ["balance"] - bet + win_amount
            await update_user (
                user_id = message .from_user .id ,
                balance = new_balance ,
                total_wagered = user ["total_wagered"] + bet ,
                weekly_wagered = user ["weekly_wagered"] + bet ,
                total_won = user ["total_won"] + win_amount ,
                wins = user ["wins"] + 1 ,
                games_played = user ["games_played"] + 1 
            )
            
            # Add to game history
            await add_match_history(message.from_user.id, "win", f"🪙 <b>${win_amount:,.2f}</b>")
            
            # Send win announcement to channel
            await send_win_announcement(user, win_amount, "Coinflip")
            
            result_text = (
                f"<b>Coinflip</b>\n\n"
                f"Bet was {choice}, outcome is {result}.\n"
                f"${bet:,.2f} → ${win_amount:,.2f}✅"
            )
        else :
            win_amount = bet * 1.92
            new_balance = user ["balance"] - bet
            await update_user (
                user_id = message .from_user .id ,
                balance = new_balance ,
                total_wagered = user ["total_wagered"] + bet ,
                weekly_wagered = user ["weekly_wagered"] + bet ,
                losses = user ["losses"] + 1 ,
                games_played = user ["games_played"] + 1 
            )
            
            # Add to game history
            await add_match_history(message.from_user.id, "lose", f"🪙 <b>${bet:,.2f}</b>")
            
            result_text = (
                f"<b>Coinflip</b>\n\n"
                f"Bet was {choice}, outcome is {result}.\n"
                f"${bet:,.2f} → ${win_amount:,.2f}❌"
            )
        
        # Store seeds in a separate cache with a short ID
        verify_id = secrets.token_hex(8)  # 16 character ID
        coinflip_verify_cache[verify_id] = {
            "user_id": message.from_user.id,
            "server_seed": server_seed,
            "client_seed": client_seed
        }
        
        
        keyboard = InlineKeyboardMarkup (inline_keyboard =[
            [InlineKeyboardButton (text = "🔍 Verify Fairness", callback_data = f"verify_coinflip:{verify_id}")]
        ])
        
        await reply_with_retry(message, result_text, reply_markup=keyboard)
        
    except ValueError :
        await reply_with_retry(message, "Invalid bet amount")
    except Exception as e :
        logging .error (f"Error in coinflip: {e}")
    finally:
        set_processing_lock(user_id, False)

async def verify_coinflip_callback(callback: CallbackQuery):
    try:
        logging.info(f"verify_coinflip_callback called with data: {callback.data}")
        verify_id = callback.data.split(":", 1)[1]
        verify_data = coinflip_verify_cache.get(verify_id)
        logging.info(f"verify_id: {verify_id}, verify_data: {verify_data}")
        
        if not verify_data:
            await callback.answer("Verification expired", show_alert=True)
            return
            
        if callback.from_user.id != verify_data["user_id"]:
            await callback.answer("Not your game", show_alert=True)
            return
            
        server_seed = verify_data["server_seed"]
        client_seed = verify_data["client_seed"]
        
        # Use the exact same algorithm as the online verification code
        combined = server_seed + client_seed
        seed_int = int(combined, 16)
        random.seed(seed_int)
        flip = random.randint(0, 1)
        result = "Head" if flip == 1 else "Tail"
        
        verification_text = (
            f"🔍 <b>Coinflip Verification</b>\n\n"
            f"<a href='https://www.online-python.com/J1vpBKcuF6'>🔗 Verify fairness</a>\n\n"
            f"Server seed: <code>{server_seed}</code>\n\n"
            f"Client seed: <code>{client_seed}</code>\n\n"
            f"<b>Result:</b> {result}"
        )
        
        try:
            await callback.message.edit_text(verification_text, parse_mode="HTML", disable_web_page_preview=True)
        except Exception as edit_error:
            logging.error(f"Error editing verification message: {edit_error}")
            await reply_with_retry(callback.message, verification_text, parse_mode="HTML", disable_web_page_preview=True)
        
        await callback.answer()
        
    except Exception as e:
        logging.error(f"Error in verify_coinflip_callback: {e}")
        await callback.answer("Error verifying", show_alert=True)


def calculate_coinflip_result (server_seed ,client_seed ,nonce ,is_pvp =False ):
    message =f"{client_seed}:{nonce}"
    hmac_hash =hmac .new (
    server_seed .encode (),
    message .encode (),
    hashlib .sha256 
    ).hexdigest ()
    hex_value =hmac_hash [:8 ]
    decimal_value =int (hex_value ,16 )/(16 **8 )
    outcome ="tails"if decimal_value <0.5 else "heads"
    return outcome ,hmac_hash 
@retry (
retry = retry_if_exception_type((aiosqlite.OperationalError, aiohttp.ClientError)),
stop = stop_after_attempt(3),
wait = wait_exponential(multiplier=1, min=2, max=10)
)
async def process_withdrawal(user_id: int, amount_usd: float, address: str, bot: Bot):
    if amount_usd < MIN_WITHDRAWAL:
        return {"success": False, "error": f"Minimum withdrawal is ${MIN_WITHDRAWAL}", "api_response": None}

    if not re.match(LTC_ADDRESS_REGEX, address):
        await safe_send_message(user_id, "not even ltc g")
        return {"success": False, "error": "Invalid LTC address format", "api_response": None}

    try:
        async with aiosqlite.connect(DB_PATH, timeout=30) as db:
            await db.execute("PRAGMA journal_mode=WAL")

            # Check if user has deposited within last 500 seconds (anti-fraud measure)
            cursor = await db.execute(
                "SELECT MAX(log_date) FROM balance_logs WHERE user_id = ? AND note = 'Deposit' AND amount > 0",
                (user_id,)
            )
            last_deposit_time = (await cursor.fetchone())[0]

            if last_deposit_time:
                deposit_time = datetime.fromisoformat(last_deposit_time)
                if (now_est() - deposit_time).total_seconds() < 500:
                    await safe_send_message(user_id, "pls wait\n\n<b>depo not conf</b>")
                    return {"success": False, "error": "Deposit not confirmed yet", "api_response": None}

            # Check hourly withdrawal limit
            cursor = await db.execute(
                "SELECT COUNT(*) FROM withdrawals WHERE user_id = ? AND created_at > datetime('now', '-1 hour')",
                (user_id,)
            )
            hourly_withdrawals = (await cursor.fetchone())[0]

            if hourly_withdrawals >= 4:
                await safe_send_message(user_id, "/support for more detail")
                return {"success": False, "error": "Hourly withdrawal limit exceeded", "api_response": None}

            # Begin transaction
            await db.execute("BEGIN IMMEDIATE TRANSACTION")

            # Get user data
            cursor = await db.execute(
                "SELECT balance, username, total_wagered FROM users WHERE user_id = ?",
                (user_id,)
            )
            user_row = await cursor.fetchone()

            if not user_row:
                await db.execute("ROLLBACK")
                await safe_send_message(user_id, "/support for more detail")
                return {"success": False, "error": "User not found", "api_response": None}

            balance, username, total_wagered = user_row

            # Balance already checked and deducted when withdrawal request was made

            # Calculate total deposits and tips received
            cursor = await db.execute(
                "SELECT SUM(CASE WHEN note = 'Deposit' AND amount > 0 THEN amount ELSE 0 END), "
                "SUM(CASE WHEN note = 'Tip' AND amount > 0 THEN amount ELSE 0 END) "
                "FROM balance_logs WHERE user_id = ?",
                (user_id,)
            )
            result = await cursor.fetchone()
            total_deposits = result[0] or 0.0
            total_tips_received = result[1] or 0.0

            # NEW CHECK: If user received tips but never deposited
            if total_tips_received > 0 and total_deposits == 0:
                await db.execute("ROLLBACK")
                await safe_send_message(
                    user_id,
                    "❌ Cannot withdraw - You received tips but never made a deposit\n\n"
                    "Make at least one deposit before withdrawing tip amounts"
                )
                return {"success": False, "error": "Must deposit before withdrawing tips", "api_response": None}

            if total_tips_received > 0:
                required_tip_wager = total_tips_received * 0.5 
                if total_wagered < required_tip_wager:
                    remaining_wager = required_tip_wager - total_wagered
                    await db.execute("ROLLBACK")
                    await safe_send_message(
                        user_id,
                        f"You've received <i>${format_number(total_tips_received)}</i> in tips bet <b>${format_number(remaining_wager)}</b> more to /wd"
                    )
                    return {"success": False, "error": "Insufficient wagering for tips", "api_response": None}

            if total_deposits > 0 and total_tips_received > total_deposits * 0.1:
                await db.execute("ROLLBACK")
                await safe_send_message(
                    user_id,
                    "/support"
                )
                return {"success": False, "error": "Suspicious tip activity", "api_response": None}

            # Standard wagering requirement (30% of deposits)
            required_wager = total_deposits * 0.3
            if total_wagered < required_wager:
                remaining_wager = required_wager - total_wagered
                await db.execute("ROLLBACK")
                await safe_send_message(
                    user_id,
                    f"bet <b>${format_number(remaining_wager)}</b> more"
                )
                return {"success": False, "error": "Insufficient wagering requirement", "api_response": None}

            # Calculate fees
            fee = round(amount_usd * WITHDRAWAL_FEE_PERCENT + FIXED_FEE, 2)
            net_amount_usd = amount_usd - fee

            if net_amount_usd <= 0:
                await db.execute("ROLLBACK")
                return {"success": False, "error": "Amount too small after fees", "api_response": None}

            # Get LTC price and calculate amount
            ltc_price = await get_crypto_price("LTC")
            if ltc_price <= 0:
                await db.execute("ROLLBACK")
                return {"success": False, "error": "Unable to get LTC price", "api_response": None}

            amount_ltc = round(net_amount_usd / ltc_price, 3)  # More precision for crypto

            # Check OxaPay balance instead of database house balance
            # We'll let OxaPay handle the balance check since that's where the money actually is

            # Process payout through OxaPay
            url = "https://api.oxapay.com/v1/payout"
            data = {
                "address": address,
                "currency": "LTC",
                "network": "LTC",
                "amount": amount_ltc
            }
            headers = {"payout_api_key": PAYOUT_API_KEY, "Content-Type": "application/json"}

            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=data, headers=headers, timeout=15) as response:
                    response_text = await response.text()
                    logging.info(f"Withdrawal API Response for user {user_id} - Status: {response.status}, Response: {response_text}")
                    
                    if response.status != 200:
                        error_msg = f"API returned status {response.status}: {response_text}"
                        logging.error(f"Withdrawal API error for user {user_id}: {error_msg}")
                        await db.execute("ROLLBACK")
                        await safe_send_message(user_id, f"❌ Withdrawal failed: API error {response.status}")
                        return {"success": False, "error": error_msg, "api_response": response_text}

                    try:
                        result = await response.json()
                    except aiohttp.ContentTypeError:
                        error_msg = f"Invalid JSON response from payout API: {response_text}"
                        logging.error(f"Invalid JSON response from payout API for user {user_id}: {response_text}")
                        await db.execute("ROLLBACK")
                        await safe_send_message(user_id, "❌ Withdrawal failed: Invalid API response")
                        return {"success": False, "error": error_msg, "api_response": response_text}

                    if result.get("error") and result["error"].get("message"):
                        error_msg = result["error"]["message"]
                        logging.error(f"Payout API error for user {user_id}: {error_msg} - Full response: {result}")
                        await db.execute("ROLLBACK")
                        await safe_send_message(user_id, f"❌ Withdrawal failed: {error_msg}")
                        return {"success": False, "error": error_msg, "api_response": result}

                    if result.get("status") != 200:
                        error_msg = f"API status {result.get('status')}: {result}"
                        logging.error(f"Withdrawal failed for user {user_id}: {error_msg}")
                        await db.execute("ROLLBACK")
                        await safe_send_message(user_id, f"❌ Withdrawal failed: Status {result.get('status')}")
                        return {"success": False, "error": error_msg, "api_response": result}

                    data = result.get("data", {})
                    track_id = data.get("track_id")
                    payout_status = data.get("status")

                    if not track_id or not payout_status:
                        error_msg = f"Missing track_id or status in response: {data}"
                        logging.error(f"Missing track_id or status in payout response for user {user_id}: {data}")
                        await db.execute("ROLLBACK")
                        await safe_send_message(user_id, "❌ Withdrawal failed: Invalid response format")
                        return {"success": False, "error": error_msg, "api_response": result}

                    # User balance already deducted when withdrawal request was made

                    # Note: House balance not updated since money comes from OxaPay

                    # Log withdrawal
                    now_str = now_est().isoformat()
                    await db.execute(
                        """
                        INSERT INTO withdrawals (user_id, amount, address, txid, status, created_at)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (user_id, amount_usd, address, track_id, payout_status, now_str)
                    )

                    # Balance log already created when withdrawal request was made

                    # House balance log removed since money comes from OxaPay

                    await db.execute("COMMIT")

            # Success message
            await safe_send_message(
                user_id,
                f"<i>Cashout Department</i>\n\n"
                f"💸 Withdrawal operation success! Wait for the transaction to be confirmed",
                parse_mode="HTML"
            )

            # Transaction channel notification
            try:
                await safe_send_message(
                    TRANSACTION_CHANNEL,
                    f"☹Withdraw\n@{username}\n<b>${amount_usd:,.2f}</b>"
                )
            except Exception as e:
                logging.error(f"Failed to send transaction channel message: {e}")

            return {"success": True, "track_id": track_id, "api_response": result}

    except aiosqlite.OperationalError as e:
        logging.error(f"Database error for user {user_id}: {e}", exc_info=True)
        try:
            await db.execute("ROLLBACK")
        except:
            pass
        await safe_send_message(user_id, "db erorr /support")
        return {"success": False, "error": f"Database error: {str(e)}", "api_response": None}
    except aiosqlite.IntegrityError as e:
        logging.error(f"Database integrity error for user {user_id}: {e}", exc_info=True)
        try:
            await db.execute("ROLLBACK")
        except:
            pass
        await safe_send_message(user_id, "db erorr /support")
        return {"success": False, "error": f"Database integrity error: {str(e)}", "api_response": None}
    except Exception as e:
        logging.error(f"Unexpected error during withdrawal for user {user_id}: {e}", exc_info=True)
        try:
            await db.execute("ROLLBACK")
        except:
            pass
        await safe_send_message(user_id, "db erorr /support")
        return {"success": False, "error": f"Unexpected error: {str(e)}", "api_response": None}
async def delete_failed_command (message :types .Message ):
    if message .from_user .id not in ADMIN_IDS :
        return 

    try :
        async with aiosqlite .connect (DB_PATH )as db :

            cursor =await db .execute ('SELECT COUNT(*) FROM wallet WHERE status = "failed"')
            count =(await cursor .fetchone ())[0 ]

            if count ==0 :
                await message .answer ("no failed depo addresses")
                return 


            await db .execute ('DELETE FROM wallet WHERE status = "failed"')
            await db .commit ()

            await message .answer (f"✅ Successfully deleted {count} failed deposits")

    except Exception as e :
        await message .answer ("❌ Error deleting failed deposits\nnigger!")
async def stats_handler(message: Message):
    user = await get_or_create_user(
        message.from_user.id,
        message.from_user.username,
        message.from_user.full_name
    )

    def fmtd(s):
        if not s:
            return None, None, None
        d = datetime.fromisoformat(s)
        return d.month, d.day, d.year % 100

    month, day, year = fmtd(user["join_date"])

    clock_emojis = {
        1: "🕐", 2: "🕑", 3: "🕒", 4: "🕓",
        5: "🕔", 6: "🕕", 7: "🕖", 8: "🕗",
        9: "🕘", 10: "🕙", 11: "🕚", 12: "🕛"
    }
    month_clock = clock_emojis.get(month, "") if month else ""

    level_info = get_user_level(user["total_wagered"])
    current_level = level_info["current"]

    pnl = user['total_won'] - user['total_wagered']
    pnl_formatted = f"+${pnl:,.2f}" if pnl >= 0 else f"-${abs(pnl):,.2f}"

    level_text = f"Level • <b>{current_level['name'] if current_level else '🌩️ Cumulonimbus I'}</b>\n\n"

    joined_text = f"{month_clock} Joined {month}/{day}/{year}" if month else "Joined not yet"

    msg = (
        f"{level_text}"
        f"Games Played • <b>{user['games_played']:,}</b>\n"
        f"Wins • <b>{user['wins']:,}</b>\n"
        f"Total Wagered • <b>${user['total_wagered']:,.2f}</b>\n"
        f"Total Won • <b>${user['total_won']:,.2f}</b>\n"
        f"PnL • <b>{pnl_formatted}</b>\n\n"
        f"{joined_text}"
    )

    if message.chat.type == 'private':
        await message.answer(msg, parse_mode=ParseMode.HTML)
    else:
        await message.reply(msg, parse_mode=ParseMode.HTML)

async def start_handler (message :Message ,state :FSMContext ):
    text_parts =message .text .strip ().split (maxsplit =1 )
    param =text_parts [1 ]if len (text_parts )>1 else ""
    user =await get_or_create_user (
    message .from_user .id ,
    message .from_user .username ,
    message .from_user .full_name 
    )


    if param .isdigit ()and not user .get ("referred_by"):
        referrer_id =int (param )
        logging .info (f"Processing referral: param={param}, user_id={user['user_id']}, referred_by={user.get('referred_by')}")
        if referrer_id !=user ["user_id"]:
            referrer =await get_user (referrer_id )
            if referrer :
                await update_user (user ["user_id"],referred_by =referrer_id )
                async with aiosqlite .connect (DB_PATH )as db :
                    await db .execute (
                    "INSERT OR IGNORE INTO referrals (referrer_id, referred_id) VALUES (?, ?)",
                    (referrer_id ,user ["user_id"])
                    )
                    await db .commit ()
                logging .info (f"Set referral: user {user['user_id']} referred by {referrer_id}")
            else :
                logging .info (f"Referrer {referrer_id} not found")

    if message .chat .type =='private':
        if param =="deposit":
            await deposit_command (message ,state )
        elif param =="withdraw":
            await withdraw_command (message ,FSMContext (dp.storage ,message .from_user .id ))
        else :
            username =user ['full_name']

            welcome_message =(
            f"👋 <b>Welcome to <i>wasted</i>, {username}!</b>\n\n"
            "<b>📣 How To Start?</b>\n"
            "Make sure you have a balance.\n"
            "Enter <code>/dice 1</code> in a group and you're ready!\n"
            "More help? • /support\n\n"
            "<b>📌 What games can I play?</b>\n"
            "‎  🪙 Coinflip • /flip\n"
            "‎  🎲 Dice • /dice\n"
            #"‎  🎲 Dice Roulette • /dr\n"
            "‎  🎳 Bowling • /bowl\n"
            "‎  🎯 Darts • /dart\n"
            "‎  ⚽ Soccer • /ball\n"
            "‎  🏀 Basketball • /bask\n\n"
            "<b>🎚 Level Up</b>\n"
            "‎  🎁 Weekly Bonuses • /weekly\n"
            "‎  🤝 Referral Earnings • /ref\n\n"
            "🍀 <b>Enjoy the games!</b>"
            )


            await message .answer (
            welcome_message ,
            parse_mode =ParseMode .HTML ,
            reply_markup =InlineKeyboardMarkup (
            inline_keyboard =[
            [
            InlineKeyboardButton (text ="📥 Deposit",url =f"https://t.me/{BOT_USERNAME}?start=deposit"),
            InlineKeyboardButton (text ="📤 Withdraw",url =f"https://t.me/{BOT_USERNAME}?start=withdraw")
            ]
            ]
            )
            )
    else :

        level_info =get_user_level (user ["total_wagered"])
        current_level =level_info ["current"]
        progress =level_info ["progress"]


        bar_length =11 
        filled_length =int (bar_length *progress /100 )
        empty_length =bar_length -filled_length 
        progress_bar ="█"*filled_length +"░"*empty_length 
        level_text =f"<b>{current_level['name'] if current_level else '🌩️ Cumulonimbus I'}</b> [{progress_bar}] {progress:.0f}%\n"

        try :
            ltc_price =await get_crypto_price ("LTC")
            ltc_amount =user ['balance']/ltc_price if ltc_price >0 else 0 
            balance_text =(
            f"<b>{user['full_name']}</b>'s balance\n\n"
            f"<b>${format_number(user['balance'])}</b> ({ltc_amount:.3f} LTC)"
            )
        except Exception as e :
            logging .error (f"Error getting LTC price: {e}")
            balance_text =f"<b>{user['full_name']}'s balance</b>\n\n• <b>${format_number(user['balance'])}</b>"


        await message .reply (
        f"{level_text}\n"
        "<b>📣 What games can I play?</b>\n"
        "‎  🪙 Coinflip • /flip\n"
        "‎  🎲 Dice • /dice\n"
        #"‎  🎲 Dice Roulette • /dr\n"
        "‎  🎳 Bowling • /bowl\n"
        "‎  🎯 Darts • /dart\n"
        "‎  ⚽ Soccer • /ball\n"
        "‎  🏀 Basketball • /bask\n\n"
        f"{balance_text}",
        parse_mode =ParseMode .HTML ,
        reply_markup =InlineKeyboardMarkup (
        inline_keyboard =[
        [
        InlineKeyboardButton (text ="📥 Deposit",url =f"https://t.me/{BOT_USERNAME}?start=deposit"),
        InlineKeyboardButton (text ="📤 Withdraw",url =f"https://t.me/{BOT_USERNAME}?start=withdraw")
        ],
        [InlineKeyboardButton (text ="🗂",callback_data ="show_more_content_menu")]
        ]
        )
        )

async def menu_callback_handler (callback :CallbackQuery ):
    try :
        user =await get_or_create_user (
        callback .from_user .id ,
        callback .from_user .username ,
        callback .from_user .full_name 
        )


        try :
            ltc_price =await get_crypto_price ("LTC")
            ltc_amount =user ['balance']/ltc_price if ltc_price >0 else 0 
            balance_text =(
            f"<b>{user['full_name']}</b>'s balance\n\n"
            f"<b>${format_number(user['balance'])}</b> ({ltc_amount:.3f} LTC)"
            )
        except Exception as e :
            logging .error (f"Error getting LTC price: {e}")
            balance_text =f"<b>balance</b>\n\n• <b>${format_number(user['balance'])}</b>"

        if callback .data =="show_more_content_menu":
            await callback .message .edit_text (
            text =f"🗂\n\n{balance_text}",
            parse_mode =ParseMode .HTML ,
            reply_markup =InlineKeyboardMarkup (inline_keyboard =[
            [InlineKeyboardButton (text ="🌎 Leaderboard",callback_data ="leaderboard_handler")],
            [InlineKeyboardButton (text ="🔍 House",callback_data ="housebal_handler")],
            [InlineKeyboardButton (text ="🔙",callback_data ="back_to_main")]
            ])
            )

        elif callback .data =="back_to_main":
            await callback .message .edit_text (
            text =f"{balance_text}",
            parse_mode =ParseMode .HTML ,
            reply_markup =InlineKeyboardMarkup (inline_keyboard =[
            [
            InlineKeyboardButton (text ="📥 Deposit",url =f"https://t.me/{BOT_USERNAME}?start=deposit"),
            InlineKeyboardButton (text ="📤 Withdraw",url =f"https://t.me/{BOT_USERNAME}?start=withdraw")
            ],
            [InlineKeyboardButton (text ="🗂",callback_data ="show_more_content_menu")]
            ])
            )

        await callback .answer ()

    except Exception as e :
        logging .debug (f"Error in menu_callback_handler: {e}")
def split_combined_token (combined_token :str )->Tuple [str ,str ]:
    if len (combined_token )<7 :
        raise ValueError ("Invalid")
    order_id =combined_token [:6 ]
    security_token =combined_token [6 :]
    return order_id ,security_token 
async def verify_database_schema ():
    """Verify and fix database schema if needed"""
    async with aiosqlite .connect (DB_PATH )as db :

        cursor =await db .execute ("PRAGMA table_info(balance_logs)")
        columns ={row [1 ]for row in await cursor .fetchall ()}

        if "log_date"not in columns :
            logging .error ("Missing log_date column in balance_logs table")



        cursor =await db .execute ("PRAGMA table_info(withdrawals)")
        columns ={row [1 ]for row in await cursor .fetchall ()}

        if "created_at"not in columns :
            logging .error ("Missing created_at column in withdrawals table")

    logging .info ("Database schema verification completed")
def leaderboard_cooldown (func ):
    async def wrapper (callback :CallbackQuery ):
        user_id =callback .from_user .id 
        current_time =time .time ()

        if user_id in leaderboard_cooldowns :
            remaining =int (leaderboard_cooldowns [user_id ]+COOLDOWN_TIME -current_time )
            if remaining >0 :
                return 

        leaderboard_cooldowns [user_id ]=current_time 
        return await func (callback )
    return wrapper 

def house_stats_cooldown (func ):
    async def wrapper (callback :CallbackQuery ):
        user_id =callback .from_user .id 
        current_time =time .time ()

        if user_id in house_stats_cooldowns :
            remaining =int (house_stats_cooldowns [user_id ]+COOLDOWN_TIME -current_time )
            if remaining >0 :
                return 

        house_stats_cooldowns [user_id ]=current_time 
        return await func (callback )
    return wrapper 
async def deposit_command(message: Message, state: FSMContext):
    user_id = message.from_user.id
    try:
        user = await get_user(message.from_user.id)
        if message.chat.type != 'private':
            try:
                ltc_price = await get_crypto_price("LTC")
                ltc_amount = user['balance'] / ltc_price if ltc_price > 0 else 0
                balance_text = f"<b>${format_number(user['balance'])}</b>"
            except Exception as e:
                logging.error(f"Error getting Litecoin price: {e}")
                balance_text = f"💰<b>Your Balance</b>\n\n<b>${format_number(user['balance'])}</b>"

            keyboard = InlineKeyboardMarkup(
                inline_keyboard=[[
                    InlineKeyboardButton(
                        text="📥 Deposit",
                        url=f"https://t.me/{BOT_USERNAME}?start=deposit"
                    ),
                    InlineKeyboardButton(
                        text="📤 Withdraw",
                        url=f"https://t.me/{BOT_USERNAME}?start=withdraw"
                    )
                ]]
            )
            await message.reply(
                balance_text,
                parse_mode=ParseMode.HTML,
                reply_markup=keyboard
            )
            return

        # Show all available deposit options
        keyboard_buttons = []
        
        keyboard_buttons.append([
            InlineKeyboardButton(text="Litecoin", callback_data="deposit_coin:LTC")
        ])
        keyboard_buttons.append([
            InlineKeyboardButton(text="Bitcoin", callback_data="deposit_coin:BTC"),
            InlineKeyboardButton(text="Ethereum", callback_data="deposit_coin:ETH")
        ])
        keyboard_buttons.append([
            InlineKeyboardButton(text="Ton", callback_data="deposit_coin:TON"),
            InlineKeyboardButton(text="Solana", callback_data="deposit_coin:SOL")
        ])
        keyboard_buttons.append([
            InlineKeyboardButton(text="USDT-ERC20", callback_data="deposit_coin:USDT-ERC20"),
            InlineKeyboardButton(text="Tron", callback_data="deposit_coin:TRX")
        ])

        keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)

        await message.answer(
            "💰 <b>Choose your preferred deposit</b>",
            parse_mode="HTML",
            reply_markup=keyboard
        )

    except aiosqlite.Error as e:
        logging.error(f"Database error in deposit_command: {e}")
        await message.answer(
            "db erorr",
            parse_mode="HTML"
        )
    except Exception as e:
        logging.error(f"Error in deposit_command: {e}")
        await message.answer(
            "db erorr",
            parse_mode="HTML"
        )
db_lock =asyncio.Lock ()
def coin_to_network (coin ):
    networks ={
    "LTC":"LTC",
    "BTC":"BTC",
    "ETH":"ETH"
    }
    return networks .get (coin ,"LTC")
@retry (
retry =retry_if_exception_type (aiosqlite .OperationalError ),
stop =stop_after_attempt (20 ),
wait =wait_exponential (multiplier =1 ,min =2 ,max =10 ),
reraise =True 
)
async def insert_wallet_record (db ,user_id ,coin ,address ,track_id ,expired_at ,created_at ,order_id =None ,token =None ):
    await db .execute (
    """
        INSERT INTO wallet ("user_id", coin, address, track_id, expired_at, created_at, status, order_id, token)
        VALUES (?, ?, ?, ?, ?, ?, 'new', ?, ?)
        """,
    (user_id ,coin ,address ,track_id ,expired_at ,created_at ,order_id ,token )
    )
    await db .commit ()
async def deposit_coin_callback(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    user_id = callback.from_user.id
    coin = callback.data.split(":")[1]

    try:
        # Get current crypto prices
        coin_price = await get_crypto_price(coin)
        if coin_price <= 0:
            await callback.message.answer(
                "❌ Could not fetch current price. Please try again later.",
                parse_mode=ParseMode.HTML
            )
            return

        # Calculate minimum amounts in crypto
        MIN_DEPOSIT_USD = 1.0  # Minimum $1 USD deposit
        min_coin_amount = MIN_DEPOSIT_USD / coin_price
        
        # Format based on coin
        if coin == "BTC":
            min_amount_formatted = f"{min_coin_amount:.8f}"
            example_amount = "10"  # $10 USD example
            example_crypto = f"{10 / coin_price:.8f}"
        elif coin == "ETH":
            min_amount_formatted = f"{min_coin_amount:.6f}"
            example_amount = "10"  # $10 USD example
            example_crypto = f"{10 / coin_price:.6f}"
        elif coin in ["TON", "SOL"]:
            min_amount_formatted = f"{min_coin_amount:.4f}"
            example_amount = "10"  # $10 USD example
            example_crypto = f"{10 / coin_price:.4f}"
        elif coin in ["USDT-ERC20", "TRX"]:
            min_amount_formatted = f"{min_coin_amount:.2f}"
            example_amount = "10"  # $10 USD example
            example_crypto = f"{10 / coin_price:.2f}"
        else:  # LTC
            min_amount_formatted = f"{min_coin_amount:.4f}"
            example_amount = "10"  # $10 USD example
            example_crypto = f"{10 / coin_price:.3f}"

        url = "https://api.oxapay.com/v1/payment/static-address"
        headers = {
            "merchant_api_key": MERCHANT_API_KEY,
            "Content-Type": "application/json"
        }

        # Map coin names to network names for OxaPay API
        network_mapping = {
            "LTC": "LTC",
            "BTC": "BTC", 
            "ETH": "ETH",
            "TON": "TON",
            "SOL": "SOL",
            "USDT-ERC20": "USDT-ERC20",
            "TRX": "TRX"
        }
        
        if coin in network_mapping:
            data = {"network": network_mapping[coin]}
            result = await make_oxapay_request(url, data, headers)

            if result.get("error") or not result.get("data") or not result["data"].get("address"):
                await callback.message.answer(
                    "erorr",
                    parse_mode=ParseMode.HTML
                )
                return

            data = result.get("data", {})
            address = data.get("address")
            track_id = data.get("track_id")
            created_at = data.get("date")
            expired_at = created_at + 3600

            async with aiosqlite.connect(DB_PATH, timeout=30) as db:
                await db.execute("PRAGMA journal_mode=WAL")
                await db.execute("PRAGMA busy_timeout=7000")

                # Check for existing non-expired address first
                cursor = await db.execute(
                    '''SELECT address, expired_at, track_id FROM wallet 
                    WHERE "user_id" = ? AND coin = ? AND status IN ('new', 'confirming') 
                    AND expired_at > ?''',
                    (user_id, coin, int(time.time()))
                )
                existing = await cursor.fetchone()
                await cursor.close()

                if existing:
                    address, expired_at, track_id = existing
                    keyboard = InlineKeyboardMarkup(inline_keyboard=[[
                        InlineKeyboardButton(text="⬅️ Back", callback_data="balance_deposit")
                    ]])
                    
                    await callback.message.edit_text(
                        f"💳 <b>{coin} deposit</b>\n\n"
                        f"<b>Deposit Address:</b>\n"
                        f"<code>{address}</code>\n\n"
                        f"<b>⚠️ Please note:</b>\n"
                        f"1. The deposit address is temporary and is only issued for 1 hour. A new one will be created after that.\n"
                        f"2. One address accepts only one payment.",
                        parse_mode=ParseMode.HTML,
                        reply_markup=keyboard
                    )
                    return

                # Only create new address if no existing non-expired address
                await insert_wallet_record(
                    db, user_id, coin, address, track_id, expired_at, created_at
                )

                keyboard = InlineKeyboardMarkup(inline_keyboard=[[
                    InlineKeyboardButton(text="⬅️ Back", callback_data="balance_deposit")
                ]])

                await callback.message.edit_text(
                    f"💳 <b>{coin} deposit</b>\n\n"
                    f"<b>Deposit Address:</b>\n"
                    f"<code>{address}</code>\n\n"
                    f"<b>⚠️ Please note:</b>\n"
                    f"1. The deposit address is temporary and is only issued for 1 hour. A new one will be created after that.\n"
                    f"2. One address accepts only one payment.",
                    parse_mode=ParseMode.HTML,
                    reply_markup=keyboard
                )
        else:
            await callback.message.answer(
                "❌ Unsupported coin. Please choose from the available options.",
                parse_mode=ParseMode.HTML
            )

    except aiosqlite.OperationalError as e:
        logging.error(f"Database error in deposit_coin_callback: {e}", exc_info=True)
        await callback.message.answer(
            "erorrr",
            parse_mode=ParseMode.HTML
        )
    except Exception as e:
        logging.error(f"Error in deposit_coin_callback: {e}", exc_info=True)
        await callback.message.answer(
            "erorrr",
            parse_mode=ParseMode.HTML
        )

@retry (
retry =retry_if_exception_type ((aiohttp .ClientError ,asyncio.TimeoutError )),
stop =stop_after_attempt (7 ),
wait =wait_exponential (multiplier =1 ,min =2 ,max =10 )
)
async def make_oxapay_request (url ,data ,headers ):
    async with aiohttp .ClientSession ()as session :
        async with session .post (url ,json =data ,headers =headers ,timeout =15 )as response :
            response .raise_for_status ()
            return await response .json ()
last_check_deposit_click ={}

first_check_deposit_click ={}


CHECK_DEPOSIT_COOLDOWN =60 
CLEANUP_THRESHOLD =3600 

async def check_deposit_callback (callback :CallbackQuery ):
    await asyncio.sleep (5 )
    await callback .answer ()
    user_id =callback .from_user .id 
    data =callback .data .split (":")
    if len (data )!=3 or data [0 ]!="check_deposit":
        return 

    coin =data [1 ]
    track_id =data [2 ]
    if coin not in ACCEPTED_DEPOSIT_COINS :
        return 

    current_time =time .time ()


    if user_id not in first_check_deposit_click :

        first_check_deposit_click [user_id ]=current_time 
    else :

        elapsed_time =current_time -first_check_deposit_click [user_id ]
        if elapsed_time <60 :
            remaining_time =int (60 -elapsed_time )
            await callback .message .answer (f"not detected")
            return 


    last_click =last_check_deposit_click .get (user_id ,0 )
    if last_click +CHECK_DEPOSIT_COOLDOWN >current_time :
        remaining_time =int (CHECK_DEPOSIT_COOLDOWN -(current_time -last_click ))
        await callback .message .answer (f"not detected")
        return 


    last_check_deposit_click [user_id ]=current_time 


    try :
        async with aiosqlite .connect (DB_PATH ,timeout =30 )as db :
            cursor =await db .execute (
            'SELECT address FROM wallet WHERE "user_id" = ? AND coin = ? AND track_id = ? AND status = \'new\'',
            (user_id ,coin ,track_id )
            )
            result =await cursor .fetchone ()
            await cursor .close ()

            if not result :

                first_check_deposit_click .pop (user_id ,None )
                await callback .message .answer ("not detected")
                return 

            address =result [0 ]


        try :
            # The main check_deposits loop handles all currencies with OxaPay
            # No need for manual checking - just notify user
            await callback .message .answer ("Checking deposit... The system will process it automatically when confirmed.")

            first_check_deposit_click .pop (user_id ,None )
        except Exception as e :
            logging .error (f"Error in check_deposit_callback: {e}")

    except aiosqlite .OperationalError as e :
        logging .error (f"Database error in check_deposit_callback: {e}")
    except Exception as e :
        logging .error (f"Unexpected error in check_deposit_callback: {e}")


    try :
        current_time =time .time ()
        stale_users =[
        uid for uid ,timestamp in first_check_deposit_click .items ()
        if current_time -timestamp >CLEANUP_THRESHOLD 
        ]
        for uid in stale_users :
            first_check_deposit_click .pop (uid ,None )
    except Exception as e :
        logging .error (f"Error during cleanup of first_check_deposit_click: {e}")
async def withdraw_command (message :Message ,state :FSMContext ):
    user_id =message .from_user .id 

    try :
        user =await get_user (user_id )
        if not user :
            return 


        ltc_price =await get_crypto_price ("LTC")
        ltc_amount =f"{1.0 / ltc_price:.3f} LTC"if ltc_price >0 else "0.000 LTC"

        if user ["balance"]<MIN_WITHDRAWAL :
            await message .answer (f"You need a minimum of <b>$1</b> ({ltc_amount}) to withdraw")
            return 


        await state .set_state (WithdrawStates .WAITING_AMOUNT )


        await message .reply (
        f"<b>💸 Litecoin withdrawal</b>\n\n"
        f"• Type <b>/wd</b> to start the procedure\n"
        f"• Next, type the <b>amount you want to withdraw</b> Example '67'\n"
        f"• Paste your <b>address right after</b>\n\n"
        f"💡 Type <code>cancel</code> to <b>cancel</b>!",
        parse_mode =ParseMode .HTML 
        )

    except aiosqlite .Error as e :
        logging .error (f"Database error in withdraw_command: {e}")
    except Exception as e :
        logging .error (f"Error in withdraw_command: {e}")

async def withdraw_amount_handler (message :Message ,state :FSMContext ):
    user_id =message .from_user .id 
    text =message .text .strip ().lower ()

    if text in ["cancel","Cancel","CANCEL"]:
        await state .clear ()
        return 

    try :

        if not re .match (r'^\d+(\.\d+)?$',text ):
            await message .reply ("type amt or type <code>cancel</code>")
            return 

        amount =float (text )


        if amount <=0 :
            await message .reply ("type amt or type <code>cancel</code>")
            return 


        MAX_WITHDRAWAL =10000 
        if amount >MAX_WITHDRAWAL :
            await message .reply (f"type smaller amt or type <code>cancel</code>")
            return 

        user =await get_user (user_id )
        if not user :
            await state .clear ()
            return 

        if amount <MIN_WITHDRAWAL :
            await message .reply (f"<b>You need a minimum of $1 to withdraw!!!</b>")
            await state .clear ()
            return 

        if amount >user ["balance"]:
            await message .reply (f"💎 Your balance is <b>${format_number(user['balance'])}</b>")
            await state .clear ()
            return 


        await state .update_data (amount =amount )
        await state .set_state (WithdrawStates .WAITING_ADDRESS )
        await message .reply ("<i>Paste your LTC address to acquire units imperiled</i>")

    except ValueError :
        await message .reply ("valid number or type <code>cancel</code>")
    except aiosqlite .Error as e :
        logging .error (f"Error in withdraw_amount_handler: {e}")
        await message .reply ("A database error occurred. Please try again later.")
        await state .clear ()
    except Exception as e :
        logging .error (f"Error in withdraw_amount_handler: {e}")
        await message .reply ("An error occurred. Please try again later.")
        await state .clear ()

async def withdraw_address_handler (message :Message ,state :FSMContext ):
    user_id =message .from_user .id 
    address =message .text .strip ()

    if address .lower ()=="cancel":
        await state .clear ()
        return 

    try :

        if not re .match (LTC_ADDRESS_REGEX ,address ):
            await message .reply ("not even ltc js type <code>cancel</code>")
            return 


        state_data =await state .get_data ()
        amount =state_data .get ("amount")

        if not amount :
            await state .clear ()
            return 

        user = await get_user(user_id)
        if not user:
            await state.clear()
            return

        if user["balance"] < amount:
            await message.reply("Insufficient balance for withdrawal request")
            await state.clear()
            return

        username = user.get("username", "N/A")
        full_name = user.get("full_name", "N/A")
        
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute(
                "UPDATE users SET balance = balance - ? WHERE user_id = ?",
                (amount, user_id)
            )
            await db.execute(
                "INSERT INTO balance_logs (user_id, log_date, amount, note) VALUES (?, ?, ?, ?)",
                (user_id, now_est().isoformat(), -amount, "Withdrawal Request")
            )
            await db.commit()
        
        request_id = f"wd_{user_id}_{int(time.time())}"
        
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute(
                "INSERT INTO pending_withdrawal_requests (request_id, user_id, amount, address, username, full_name, message_id, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (request_id, user_id, amount, address, username, full_name, message.message_id, now_est().isoformat())
            )
            await db.commit()
        
        pending_withdrawal_requests[request_id] = {
            "user_id": user_id,
            "amount": amount,
            "address": address,
            "username": username,
            "full_name": full_name,
            "timestamp": time.time(),
            "message_id": message.message_id
        }

        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Accept", callback_data=f"approve_withdrawal:{request_id}"),
                InlineKeyboardButton(text="❌ Reject", callback_data=f"reject_withdrawal:{request_id}")
            ]
        ])

        request_text = (
            f"<b>💸 Withdrawal Request</b>\n\n"
            f"<b>User:</b> {full_name}\n"
            f"<b>Username:</b> @{username}\n"
            f"<b>User ID:</b> {user_id}\n"
            f"<b>Amount:</b> ${amount:,.2f}\n"
            f"<b>Address:</b> <code>{address}</code>\n"
            f"<b>Request ID:</b> <code>{request_id}</code>"
        )

        await safe_send_message(
            WITHDRAWAL_REQUEST_CHANNEL,
            request_text,
            parse_mode=ParseMode.HTML,
            reply_markup=keyboard
        )

        await message.reply(
            "✅ <b>Withdrawal request sent!</b>\n\n"
            "Your withdrawal request has been submitted for admin approval.\n"
            "You will be notified once it's processed.",
            parse_mode=ParseMode.HTML
        )
        
        await state .clear ()

    except Exception as e :
        logging .error (f"Error in withdraw_address_handler: {e}")
        await state .clear ()

async def approve_withdrawal_callback(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("You can't click these buttons", show_alert=False)
        return
    
    try:
        request_id = callback.data.split(":", 1)[1]
        
        if request_id not in pending_withdrawal_requests:
            async with aiosqlite.connect(DB_PATH) as db:
                cursor = await db.execute(
                    "SELECT user_id, amount, address, username, full_name, message_id FROM pending_withdrawal_requests WHERE request_id = ?",
                    (request_id,)
                )
                row = await cursor.fetchone()
                if not row:
                    await callback.answer("Request not found", show_alert=False)
                    return
                request_data = {
                    "user_id": row[0],
                    "amount": row[1],
                    "address": row[2],
                    "username": row[3],
                    "full_name": row[4],
                    "message_id": row[5]
                }
        else:
            request_data = pending_withdrawal_requests[request_id]
        
        user_id = request_data["user_id"]
        amount = request_data["amount"]
        address = request_data["address"]
        message_id = request_data.get("message_id")
        
        await callback.message.edit_text(
            f"<b>💸 Withdrawal Request - PROCESSING</b>\n\n"
            f"<b>User:</b> {request_data['full_name']}\n"
            f"<b>Username:</b> @{request_data['username']}\n"
            f"<b>User ID:</b> {user_id}\n"
            f"<b>Amount:</b> ${amount:,.2f}\n"
            f"<b>Address:</b> <code>{address}</code>\n"
            f"<b>Request ID:</b> <code>{request_id}</code>\n\n"
            f"<i>Processing withdrawal...</i>",
            parse_mode=ParseMode.HTML
        )
        
        try:
            result = await process_withdrawal(user_id, amount, address, bot)
            if isinstance(result, dict) and result.get("success"):
                await callback.message.edit_text(
                    f"💸 Withdrawal Request - APPROVED ✅\n\n"
                    f"User: {request_data['full_name']}\n"
                    f"Username: @{request_data['username']}\n"
                    f"User ID: {user_id}\n"
                    f"Amount: ${amount:,.2f}\n"
                    f"Address: {address}\n"
                    f"Request ID: {request_id}\n\n"
                    f"Withdrawal processed successfully"
                )
                
                if message_id:
                    try:
                        await bot.delete_message(chat_id=user_id, message_id=message_id)
                    except:
                        pass
                
                await safe_send_message(
                    user_id,
                    f"✅ Withdrawal Approved!\n\n"
                    f"Your withdrawal of ${amount:,.2f} has been processed.\n"
                    f"Transaction will be completed shortly."
                )
            else:
                # Handle withdrawal failure
                if isinstance(result, dict):
                    error_msg = result.get("error", "API error")
                else:
                    error_msg = "Withdrawal processing failed"
                
                # Check if it's a "Deposit not confirmed yet" error
                if error_msg == "Deposit not confirmed yet":
                    # Keep withdrawal pending - don't refund, show as pending with original buttons
                    await callback.message.edit_text(
                        f"💸 Withdrawal Request - PENDING CONFIRMATION ⏳\n\n"
                        f"User: {request_data['full_name']}\n"
                        f"Username: @{request_data['username']}\n"
                        f"User ID: {user_id}\n"
                        f"Amount: ${amount:,.2f}\n"
                        f"Address: {address}\n"
                        f"Request ID: {request_id}\n\n"
                        f"Status: Waiting for deposit confirmation\n"
                        f"Click Accept again when deposit is confirmed",
                        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                            [
                                InlineKeyboardButton(text="✅ Accept", callback_data=f"approve_withdrawal:{request_id}"),
                                InlineKeyboardButton(text="❌ Reject", callback_data=f"reject_withdrawal:{request_id}")
                            ]
                        ])
                    )
                    
                    # Notify user that withdrawal is pending
                    await safe_send_message(
                        user_id,
                        f"⏳ Withdrawal Pending\n\n"
                        f"Your withdrawal request of ${amount:,.2f} is pending.\n"
                        f"Waiting for your recent deposit to be confirmed.\n\n"
                        f"We'll process it once your deposit is confirmed!"
                    )
                    
                else:
                    # Handle other errors with auto-refund
                    try:
                        async with aiosqlite.connect(DB_PATH) as refund_db:
                            await refund_db.execute("BEGIN IMMEDIATE TRANSACTION")
                            
                            # Refund the user
                            await refund_db.execute(
                                "UPDATE users SET balance = balance + ? WHERE user_id = ?",
                                (amount, user_id)
                            )
                            
                            # Log the refund
                            now_str = now_est().isoformat()
                            await refund_db.execute(
                                "INSERT INTO balance_logs (user_id, log_date, amount, note) VALUES (?, ?, ?, ?)",
                                (user_id, now_str, amount, "Withdrawal Refund - API Failed")
                            )
                            
                            await refund_db.execute("COMMIT")
                            
                            # Notify user of refund
                            await safe_send_message(
                                user_id,
                                f"❌ Withdrawal Rejected\n\n"
                                f"Your withdrawal request of ${amount:,.2f} has been rejected.\n"
                                f"Balance has been refunded to your account."
                            )
                            
                    except Exception as refund_error:
                        logging.error(f"Failed to refund user {user_id} after withdrawal failure: {refund_error}")
                    
                    await callback.message.edit_text(
                        f"💸 Withdrawal Request - ERROR ❌\n\n"
                        f"User: {request_data['full_name']}\n"
                        f"Username: @{request_data['username']}\n"
                        f"User ID: {user_id}\n"
                        f"Amount: ${amount:,.2f}\n"
                        f"Address: {address}\n"
                        f"Request ID: {request_id}\n\n"
                        f"Error: {error_msg}"
                    )
                
        except Exception as e:
            logging.error(f"Error processing withdrawal {request_id}: {e}")
            await callback.message.edit_text(
                f"💸 Withdrawal Request - ERROR ❌\n\n"
                f"User: {request_data['full_name']}\n"
                f"Username: @{request_data['username']}\n"
                f"User ID: {user_id}\n"
                f"Amount: ${amount:,.2f}\n"
                f"Address: {address}\n"
                f"Request ID: {request_id}\n\n"
                f"Error: {str(e)}"
            )
        
        if request_id in pending_withdrawal_requests:
            del pending_withdrawal_requests[request_id]
        
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute("DELETE FROM pending_withdrawal_requests WHERE request_id = ?", (request_id,))
            await db.commit()
        
        await callback.answer("Withdrawal processed")
        
    except Exception as e:
        logging.error(f"Error in approve_withdrawal_callback: {e}")
        await callback.answer("Error processing request", show_alert=True)

async def reject_withdrawal_callback(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("You can't click these buttons", show_alert=False)
        return
    
    try:
        request_id = callback.data.split(":", 1)[1]
        
        if request_id not in pending_withdrawal_requests:
            async with aiosqlite.connect(DB_PATH) as db:
                cursor = await db.execute(
                    "SELECT user_id, amount, address, username, full_name, message_id FROM pending_withdrawal_requests WHERE request_id = ?",
                    (request_id,)
                )
                row = await cursor.fetchone()
                if not row:
                    await callback.answer("Request not found", show_alert=False)
                    return
                request_data = {
                    "user_id": row[0],
                    "amount": row[1],
                    "address": row[2],
                    "username": row[3],
                    "full_name": row[4],
                    "message_id": row[5]
                }
        else:
            request_data = pending_withdrawal_requests[request_id]
        
        user_id = request_data["user_id"]
        amount = request_data["amount"]
        message_id = request_data.get("message_id")
        
        await callback.message.edit_text(
            f"💸 Withdrawal Request - REJECTED ❌\n\n"
            f"User: {request_data['full_name']}\n"
            f"Username: @{request_data['username']}\n"
            f"User ID: {user_id}\n"
            f"Amount: ${amount:,.2f}\n"
            f"Address: {request_data['address']}\n"
            f"Request ID: {request_id}\n\n"
            f"Withdrawal rejected - balance refunded"
        )
        
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute(
                "UPDATE users SET balance = balance + ? WHERE user_id = ?",
                (amount, user_id)
            )
            await db.execute(
                "INSERT INTO balance_logs (user_id, log_date, amount, note) VALUES (?, ?, ?, ?)",
                (user_id, now_est().isoformat(), amount, "Withdrawal Refund")
            )
            await db.commit()
        
        if message_id:
            try:
                await bot.delete_message(chat_id=user_id, message_id=message_id)
            except:
                pass
        
        await safe_send_message(
            user_id,
            f"❌ Withdrawal Rejected\n\n"
            f"Your withdrawal request of ${amount:,.2f} has been rejected.\n"
            f"Balance has been refunded to your account."
        )
        
        if request_id in pending_withdrawal_requests:
            del pending_withdrawal_requests[request_id]
        
        async with aiosqlite.connect(DB_PATH) as db:
            await db.execute("DELETE FROM pending_withdrawal_requests WHERE request_id = ?", (request_id,))
            await db.commit()
        
        await callback.answer("Withdrawal rejected and balance refunded")
        
    except Exception as e:
        logging.error(f"Error in reject_withdrawal_callback: {e}")
        await callback.answer("Error processing request", show_alert=True)

async def get_crypto_price (coin :str ):
    global _last_prices ,_last_fetch_time 

    price_data ={
    'last_updated':0 ,
    'prices':{}
    }

    # Check if we have cached data and it's still fresh
    if os .path .exists (CRYPTO_PRICES_FILE ):
        try :
            with open (CRYPTO_PRICES_FILE ,'r')as f :
                price_data =json .load (f )
                _last_prices =price_data ['prices']
                _last_fetch_time =price_data ['last_updated']

                # Use cached data if it's less than FETCH_INTERVAL seconds old
                if (time .time ()-_last_fetch_time )<FETCH_INTERVAL and coin in _last_prices :
                    return _last_prices .get (coin ,0.0 )
        except Exception as e :
            logging .error (f"Error reading crypto prices file: {e}")

    if coin not in COIN_IDS :
        return 0.0 

    # Use OxaPay API for price fetching
    url = "https://api.oxapay.com/v1/common/prices"
    
    try :
        async with aiohttp .ClientSession (timeout=aiohttp.ClientTimeout(total=10))as session :
            async with session .get (url )as response :
                if response.status == 200:
                    data = await response .json ()
                    
                    if data.get('status') == 200:
                        oxapay_prices = data.get('data', {})
                        
                        # Map OxaPay currency codes to our coin names
                        new_prices = {}
                        for c in COIN_IDS.keys():
                            if c in oxapay_prices:
                                new_prices[c] = float(oxapay_prices[c])
                            else:
                                new_prices[c] = _last_prices.get(c, 0.0)
                        
                        new_price_data = {
                            'last_updated': time.time(),
                            'prices': new_prices
                        }

                        # Try to save to file, but don't fail if we can't
                        try :
                            with open (CRYPTO_PRICES_FILE ,'w')as f :
                                json .dump (new_price_data ,f )
                            _last_prices = new_prices
                            _last_fetch_time = new_price_data['last_updated']
                        except Exception as e :
                            logging .error (f"Error writing crypto prices file: {e}")

                        return new_prices.get(coin, 0.0)
                    else:
                        logging.error(f"OxaPay API error: {data}")
                        return _last_prices.get(coin, 0.0)
                else:
                    logging.error(f"OxaPay API HTTP error: {response.status}")
                    return _last_prices.get(coin, 0.0)
                    
    except aiohttp.ClientError as e :
        logging .error (f"Network error fetching prices from OxaPay: {e}")
        return _last_prices .get (coin ,0.0 )
    except Exception as e :
        logging .error (f"Error fetching prices from OxaPay: {e}")
        return _last_prices .get (coin ,0.0 )

async def balance_handler (message :Message ):
    user =await get_or_create_user (
    message .from_user .id ,
    message .from_user .username ,
    message .from_user .full_name 
    )

    try :
        ltc_price =await get_crypto_price ("LTC")
        ltc_amount =user ['balance']/ltc_price if ltc_price >0 else 0 
        balance_text =(
        f"Balance • <b>${format_number(user['balance'])}</b>"
        )
    except Exception as e :
        logging .error (f"Error getting LTC price: {e}")
        balance_text =f"💰<b>Your Balance</b>\n\n<b>${format_number(user['balance'])}</b>"

    keyboard =InlineKeyboardMarkup (
    inline_keyboard =[[
    InlineKeyboardButton (
    text ="📥 Deposit",
    url =f"https://t.me/{BOT_USERNAME}?start=deposit"
    ),
    InlineKeyboardButton (
    text ="📤 Withdraw",
    url =f"https://t.me/{BOT_USERNAME}?start=withdraw"
    )
    ]]
    )


    if message .chat .type =='private':
        await message .answer (
        balance_text ,
        parse_mode =ParseMode .HTML ,
        reply_markup =keyboard 
        )
    else :
        await message .reply (
        balance_text ,
        parse_mode =ParseMode .HTML ,
        reply_markup =keyboard 
        )


async def cancel_command_handler (message :Message ):

    if not is_admin (message .from_user .id ):
        return 

    chat_id =message .chat .id 
    canceled_count =0 


    async with aiosqlite .connect (DB_PATH )as db :
        cursor =await db .execute ("""
            SELECT id FROM games 
            WHERE status IN ('ongoing')
            AND chat_id = ?
        """,(chat_id ,))
        rows =await cursor .fetchall ()
        await cursor .close ()

    for (gid ,)in rows :
        await finish_game (gid ,"canceled")
        cancel_afk_tasks_for_game (gid )
        canceled_count +=1 

    if canceled_count ==0 :
        await message .reply ("0")
    else :
        await message .reply (
        f"{canceled_count}"
        )
async def view_all_balances(message: Message):
    if not is_admin(message.from_user.id):
        return

    try:
        async with aiosqlite.connect(DB_PATH) as db:
            cursor = await db.execute("""
                SELECT user_id, username, full_name, balance 
                FROM users 
                WHERE user_id != ? AND balance > 5
                ORDER BY balance DESC
            """, (HOUSE_USER_ID,))
            rows = await cursor.fetchall()
            await cursor.close()

        if not rows:
            return

        header = "<b>all</b>\n\n"
        lines = []
        for user_id, username, full_name, balance in rows:
            if username:
                display_name = f"@{username}"
            else:
                display_name = f'<a href="tg://user?id={user_id}">{user_id}</a>'
            
            lines.append(f"{display_name} <b>${format_number(balance)}</b>")

        messages = []
        current_message = header
        for line in lines:
            if len(current_message) + len(line) + 1 > 4096:
                messages.append(current_message)
                current_message = header
            current_message += line + "\n"
        if current_message != header:
            messages.append(current_message)

        for msg in messages:
            try:
                await safe_send_message(
                    user_id=message.from_user.id,
                    text=msg,
                    parse_mode=ParseMode.HTML
                )
            except Exception as e:
                logging.error(f"Failed to send balance message: {e}")
                return

    except aiosqlite.Error as e:
        logging.error(f"Database error in view_all_balances: {e}")
        await message.reply("Database error occurred")
    except Exception as e:
        logging.error(f"Unexpected error in view_all_balances: {e}")
        await message.reply("An unexpected error occurred")

async def reset_weekly_leaderboard (message :Message ):
    if not is_admin (message .from_user .id ):
        return 

    try :
        async with aiosqlite .connect (DB_PATH )as db :

            await db .execute ("UPDATE users SET weekly_wagered = 0, weekly_bonus_claimed = 0")
            current_time =int (time .time ())
            await db .execute ("UPDATE users SET last_weekly_reset = ?",(current_time ,))
            await db .commit ()

        await message .reply ("weekly stat n bonuses dleted")

    except Exception as e :
        logging .error (f"Error resetting weekly: {e}")
        await message .reply ("cant")

def sign_data (data :str )->str :
    return hmac .new (
    key =API_SECRET .encode (),
    msg =data .encode (),
    digestmod =hashlib .sha256 
    ).hexdigest ()
support_conversations ={}
@retry (retry =retry_if_exception_type (requests .exceptions .RequestException ),stop =stop_after_attempt (10 ),wait =wait_exponential (min =2 ,max =10 ))
def api_post (url :str ,data :str ,headers :dict ,timeout :int ):
    return requests .post (url ,data =data ,headers =headers ,timeout =timeout )
async def make_api_request (method :str ,params :dict =None )->dict :
    if params is None :
        params ={}

    url =f'https://ff.io/api/v2/{method}'
    data_str =json .dumps (params )if params else "{}"

    headers ={
    'Content-Type':'application/json; charset=UTF-8',
    'X-API-KEY':API_KEY ,
    'X-API-SIGN':sign_data (data_str )
    }

    try :

        async with aiohttp .ClientSession ()as session :
            async with session .post (url ,data =data_str ,headers =headers ,timeout =30 )as response :
                response .raise_for_status ()
                return await response .json ()
    except Exception as e :
        logging .error (f"API request failed: {e}")
        return {"code":-1 ,"msg":f"API request failed: {e}"}
async def fetch_ffio_currencies ():
    global _ffio_currencies_cache 


    current_time =time .time ()
    if (_ffio_currencies_cache ["data"]is not None and 
    current_time -_ffio_currencies_cache ["last_fetch"]<FFIO_CACHE_DURATION ):
        return _ffio_currencies_cache ["data"]

    try :
        result =await make_api_request ("ccies")

        if result .get ("code")==0 :
            currencies =result .get ("data",[])


            available_coins =[]
            for currency in currencies :
                if currency .get ("recv")==1 :
                    coin_name =currency .get ("coin","")
                    network =currency .get ("network","")
                    code =currency .get ("code","")


                    if coin_name .upper ()=="LTC"or code .upper ()=="LTC":
                        continue 


                    if code ==coin_name :
                        display_name =coin_name 
                    elif code .endswith (coin_name ):
                        network_part =code .replace (coin_name ,"")
                        display_name =f"{coin_name} {network_part}"
                    elif coin_name in code :
                        network_part =code .replace (coin_name ,"")
                        display_name =f"{coin_name} {network_part}"
                    else :
                        display_name =code 

                    available_coins .append ({
                    "code":code ,
                    "display_name":display_name ,
                    "coin":coin_name ,
                    "network":network 
                    })


            unique_coins =[]
            seen_names =set ()
            for coin in available_coins :
                if coin ["display_name"]not in seen_names :
                    seen_names .add (coin ["display_name"])
                    unique_coins .append (coin )


            unique_coins .sort (key =lambda x :x ["display_name"])


            _ffio_currencies_cache ["data"]=unique_coins 
            _ffio_currencies_cache ["last_fetch"]=current_time 

            return unique_coins 
        else :
            logging .error (f"Failed to fetch ff.io currencies: {result.get('msg', 'Unknown error')}")
            return _ffio_currencies_cache ["data"]or []
    except Exception as e :
        logging .error (f"Error fetching ff.io currencies: {e}")
        return _ffio_currencies_cache ["data"]or []

async def stats_handler (message :Message ):
    user =await get_or_create_user (
    message .from_user .id ,
    message .from_user .username ,
    message .from_user .full_name 
    )

    def fmtd (s ):
        if not s :
            return None ,None ,None 
        d =datetime .fromisoformat (s )
        return d .month ,d .day ,d .year %100 

    month ,day ,year =fmtd (user ["join_date"])


    clock_emojis ={
    1 :"🕐",2 :"🕑",3 :"🕒",4 :"🕓",
    5 :"🕔",6 :"🕕",7 :"🕖",8 :"🕗",
    9 :"🕘",10 :"🕙",11 :"🕚",12 :"🕛"
    }
    month_clock =clock_emojis .get (month ,"")if month else ""


    level_info =get_user_level (user ["total_wagered"])
    current_level =level_info ["current"]

    pnl =user ['total_won']-user ['total_wagered']
    pnl_formatted =f"${pnl:,.2f}"if pnl >=0 else f"-${abs(pnl):,.2f}"


    win_percentage =0 
    if user ['games_played']>0 :
        win_percentage =(user ['wins']/user ['games_played'])*100 


    level_text =f"Level • <b>{current_level['name'] if current_level else '🌩️ Cumulonimbus I'}</b>\n"

    joined_text =f"{month_clock} Joined {month}/{day}/{year}"if month else "Joined not yet"


    header =f"ℹ️ <b>Stats of {message.from_user.full_name}</b>\n\n"

    msg =(
    f"{header}"
    f"{level_text}"
    f"Games Played • <b>{user['games_played']:,}</b>\n"
    f"Wins • <b>{user['wins']:,}</b> ({win_percentage:.0f}%)\n"
    f"Total Wagered • <b>${user['total_wagered']:,.2f}</b>\n"
    f"Total Won • <b>${user['total_won']:,.2f}</b>\n"
    f"PnL • <b>{pnl_formatted}</b>\n\n"
    f"{joined_text}"
    )

    if message .chat .type =='private':
        await message .answer (msg ,parse_mode =ParseMode .HTML )
    else :
        await message .reply (msg ,parse_mode =ParseMode .HTML )

async def levels_command(message: Message):
    """Show all levels with pagination"""
    user_id = message.from_user.id
    if message.chat.type == 'private':
        await show_levels_page_private(message, 1, user_id)
    else:
        await show_levels_page(message, 1, user_id)

async def show_levels_page_private(message: Message, page: int, user_id: int):
    """Show levels page for private chats (uses answer instead of reply)"""
    items_per_page = 5
    total_pages = (len(LEVELS) + items_per_page - 1) // items_per_page
    page = max(1, min(page, total_pages))

    start_idx = (page - 1) * items_per_page
    end_idx = min(start_idx + items_per_page, len(LEVELS))

    levels_text = "❇️ <b>Levels</b> <i>To Reach</i>\n\n"

    for i in range(start_idx, end_idx):
        level = LEVELS[i]
        levels_text += f"{level['name']} <b>${level['wager']:,.0f}</b>\n\n"
    keyboard = []
    if total_pages > 1:
        pagination_row = []
        if page > 1:
            pagination_row.append(InlineKeyboardButton(
                text="👈",
                callback_data=f"levels_page:{page-1}:{user_id}"
            ))
        if page < total_pages:
            pagination_row.append(InlineKeyboardButton(
                text="👉",
                callback_data=f"levels_page:{page+1}:{user_id}"
            ))
        if pagination_row:
            keyboard.append(pagination_row)

    if page > 1:
        keyboard.append([InlineKeyboardButton(
            text="🔙",
            callback_data=f"levels_page:1:{user_id}"
        )])

    reply_markup = InlineKeyboardMarkup(inline_keyboard=keyboard) if keyboard else None

    await message.answer(levels_text, parse_mode=ParseMode.HTML, reply_markup=reply_markup)

async def show_levels_page(message: Union[Message, types.Message], page: int, user_id: int = None, is_callback: bool = False):
    if user_id is None and hasattr(message, 'from_user'):
        user_id = message.from_user.id
    
    items_per_page = 5
    total_pages = (len(LEVELS) + items_per_page - 1) // items_per_page
    page = max(1, min(page, total_pages))

    start_idx = (page - 1) * items_per_page
    end_idx = min(start_idx + items_per_page, len(LEVELS))
    levels_text = "❇️ <b>Levels</b> <i>To Reach</i>\n\n"

    for i in range(start_idx, end_idx):
        level = LEVELS[i]
        levels_text += f"{level['name']} <b>${level['wager']:,.0f}</b>\n\n"
    keyboard = []
    if total_pages > 1:
        pagination_row = []
        if page > 1:
            pagination_row.append(InlineKeyboardButton(
                text="👈",
                callback_data=f"levels_page:{page-1}:{user_id}"
            ))
        if page < total_pages:
            pagination_row.append(InlineKeyboardButton(
                text="👉",
                callback_data=f"levels_page:{page+1}:{user_id}"
            ))
        if pagination_row:
            keyboard.append(pagination_row)

    if page > 1:
        keyboard.append([InlineKeyboardButton(
            text="🔙",
            callback_data=f"levels_page:1:{user_id}"
        )])

    reply_markup = InlineKeyboardMarkup(inline_keyboard=keyboard) if keyboard else None

    try:
        if is_callback:
            await message.edit_text(levels_text, parse_mode=ParseMode.HTML, reply_markup=reply_markup)
        else:
            await message.reply(levels_text, parse_mode=ParseMode.HTML, reply_markup=reply_markup)
    except TelegramBadRequest as e:
        if "message is not modified" in str(e):
            pass
        else:
            raise


async def levels_page_callback(callback: CallbackQuery):
    try:
        data_parts = callback.data.split(":")
        if len(data_parts) < 3:
            return
            
        page = int(data_parts[1])
        original_user_id = int(data_parts[2])
        if callback.from_user.id != original_user_id:
            return
            
        await show_levels_page(callback.message, page, original_user_id, is_callback=True)
        await callback.answer()
    except (ValueError, IndexError):
        await callback.answer("Invalid request", show_alert=True)

async def weekly_bonus_handler (message :Message ):
    user =await get_or_create_user (
    message .from_user .id ,
    message .from_user .username ,
    message .from_user .full_name 
    )


    if user ["weekly_bonus_claimed"]==1 :
        await message .reply ("🎈<b>You claimed it already.</b>")
        return 


    weekly_wagered =user ["weekly_wagered"]
    average_daily_wagered =weekly_wagered /14 
    estimated_bonus =round (average_daily_wagered *0.062 ,2 )


    try :

        chat_member =await bot .get_chat_member (message .chat .id ,message .from_user .id )
        current_full_name =chat_member .user .full_name or ""
        current_username =chat_member .user .username or ""
    except Exception as e :
        logging .error (f"Error getting fresh user info: {e}")
        current_full_name =message .from_user .full_name or ""
        current_username =message .from_user .username or ""


    current_full_name_lower =current_full_name .lower ()
    current_username_lower =current_username .lower ()

    has_boost =any (boost_text in current_full_name_lower or boost_text in current_username_lower 
    for boost_text in ["@wasted"])


    if has_boost :
        estimated_bonus =round (estimated_bonus *1.2 ,2 )


    if weekly_wagered >0.01 and estimated_bonus <0.01 :
        estimated_bonus =0.01 


    if estimated_bonus >=0.01 :
        keyboard =InlineKeyboardMarkup (
        inline_keyboard =[[
        InlineKeyboardButton (
        text ="💳 Redeem",
        callback_data =f"claim_weekly:{user['user_id']}"
        )
        ]]
        )
    else :
        keyboard =None 

    boost_status ="✅ Active"if has_boost else "🚫 Inactive"

    if message .chat .type =='private':
        await message .answer (
        f"🎁 <b>Weekly Bonus</b>\n\n"
        f"Get a <code>%</code> of the fees from your games! Get a bonus for the past week games every Friday! The <code>%</code> changes based on your level\n\n"
        f"Add @wasted to your name to get <b><code>+20%</code></b> more\n"
        f"Boost • {boost_status}\n\n"
        f"~<code>${estimated_bonus:,.2f}</code>",
        parse_mode ="HTML",
        reply_markup =keyboard 
        )
    else :
        await message .reply (
        f"🎁 <b>Weekly Bonus</b>\n\n"
        f"Get a <code>%</code> of the fees from your games! Get a bonus for the past week games every Friday! The <code>%</code> changes based on your level\n\n"
        f"Add @wasted to your name get <b>+<code>20%</code></b> more\n"
        f"Boost • {boost_status}\n\n"
        f"~<code>${estimated_bonus:,.2f}</code>",
        parse_mode ="HTML",
        reply_markup =keyboard 
        )

async def claim_weekly_callback (callback :CallbackQuery ):
    try :
        user_id =int (callback .data .split (":")[1 ])
        if callback .from_user .id !=user_id :
            return 


        today =datetime .now ().weekday ()
        if today !=4 :
            await callback .answer ("🏧 You will be able to claim the bonus on Friday!",show_alert =True )
            return 

        user =await get_user (user_id )
        if not user :
            await callback .answer ("💰 You got $5,000.00 added to your balance!",show_alert =True )
            return 


        if user ["weekly_bonus_claimed"]==1 :
            await callback .answer ("🔓",show_alert =True )
            return 


        try :
            chat_member =await bot .get_chat_member (callback .message .chat .id ,user_id )
            current_full_name =chat_member .user .full_name or ""
            current_username =chat_member .user .username or ""
        except Exception as e :
            logging .error (f"Error getting fresh user info: {e}")
            current_full_name =callback .from_user .full_name or ""
            current_username =callback .from_user .username or ""

        current_full_name_lower =current_full_name .lower ()
        current_username_lower =current_username .lower ()


        has_boost =any (boost_text in current_full_name_lower or boost_text in current_username_lower 
        for boost_text in ["@wasted"])


        weekly_wagered =user ["weekly_wagered"]
        average_daily_wagered =weekly_wagered /14 
        bonus =round (average_daily_wagered *0.062 ,2 )

        if has_boost :
            bonus =round (bonus *1.2 ,2 )


        if weekly_wagered >0.01 and bonus <0.01 :
            bonus =0.01 


        new_balance =user ["balance"]+bonus 
        await update_user (
        user ["user_id"],
        balance =new_balance ,
        weekly_bonus_claimed =1 
        )


        now_str =now_est ().isoformat ()
        async with aiosqlite .connect (DB_PATH )as db :
            await db .execute (
            """INSERT INTO balance_logs (user_id, log_date, amount, note)
                VALUES (?, ?, ?, ?)""",
            (user ["user_id"],now_str ,bonus ,"Weekly Bonus")
            )
            await db .commit ()

        await callback .message .edit_text (
        f"🎁 You redeemed the card\n\n<b>${bonus:,.2f}</b>",
        parse_mode ="HTML"
        )
        await callback .answer ()

    except Exception as e :
        logging .error (f"Error in claim_weekly_callback: {e}")
        await callback .answer ("Cannot claim right now",show_alert =True )
@retry (
retry =retry_if_exception_type (aiosqlite .OperationalError ),
stop =stop_after_attempt (3 ),
wait =wait_fixed (2 )
)
async def leaderboard_handler (message :Message ):

    await show_leaderboard (message ,"weekly",1 )

async def leaderboard_callback (callback :CallbackQuery ):
    data =callback .data .split (":")
    period =data [1 ]
    page =int (data [2 ])if len (data )>2 else 1 

    await show_leaderboard (callback .message ,period ,page ,is_callback =True )
    await callback .answer ()

async def show_leaderboard(
    message: Union[Message, types.Message],
    period: str,
    page: int,
    is_callback: bool = False
):
    items_per_page = 7
    offset = (page - 1) * items_per_page

    # Define period-specific parameters
    if period == "weekly":
        config = {
            "query": """
                SELECT user_id, username, full_name, weekly_wagered, total_wagered
                FROM users 
                WHERE user_id != 0 AND weekly_wagered > 10
                AND (full_name NOT LIKE '%Yungkrewstolen%' OR full_name IS NULL)
                ORDER BY weekly_wagered DESC
                LIMIT ? OFFSET ?
            """,
            "column": "weekly_wagered",
            "min_value": 10,
            "title": "👑<b> This Week's Top</b>",
            "button_text": "🌀 All Time",
            "callback_prefix": "leaderboard:alltime:1"
        }
    else:
        config = {
            "query": """
                SELECT user_id, username, full_name, total_wagered, total_wagered
                FROM users 
                WHERE user_id != 0 AND total_wagered > 25
                AND (full_name NOT LIKE '%Yungkrewstolen%' OR full_name IS NULL)
                ORDER BY total_wagered DESC
                LIMIT ? OFFSET ?
            """,
            "column": "total_wagered",
            "min_value": 25,
            "title": "🌀 <b>All Time</b>",
            "button_text": "👑 This Week's",
            "callback_prefix": "leaderboard:weekly:1"
        }

    est = pytz.timezone('US/Eastern')
    now = datetime.now(est)
    cache_key = f"leaderboard_{period}"

    # Initialize cache if needed
    if cache_key not in leaderboard_cache:
        leaderboard_cache[cache_key] = {
            "data": None,
            "total_count": 0,
            "last_fetch": None,
            "hash": None
        }
    
    cache = leaderboard_cache[cache_key]

    # Check if cache needs refresh
    refresh_cache = (
        cache["data"] is None or 
        now - cache["last_fetch"] > timedelta(minutes=7)
    )

    if refresh_cache:
        async with aiosqlite.connect(DB_PATH) as db:
            # Get total count with parameterized query
            count_query = """
                SELECT COUNT(*) FROM users 
                WHERE user_id != 0 AND ? > ?
                AND (full_name NOT LIKE '%Yungkrewstolen%' OR full_name IS NULL)
            """
            cursor = await db.execute(count_query, (config["column"], config["min_value"]))
            total_count = (await cursor.fetchone())[0]
            await cursor.close()

            # Get paginated data
            cursor = await db.execute(config["query"], (items_per_page, offset))
            rows = await cursor.fetchall()
            await cursor.close()

        # Update cache
        cache["data"] = rows
        cache["total_count"] = total_count
        cache["last_fetch"] = now
        cache["hash"] = hash(str(rows))
    else:
        rows = cache["data"]
        total_count = cache["total_count"]

    total_pages = max(1, (total_count + items_per_page - 1) // items_per_page)

    # Process and format leaderboard
    leaderboard = []
    for idx, row in enumerate(rows):
        if period == "weekly":
            uid, uname, fname, weekly_amount, total_amount = row
            display_amount = weekly_amount
        else:
            uid, uname, fname, total_amount, _ = row
            display_amount = total_amount

        name = fname if fname else " "

        # Clean up the name
        banned_keywords = ['jiggle', 'Jiggle', 'dices']
        for keyword in banned_keywords:
            name = re.sub(re.escape(keyword), '', name, flags=re.IGNORECASE)

        name = re.sub(r'@\w+', '', name)
        if '@' in name:
            name = name.split('@')[0]

        name = re.sub(r'#\w+', '', name)
        name = re.sub(r'\[.*?\]', '', name)
        name = re.sub(r'\(.*?\)', '', name)
        name = re.sub(r'\{.*?\}', '', name)
        name = re.sub(r'<.*?>', '', name)
        name = re.sub(r'[^\w\s]', '', name)
        name = re.sub(r'\s+', ' ', name).strip()

        if not name:
            name = " "

        rank = offset + idx + 1

        user_emoji = "🌩️"
        for level in reversed(LEVELS):
            if total_amount >= level["wager"]:
                user_emoji = level["name"].split()[0]
                break

        leaderboard.append(f"{rank}) {user_emoji} <a href='tg://user?id={uid}'>{name}</a> • ${display_amount:,.2f}")

    text = f"{config['title']}\n\n" + ("\n".join(leaderboard) if leaderboard else "")

    # Build keyboard
    keyboard = []
    if total_pages > 1:
        pagination_row = []
        if page > 1:
            pagination_row.append(InlineKeyboardButton(
                text="🔙",
                callback_data=f"leaderboard:{period}:{page-1}"
            ))
        if page < total_pages:
            pagination_row.append(InlineKeyboardButton(
                text="👉",
                callback_data=f"leaderboard:{period}:{page+1}"
            ))
        if pagination_row:
            keyboard.append(pagination_row)

    keyboard.append([InlineKeyboardButton(
        text=config["button_text"],
        callback_data=config["callback_prefix"]
    )])

    kb = InlineKeyboardMarkup(inline_keyboard=keyboard)

    # Generate hash for content comparison (FIXED)
    current_content_hash = hash(text + str(kb.model_dump()))
    
    # Send or edit message
    if is_callback:
        try:
            await message.edit_text(
                text, 
                parse_mode=ParseMode.HTML, 
                reply_markup=kb, 
                disable_web_page_preview=True
            )
        except TelegramBadRequest as e:
            if "message is not modified" not in str(e):
                raise
    else:
        await message.reply(
            text, 
            parse_mode=ParseMode.HTML, 
            reply_markup=kb, 
            disable_web_page_preview=True
        )

async def history_handler (message :Message ):
    user_id =message .from_user .id 
    user =await get_or_create_user (
    user_id ,
    message .from_user .username ,
    message .from_user .full_name 
    )


    is_callback =isinstance (message ,types .CallbackQuery )
    page =1 
    if is_callback :
        data =message .data .split (":")

        callback_user_id =int (data [1 ])if len (data )>1 else user_id 
        page =int (data [2 ])if len (data )>2 else 1 


        if callback_user_id !=user_id :
            return 
        message =message .message 

    items_per_page =5 
    offset =(page -1 )*items_per_page 


    now =datetime .now (pytz .utc )
    cache =history_cache .get (user_id )


    if cache and now -cache ["last_fetch"]<=timedelta (minutes =1 ):
        rows =cache ["data"]
    else :

        async with aiosqlite .connect (DB_PATH )as db :
            cursor =await db .execute ("SELECT COUNT(*) FROM matches WHERE user_id = ?",(user ["user_id"],))
            total =await cursor .fetchone ()
            await cursor .close ()

            if total [0 ]>11 :
                await db .execute ("""
                    DELETE FROM matches 
                    WHERE user_id = ? 
                    AND id NOT IN (
                        SELECT id FROM matches 
                        WHERE user_id = ? 
                        ORDER BY id DESC 
                        LIMIT 11
                    )
                """,(user ["user_id"],user ["user_id"]))
                await db .commit ()

            cursor =await db .execute ("""
                SELECT match_date, result, game_info
                FROM matches
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT 11
            """,(user ["user_id"],))
            rows =await cursor .fetchall ()
            await cursor .close ()


        history_cache [user_id ]={"data":rows ,"last_fetch":now }

    if not rows :
        if is_callback :
            await message .edit_text ("No plays yet")
            await message .answer ("No plays yet")
        else :
            await message .reply ("No plays yet")
        return 


    total_count =len (rows )
    total_pages =max (1 ,(total_count +items_per_page -1 )//items_per_page )
    page_rows =rows [offset :offset +items_per_page ]


    txt ="<b>📆 Plays</b>\n\n"
    eastern =pytz .timezone ('US/Eastern')

    def format_bet_amount (text ):
        """Add commas to bet amounts in the game info text"""
        import re 


        pattern =r'(\$?)(\d+)(?=\s*(?:dollars|USD|coins|credits|points|¢|€|£|¥)?\b)'

        def add_commas (match ):
            currency_symbol =match .group (1 )
            number =match .group (2 )

            if len (number )>3 :
                formatted_number ="{:,}".format (int (number ))
                return f"{currency_symbol}{formatted_number}"
            return match .group (0 )

        return re .sub (pattern ,add_commas ,text )

    for (match_date ,result ,game_info )in page_rows :
        dt =datetime .fromisoformat (match_date ).astimezone (eastern )
        ds =dt .strftime ("%#I:%M")if hasattr (dt ,'strftime')else dt .strftime ("%b %-d %-I:%M %p")
        em ="✅"if result =="win"else "🚫"if result =="lose"else "🤝"


        formatted_game_info =format_bet_amount (game_info )

        txt +=f"{ds} {em} {formatted_game_info}\n"


    keyboard =[]
    if total_pages >1 :
        pagination_row =[]
        if page >1 :
            pagination_row .append (InlineKeyboardButton (
            text ="🔙",
            callback_data =f"history:{user_id}:{page-1}"
            ))
        if page <total_pages :
            pagination_row .append (InlineKeyboardButton (
            text ="👉",
            callback_data =f"history:{user_id}:{page+1}"
            ))
        if pagination_row :
            keyboard .append (pagination_row )

    kb =InlineKeyboardMarkup (inline_keyboard =keyboard )


    if is_callback :
        await message .edit_text (txt ,parse_mode =ParseMode .HTML ,reply_markup =kb )
    else :
        await message .reply (txt ,parse_mode =ParseMode .HTML ,reply_markup =kb )

history_cache ={}
@retry (
retry =retry_if_exception_type (aiosqlite .OperationalError ),
stop =stop_after_attempt (3 ),
wait =wait_fixed (2 )
)
async def housebal_handler (message :Message ):
    house =await get_user (HOUSE_USER_ID )
    formatted_balance =f"{int(house['balance']):,}"
    formatted_min_bet =f"{MIN_BET:,}"
    formatted_max_bet =f"{MAX_BET:,}"

    await message .reply (
    f"🏦 Casino balance • <b>${formatted_balance}</b>\n"
    f"📊 Max bet • <b>${formatted_max_bet}</b>",
    parse_mode =ParseMode .HTML 
    )

async def parse_bet (message :Message ,user :dict )->float :
    args =message .text .split ()
    if len (args )<2 :
        return 0 
    try :
        bet =float (args [1 ])
        if bet <MIN_BET or bet >MAX_BET :
            return 0 
        if bet >user ["balance"]:
            return 0 
        return bet 
    except ValueError :
        return 0 

@retry (
retry =retry_if_exception_type ((aiosqlite .OperationalError ,asyncio.TimeoutError )),
stop =stop_after_attempt (3 ),
wait =wait_exponential (multiplier =1 ,min =1 ,max =5 )
)
@tip_cooldown
async def tip_handler(message: Message, command: CommandObject):
    if not message.reply_to_message:
        await message.reply(
            "💸 <b>Tip</b>\n\nTo tip someone, reply to their message and say /tip &lt;amount in USD&gt;\n\nExample\n/tip 10.72 • to tip $10.72\n/tip half • to tip half of your balance\n/tip all • to tip all your balance",
            parse_mode="HTML"
        )
        return
    user_id = message.from_user.id
    if await is_spamming(user_id, "tip_command", 7.0):
        return
    
    tipper = await get_or_create_user(
        message.from_user.id,
        message.from_user.username,
        message.from_user.full_name
    )
    
    if tipper.get("blocked") == 1:
        return
    
    tippee_id = message.reply_to_message.from_user.id
    tippee = await get_or_create_user(
        tippee_id,
        message.reply_to_message.from_user.username,
        message.reply_to_message.from_user.full_name
    )
    
    if tippee["user_id"] == HOUSE_USER_ID:
        return
    
    if not command.args:
        await message.reply(
            "💸 <b>Tip</b>\n\nTo tip someone, reply to their message and say /tip &lt;amount in USD&gt;\n\nExample\n/tip 10.72 • to tip $10.72\n/tip half • to tip half of your balance\n/tip all • to tip all your balance",
            parse_mode="HTML"
        )
        return
    
    try:
        arg_lower = command.args.lower().strip()
        if arg_lower == "all":
            amt = tipper["balance"]
        elif arg_lower == "half":
            amt = tipper["balance"] / 2
        else:
            amt = float(command.args)
        
        if amt <= 0:
            await message.reply("<b>Tip amount must be greater than 0</b>", parse_mode="HTML")
            return
        if amt > tipper["balance"]:
            await message.reply("<b>Insufficient balance to tip this amount</b>", parse_mode="HTML")
            return
            
    except ValueError:
        await message.reply("<b>Usage: /tip [amount/half/all]</b>", parse_mode="HTML")
        return
    
    if tippee["user_id"] == tipper["user_id"]:
        await message.reply("<b>You cannot tip yourself!</b>", parse_mode="HTML")
        return

    # Deduct from sender's balance immediately
    await update_user(tipper["user_id"], balance=tipper["balance"] - amt)
    await log_transaction(user_id=tipper["user_id"], amount=-amt, note=f"Tip pending to {tippee_id}")

    tip_id = f"tip_{tipper['user_id']}_{int(time.time())}_{random.randint(1000, 9999)}"
    bet_details_cache[tip_id] = {
        "tipper_id": tipper["user_id"],
        "tippee_id": tippee["user_id"],
        "amount": amt,
        "tippee_name": display_name(tippee),
        "timestamp": time.time(),
        "expires_at": time.time() + TIP_CACHE_EXPIRY
    }
    builder = InlineKeyboardBuilder()
    builder.row(
        InlineKeyboardButton(text="✅ Yes", callback_data=f"tip_confirm:{tip_id}"),
        InlineKeyboardButton(text="❎ No", callback_data=f"tip_cancel:{tip_id}")
    )

    await message.reply(
        f"💸 Are you <b>sure</b> you want to tip <b>${amt:,.2f}</b> to {display_name(tippee)}<b>?</b>",
        parse_mode="HTML",
        reply_markup=builder.as_markup()
    )

async def cleanup_tip_cache():
    """Clean up expired tip requests regularly"""
    while True:
        try:
            await asyncio.sleep(300)
            current_time = time.time()
            expired_tips = []

            for tip_id, details in list(bet_details_cache.items()):
                # Add explicit type check
                if (tip_id.startswith('tip_') and 
                    isinstance(details, dict) and 
                    "expires_at" in details and  # Additional safety check
                    current_time > details.get("expires_at", 0)):
                    expired_tips.append(tip_id)

            for tip_id in expired_tips:
                bet_details_cache.pop(tip_id, None)

            if expired_tips:
                logging.info(f"Cleaned up {len(expired_tips)} expired tip requests")

        except Exception as e:
            logging.error(f"Error in tip cache cleanup: {e}")
            await asyncio.sleep(60)

async def handle_button_spam (callback :CallbackQuery ):
    return True 
@retry (
retry =retry_if_exception_type ((aiosqlite .OperationalError ,asyncio.TimeoutError )),
stop =stop_after_attempt (3 ),
wait =wait_exponential (multiplier =1 ,min =1 ,max =3 )
)
@tip_cooldown
async def tip_confirm_callback(callback: CallbackQuery):
    try:
        tip_id = callback.data.split(":")[1]
        tip_details = bet_details_cache.get(tip_id)
        
        if not tip_details:
            await callback.answer("expire", show_alert=True)
            return
        
        if time.time() > tip_details["expires_at"]:
            bet_details_cache.pop(tip_id, None)
            await callback.answer("expire", show_alert=True)
            return

        tipper_id = tip_details["tipper_id"]
        tippee_id = tip_details["tippee_id"]
        amt = tip_details["amount"]

        if callback.from_user.id != tipper_id:
            await callback.answer("Not your button", show_alert=True)
            return

        tippee = await get_user(tippee_id)
        await update_user(tippee_id, balance=tippee["balance"] + amt)
        await log_transaction(user_id=tippee_id, amount=amt, note=f"Tip received from {tipper_id}")
        
        bet_details_cache.pop(tip_id, None)

        await callback.message.edit_text(
            f"💸 {tip_details['tippee_name']} receives <b>${format_number(amt)}</b>!",
            parse_mode="HTML"
        )
        
        try:
            await safe_send_message(
                tippee_id,
                f"💸 <b>You received a tip</b>",
                f"💸 <b>You received <i>${format_number(amt)}</i> from {display_name(await get_user(tipper_id))}</b>"
            )
        except Exception as e:
            logging.error(f"Could not notify tip recipient {tippee_id}: {e}")
        
        await callback.answer()
        
        # Notify the recipient
        try:
            await safe_send_message(
                tippee_id,
                f"💸 <b>You received a tip</b>",
                parse_mode="HTML"
            )
        except Exception as e:
            logging.error(f"Could not notify tip recipient {tippee_id}: {e}")

        await callback.answer("w mans")

    except Exception as e:
        logging.error(f"Error in tip_confirm_callback: {e}")
        await callback.answer("Error processing tip", show_alert=True)
button_click_timestamps ={}
async def is_spamming (user_id :int ,button_key :str ,cooldown :float =1.0 )->bool :
    async with aiosqlite .connect (DB_PATH )as db :
        cursor =await db .execute (
        "SELECT last_click FROM button_cooldowns WHERE user_id = ? AND button_key = ?",
        (user_id ,button_key )
        )
        row =await cursor .fetchone ()

        if row and time .time ()-row [0 ]<cooldown :
            return True 

        await db .execute (
        "INSERT OR REPLACE INTO button_cooldowns (user_id, button_key, last_click) VALUES (?, ?, ?)",
        (user_id ,button_key ,time .time ())
        )
        await db .commit ()
        return False 
@tip_cooldown 
async def tip_cancel_callback(callback: CallbackQuery):
    try:
        tip_id = callback.data.split(":")[1]
        tip_details = bet_details_cache.get(tip_id)
        
        if not tip_details:
            await callback.answer("k", show_alert=True)
            return

        if callback.from_user.id != tip_details["tipper_id"]:
            await callback.answer("Not your button", show_alert=True)
            return

        tipper_id = tip_details["tipper_id"]
        amt = tip_details["amount"]
        
        tipper = await get_user(tipper_id)
        await update_user(tipper_id, balance=tipper["balance"] + amt)
        await log_transaction(user_id=tipper_id, amount=amt, note=f"Tip cancelled - refunded")
        
        bet_details_cache.pop(tip_id, None)
        
        await callback.message.delete()
        await callback.answer("Tip cancelled")

    except Exception as e:
        logging.error(f"Error in tip_cancel_callback: {e}")
        await callback.answer("bru", show_alert=True)

async def cleanup_tip_cooldowns ():
    """Clean up expired tip cooldown entries"""
    while True :
        try :
            await asyncio.sleep (3600 )
            current_time =time .time ()
            expired_users =[
            user_id for user_id ,timestamp in tip_cooldowns .items ()
            if current_time -timestamp >3600 
            ]
            for user_id in expired_users :
                tip_cooldowns .pop (user_id ,None )
        except Exception as e :
            logging .error (f"Error cleaning tip cooldowns: {e}")

async def dice_command_handler (message :Message ,command :CommandObject ):
    await create_emoji_game (message ,command ,"🎲")

async def bowl_command_handler (message :Message ,command :CommandObject ):
    await create_emoji_game (message ,command ,"🎳")

async def darts_command_handler (message :Message ,command :CommandObject ):
    await create_emoji_game (message ,command ,"🎯")

async def soccer_command_handler (message :Message ,command :CommandObject ):
    await create_emoji_game (message ,command ,"⚽")

async def basketball_command_handler (message :Message ,command :CommandObject ):
    await create_emoji_game (message ,command ,"🏀")
async def create_emoji_game (message :Message ,command :CommandObject ,emoji :str ):
    if message .chat .type =='private':
        await reply_with_retry(message, "🎲 <b>Play with yourself</b>\n\nIf you want to play with yourself or anyone else join group")
        return 

    async with game_lock :
        chat_id =message .chat .id 
        user_id =message .from_user .id 
        user =await get_or_create_user (user_id ,message .from_user .username ,message .from_user .full_name )


        args =command .args .split ()if command .args else []
        if len (args )<1 :
            await reply_with_retry(message, "🎲 <b>Play with yourself</b>\n\nInclude your bet in your message")
            return 

        bet_str =args [0 ].lower ()


        if bet_str =="all":
            bet =user ["balance"]
        elif bet_str =="half":
            bet =user ["balance"]/2 
        else :
            try :
                bet =float (bet_str )
            except ValueError :
                await reply_with_retry(message, "either number, all, or half")
                return 


        if bet <=0 :
            await reply_with_retry(message, "Check your bet")
            return 
        if bet <MIN_BET :
            await reply_with_retry(message, f"Minimum bet is <b>${MIN_BET:,.2f}</b>")
            return 
        if bet >MAX_BET :
            await reply_with_retry(message, f"Maximum bet is <b>${MAX_BET:,.2f}</b>")
            return 
        if user ["balance"]<bet :
            await reply_with_retry(message, f"Insufficient balance! You have <b>${user['balance']:,.2f}</b>")
            return 


        active_game =await get_active_game_for_chat (chat_id )
        if active_game :
            await reply_with_retry(message, "Someone is currently playing a game. Please wait for them to finish!")
            return 


        new_balance =user ["balance"]-bet 
        new_total_wagered =user ["total_wagered"]+bet 
        new_weekly_wagered =user ["weekly_wagered"]+bet 
        await update_user (
        user_id ,
        balance =new_balance ,
        total_wagered =new_total_wagered ,
        weekly_wagered =new_weekly_wagered ,
        games_played =user ["games_played"]+1 
        )


        await create_game_record (
        emoji =emoji ,
        creator_id =user_id ,
        bet_amount =bet ,
        chat_id =chat_id 
        )


        async with aiosqlite .connect (DB_PATH )as db :
            cursor =await db .execute (
            "SELECT id FROM games WHERE chat_id = ? AND creator_id = ? AND status = 'waiting' ORDER BY id DESC LIMIT 1",
            (chat_id ,user_id )
            )
            row =await cursor .fetchone ()
            await cursor .close ()
            if not row :
                await update_user (
                user_id ,
                balance =user ["balance"],
                total_wagered =user ["total_wagered"],
                weekly_wagered =user ["weekly_wagered"],
                games_played =user ["games_played"]
                )
                return 
            game_id =row [0 ]


        builder =InlineKeyboardBuilder ()


        builder .row (
        InlineKeyboardButton (text ="💤 Normal",callback_data =f"mode:normal:{bet}:{emoji}:{game_id}")
        )
        builder .row (
        InlineKeyboardButton (text ="🎭 Crazy",callback_data =f"mode:crazy:{bet}:{emoji}:{game_id}")
        )
        builder .row (
        InlineKeyboardButton (text ="♻️ Triple",callback_data =f"mode:triple:{bet}:{emoji}:{game_id}")
        )


        builder .row (
        InlineKeyboardButton (text ="🔙",callback_data =f"cancel_game:{game_id}")
        )


        builder .adjust (1 ,1 ,1 ,1 )

        nm ={"🎲":"Dice","🎳":"Bowling","🎯":"Darts","⚽":"Soccer","🏀":"Basketball"}
        gname =nm .get (emoji ,"Dice")


        await reply_with_retry(message, 
        f"{emoji} "
        "What's the game mode?",
        parse_mode =ParseMode .HTML ,
        reply_markup =builder .as_markup ()
        )
async def game_mode_callback (callback :CallbackQuery ):
    parts =callback .data .split (":")
    if len (parts )<5 :
        await callback .answer ("no",show_alert =True )
        return 

    mode_str =parts [1 ]
    bet_str =parts [2 ]
    emoji =parts [3 ]
    game_id_str =parts [4 ]

    try :
        bet =float (bet_str )
        game_id =int (game_id_str )
    except ValueError :
        await callback .answer ("no",show_alert =True )
        return 

    game =await get_game_by_id (game_id )
    if not game :
        return 

    user_id =callback .from_user .id 
    if user_id !=game ["creator_id"]:
        await callback .answer ("Not you",show_alert =True )
        return 

    if game ["status"]!="waiting":
        return 

    await update_game (game_id ,game_mode =mode_str )

    kb =InlineKeyboardMarkup (inline_keyboard =[
    [
    InlineKeyboardButton (text ="1️⃣",callback_data =f"choose_mode_1:{game_id}"),
    InlineKeyboardButton (text ="2️⃣",callback_data =f"choose_mode_2:{game_id}"),
    InlineKeyboardButton (text ="3️⃣",callback_data =f"choose_mode_3:{game_id}")
    ],
    [InlineKeyboardButton (text ="🔙",callback_data =f"cancel_game:{game_id}")]
    ])
    nm ={"🎲":"Dice","🎳":"Bowling","🎯":"Darts","⚽":"Soccer","🏀":"Basketball"}
    gname =nm .get (emoji ,"Dice")
    await callback .message .edit_text (
    f"{emoji}<b>{mode_str.capitalize()}</b>\n\n"
    "Choose the number of rounds to win",
    parse_mode =ParseMode .HTML ,
    reply_markup =kb 
    )
    await callback .answer ()
async def generic_game_callback_handler (callback :CallbackQuery ):
    data =callback .data 
    if data .startswith ("choose_mode_"):
        parts =data .split (":")
        if len (parts )<2 :
            await callback .answer ("data",show_alert =True )
            return 
        mode_part =parts [0 ]
        game_id_str =parts [1 ]
        try :
            game_id =int (game_id_str )
        except ValueError :
            await callback .answer ("game",show_alert =True )
            return 

        game =await get_game_by_id (game_id )
        if not game :
            await callback .answer ("found",show_alert =True )
            return 

        if callback .from_user .id !=game ["creator_id"]:
            await callback .answer ("You can't",show_alert =True )
            return 

        if game ["status"]!="waiting":
            return 

        chosen_mode =int (mode_part .split ("_")[-1 ])
        await update_game (game_id ,mode =chosen_mode )


        second_kb =InlineKeyboardMarkup (inline_keyboard =[
        [
        InlineKeyboardButton (text ="🤖 Bot",callback_data =f"play_bot:{game_id}"),
        InlineKeyboardButton (text ="✨ Accept",callback_data =f"accept_game:{game_id}")
        ],
        [InlineKeyboardButton (text ="🔙",callback_data =f"cancel_game:{game_id}")]
        ])
        nm ={"🎲":"Dice","🎳":"Bowling","🎯":"Darts","⚽":"Soccer","🏀":"Basketball"}
        gname =nm .get (game ["game_emoji"],"Dice")

        txt =(
        f"<b>{game['game_mode'].capitalize()}</b> First to <b>{chosen_mode}</b>\n"
        f"Bet <b>${game['bet_amount']:,.2f}</b> → <b>${game['bet_amount'] * 1.92:,.2f}</b>\n\n"
        "<i>Play with the</i> <b>bot</b> <i>or a</i> <b>friend</b>"
        )
        current_text =callback .message .text or callback .message .caption or ""
        current_markup =callback .message .reply_markup 


        text_changed =current_text !=txt 
        markup_changed =str (current_markup )!=str (second_kb )if current_markup else second_kb is not None 

        if text_changed or markup_changed :

            await safe_edit_message (callback .message ,txt ,reply_markup =second_kb )
        else :
            await callback .answer ()

        await callback .answer ()

    elif data .startswith ("cancel_game:"):
        game_id_str =data .split (":")[1 ]
        try :
            game_id =int (game_id_str )
        except ValueError :
            await callback .answer ("wrong",show_alert =True )
            return 
        game =await get_game_by_id (game_id )
        if not game :
            await callback .answer ("not found",show_alert =True )
            return 
        if callback .from_user .id !=game ["creator_id"]:
            await callback.answer("Not your game", show_alert=True)
            return 
        
        if game ["status"] != "waiting":
            await callback.answer("Game already finished", show_alert=True)
            return
            
        user =await get_user (game ["creator_id"])

        await update_user (
        user ["user_id"],
        balance =user ["balance"]+game ["bet_amount"],
        total_wagered =user ["total_wagered"]-game ["bet_amount"],
        weekly_wagered =user ["weekly_wagered"]-game ["bet_amount"],
        games_played =user ["games_played"]-1 
        )
        await finish_game (game_id ,"canceled")


        try :
            await callback .message .delete ()
        except Exception :

            pass 

        await callback .answer ()

    elif data .startswith ("play_bot:"):
        game_id_str =data .split (":")[1 ]
        try :
            game_id =int (game_id_str )
        except ValueError :
            await callback .answer ("wrong",show_alert =True )
            return 
        game =await get_game_by_id (game_id )
        if not game :
            await callback .answer ("not found",show_alert =True )
            return 
        if callback .from_user .id !=game ["creator_id"]:
            return 
        if game ["status"]!="waiting":
            await callback .answer ("error",show_alert =True )
            return 
        if game ["mode"]==0 :
            await callback .answer ("Pick the points lol",show_alert =True )
            return 

        c_user =await get_user (game ["creator_id"])
        bet =game ["bet_amount"]
        if c_user ["balance"]<0 :
            return 

        await update_game (game_id ,is_vs_bot =1 ,status ="ongoing")
        current_round_rolls [game_id ]={}

        nm ={"🎲":"Dice","🎳":"Bowling","🎯":"Darts","⚽":"Soccer","🏀":"Basketball"}
        gname =nm .get (game ["game_emoji"],"Dice")
        if game ['game_mode'].lower ()=="triple":
            new_start_instruction =f"<b>To start, send the {game['game_emoji']} emoji 3x</b>"
        else :
            new_start_instruction =f"<b>To start, send the {game['game_emoji']} emoji</b>"

        new_txt =(
        f"<b>{game['game_emoji']} Match Accepted!</b>\n\n"
        f"<b>{game['game_mode'].capitalize()}</b> First to <b>{game['mode']}</b>\n\n"
        f"{new_start_instruction}"
        )


        await safe_edit_message (callback .message ,new_txt ,parse_mode ="HTML")
        await callback .answer ()

    elif data .startswith ("accept_game:"):
        game_id_str =data .split (":")[1 ]
        try :
            game_id =int (game_id_str )
        except ValueError :
            await callback .answer ("idk",show_alert =True )
            return 
        game =await get_game_by_id (game_id )
        if not game :
            return 
        user_id =callback .from_user .id 
        if user_id ==game ["creator_id"]:
            return 
        if game ["status"]!="waiting":
            await callback .answer ("eror",show_alert =True )
            return 
        if game ["mode"]==0 :
            await callback .answer ("eror",show_alert =True )
            return 

        a_user =await get_user (user_id )
        c_user =await get_user (game ["creator_id"])
        bet =game ["bet_amount"]
        if a_user ["balance"]<bet :
            return 


        new_a =a_user ["balance"]-bet 
        new_a_total =a_user ["total_wagered"]+bet 
        new_a_weekly =a_user ["weekly_wagered"]+bet 
        await update_user (a_user ["user_id"],
        balance =new_a ,
        games_played =a_user ["games_played"]+1 ,
        total_wagered =new_a_total ,
        weekly_wagered =new_a_weekly 
        )

        await update_game (game_id ,is_vs_bot =0 ,acceptor_id =a_user ["user_id"],status ="ongoing")
        current_round_rolls [game_id ]={}
        await schedule_turn_timeout (game_id ,c_user ["user_id"],callback .message )

        nm ={"🎲":"Dice","🎳":"Bowling","🎯":"Darts","⚽":"Soccer","🏀":"Basketball"}
        gname =nm .get (game ["game_emoji"],"Dice")
        if game ['game_mode'].lower ()=="triple":
            start_instruction =f"<b><a href='tg://user?id={c_user['user_id']}'>{display_name(c_user)}</a></b>, send {game['game_emoji']} 3x"
        else :
            start_instruction =f"<b><a href='tg://user?id={c_user['user_id']}'>{display_name(c_user)}</a></b>, send {game['game_emoji']}"

        txt =(
        f"<b>{game['game_emoji']} Match Accepted!</b>\n\n"
        f"<a href='tg://user?id={c_user['user_id']}'>{display_name(c_user)}</a> 🆚 "
        f"<a href='tg://user?id={a_user['user_id']}'>{display_name(a_user)}</a>\n"
        f"<b>{game['game_mode'].capitalize()}</b> First to <b>{game['mode']}</b>\n\n"
        f"{start_instruction}"
        )


        await safe_edit_message (callback .message ,txt ,parse_mode ="HTML")
        try :

            message_id =callback .message .message_id 

            chat_id =callback .message .chat .id 
            message_link =f"https://t.me/c/{str(chat_id).replace('-100', '')}/{message_id}"

            await safe_send_message (
            c_user ["user_id"],
            f"Your match was <a href='{message_link}'>accepted</a>!",
            parse_mode ="HTML"
            )
        except Exception as e :
            logging .warning (f"Could not notify creator {c_user['user_id']} about accepted match: {e}")

        await callback .answer ()
async def safe_edit_message (message ,text ,reply_markup =None ,parse_mode ="HTML"):
    """Safely edit a message with retry logic for rate limits"""
    try :
        await message .edit_text (text ,reply_markup =reply_markup ,parse_mode =parse_mode )
        return True 
    except TelegramRetryAfter as e :
        logging .warning (f"Rate limited, retrying in {e.retry_after} seconds")
        await asyncio.sleep (e .retry_after )

        try :
            await message .edit_text (text ,reply_markup =reply_markup ,parse_mode =parse_mode )
            return True 
        except Exception :
            return False 
    except TelegramBadRequest as e :
        if "message is not modified"in str (e ):

            return True 
        logging .error (f"Failed to edit message: {e}")
        return False 
    except Exception as e :
        logging .error (f"Failed to edit message: {e}")
        return False 

async def handle_triple_roll_game_end (game_id ,new_c_pts ,new_a_pts ,needed ,message ,user_id ):
    """Handle triple roll game ending with proper cleanup"""

    game =await get_game_by_id (game_id )
    if not game :
        return 


    await update_game (game_id ,creator_points =new_c_pts ,acceptor_points =new_a_pts ,current_turn =str (game ["creator_id"]))


    if game_id in triple_rolls :
        triple_rolls .pop (game_id ,None )
    if game_id in current_round_rolls :
        current_round_rolls .pop (game_id ,None )


    task_key =(game_id ,user_id )
    if task_key in triple_roll_tasks :
        triple_roll_tasks [task_key ].cancel ()
        del triple_roll_tasks [task_key ]

    await asyncio.sleep (1.25 )
    winner ="creator"if new_c_pts >=needed else "acceptor"

    try :
        await finalize_winner (game_id ,winner ,message )
    except Exception as e :
        logging .error (f"Error finalizing triple game {game_id}: {e}")

        await finish_game (game_id ,"finished")
        if game_id in triple_rolls :
            triple_rolls .pop (game_id ,None )
        if game_id in current_round_rolls :
            current_round_rolls .pop (game_id ,None )

async def dice_handler (message :Message ):
    try :
        if not message .dice or message .forward_from or message .forward_from_chat :
            return 

        game =await get_active_game_for_chat (message .chat .id )

        if not game or game ["status"]!="ongoing":
            return 

        user_id =message .from_user .id 
        game_id =game ["id"]
        game_mode =game ["game_mode"]

        is_creator =user_id ==game ["creator_id"]
        is_acceptor =not game ["is_vs_bot"]and user_id ==game ["acceptor_id"]

        if not (is_creator or is_acceptor ):
            return 


        if message .dice .emoji !=game ["game_emoji"]:
            await message .reply (f"⛔️ Please use {game ['game_emoji']} for this game!")
            return 


        if not game ["is_vs_bot"]:
            current_turn =game .get ("current_turn",str (game ["creator_id"]))
            if str (user_id )!=current_turn :
                await message .reply ("⛔️ It's not your turn! Wait for your opponent to roll.")
                return 
        else :
            if user_id !=game ["creator_id"]:
                await message .reply ("⛔️ It's not your turn! Wait for the bot to roll.")
                return


        current_game_state =await get_game_by_id (game_id )
        if not current_game_state or current_game_state ["status"]!="ongoing":
            await message .reply ("⛔️ Game has ended. Start a new game!")
            return 


        if game_id not in current_round_rolls :
            current_round_rolls [game_id ]={}


        if game_mode !="triple":

            if user_id in current_round_rolls [game_id ]:
                await message .reply ("⛔️ You already rolled this round! Wait for the next round.")
                return 

            current_round_rolls [game_id ][user_id ]=True 

        else :

            if game_id not in triple_rolls :
                triple_rolls [game_id ]={}
            if user_id not in triple_rolls [game_id ]:
                triple_rolls [game_id ][user_id ]=[]

            if len (triple_rolls [game_id ][user_id ])>=TRIPLE_ROLL_LIMIT :

                try :
                    await message .delete ()
                except :
                    pass 
                return 


        cancel_turn_timeout (game ["id"],user_id )
        roll_val =message .dice .value 
        c_id =game ["creator_id"]
        a_id =game ["acceptor_id"]
        c_pts =game ["creator_points"]
        a_pts =game ["acceptor_points"]
        needed =game ["mode"]


        current_game_state =await get_game_by_id (game_id )
        if not current_game_state or current_game_state ["status"]!="ongoing":
            try :
                await message .delete ()
            except :
                pass 
            return 

        if game_mode =="triple":
            async def send_triple_roll_reminder (msg :Message ,gid :int ,uid :int ):
                try :
                    await asyncio.sleep (TURN_TIMEOUT )
                    current_game_check =await get_game_by_id (gid )
                    if not current_game_check or current_game_check ["status"]!="ongoing":
                        return 
                    if gid in triple_rolls and uid in triple_rolls [gid ]and len (triple_rolls [gid ][uid ])<3 :
                        g2 =await get_game_by_id (gid )
                        if not g2 or g2 ["status"]!="ongoing":
                            return 


                        if gid in triple_rolls :
                            triple_rolls .pop (gid ,None )
                        if gid in current_round_rolls :
                            current_round_rolls .pop (gid ,None )


                        task_key =(gid ,uid )
                        if task_key in triple_roll_tasks :
                            triple_roll_tasks [task_key ].cancel ()
                            del triple_roll_tasks [task_key ]

                        if g2 ["is_vs_bot"]:
                            new_score =g2 ["acceptor_points"]+1 
                            await update_game (gid ,acceptor_points =new_score )
                            if new_score >=g2 ["mode"]:
                                await asyncio.sleep (1.22 )
                                await finalize_winner (gid ,"acceptor",msg )
                        else :
                            next_turn =g2 ["acceptor_id"]if uid ==g2 ["creator_id"]else g2 ["creator_id"]
                            if uid ==g2 ["creator_id"]:
                                new_score =g2 ["acceptor_points"]+1 
                                await update_game (gid ,acceptor_points =new_score ,current_turn =str (next_turn ))
                                if new_score >=g2 ["mode"]:
                                    await asyncio.sleep (1.22 )
                                    await finalize_winner (gid ,"acceptor",msg )
                            else :
                                new_score =g2 ["creator_points"]+1 
                                await update_game (gid ,creator_points =new_score ,current_turn =str (next_turn ))
                                if new_score >=g2 ["mode"]:
                                    await asyncio.sleep (1.22 )
                                    await finalize_winner (gid ,"creator",msg )
                except asyncio.CancelledError :
                    return 


            triple_rolls [game_id ][user_id ].append (roll_val )
            logging .info (f"User {user_id} added roll {roll_val}, roll count: {len(triple_rolls[game_id][user_id])}")

            if len (triple_rolls [game_id ][user_id ])<3 :
                if len (triple_rolls [game_id ][user_id ])==1 :
                    triple_roll_tasks [(game_id ,user_id )]=asyncio.create_task (
                    send_triple_roll_reminder (message ,game_id ,user_id )
                    )
                return 


            task_key =(game_id ,user_id )
            if task_key in triple_roll_tasks :
                triple_roll_tasks [task_key ].cancel ()
                del triple_roll_tasks [task_key ]


            current_game_state =await get_game_by_id (game_id )
            if not current_game_state or current_game_state ["status"]!="ongoing":
                triple_rolls .pop (game_id ,None )
                current_round_rolls .pop (game_id ,None )
                return 


            if not game ["is_vs_bot"]:
                next_turn =str (a_id )if user_id ==c_id else str (c_id )
                await update_game (game_id ,current_turn =next_turn )
                if user_id ==c_id :

                    a_disp =display_name (await get_user (a_id ))
                    await asyncio.sleep (0.44 )

                    current_game_state =await get_game_by_id (game_id )
                    if current_game_state and current_game_state ["status"]=="ongoing":
                        await message .answer (f'<b><a href="tg://user?id={a_id}">{a_disp}</a></b>, your turn to send <b>triple</b> {game["game_emoji"]}!')
                        await schedule_turn_timeout (game_id ,a_id ,message )
                    return 


            if game ["is_vs_bot"]:
                user_sum =sum (triple_rolls [game_id ][user_id ])
                if game ["game_emoji"]in ("⚽","🏀"):
                    allowed ={3 ,4 ,5 }if game ["game_emoji"]=="⚽"else {4 ,5 }
                    if game_mode =="crazy":
                        user_sum =sum (0 if r in allowed else 1 for r in triple_rolls [game_id ][user_id ])
                    else :
                        user_sum =sum (1 if r in allowed else 0 for r in triple_rolls [game_id ][user_id ])


                current_game_state =await get_game_by_id (game_id )
                if not current_game_state or current_game_state ["status"]!="ongoing":
                    triple_rolls .pop (game_id ,None )
                    current_round_rolls .pop (game_id ,None )
                    return 
                await asyncio.sleep (1.2 )

                await message .reply ("<b>Bot</b>, your turn!")

                try :
                    bot_msg1 =await send_dice_with_retry (message .chat .id ,game ["game_emoji"], reply_to_message_id=message.message_id)
                    await asyncio.sleep (0.5 if game ["game_emoji"]=="⚽"else 1.5 )
                    bot_msg2 =await send_dice_with_retry (message .chat .id ,game ["game_emoji"], reply_to_message_id=message.message_id)
                    await asyncio.sleep (0.5 if game ["game_emoji"]=="⚽"else 1.5 )
                    bot_msg3 =await send_dice_with_retry (message .chat .id ,game ["game_emoji"], reply_to_message_id=message.message_id)
                except Exception as e :
                    logging .error (f"Failed to send triple dice after retries: {e}")
                    await message .reply ("❌ Bot encountered an error during triple roll. Please try again.")
                    triple_rolls .pop (game_id ,None )
                    current_round_rolls .pop (game_id ,None )
                    return 
                await asyncio.sleep (2.1 )
                b1 ,b2 ,b3 =bot_msg1 .dice .value ,bot_msg2 .dice .value ,bot_msg3 .dice .value 
                bot_sum =b1 +b2 +b3 
                if game ["game_emoji"]in ("⚽","🏀"):
                    allowed ={3 ,4 ,5 }if game ["game_emoji"]=="⚽"else {4 ,5 }
                    if game_mode =="crazy":
                        bot_sum =sum (0 if r in allowed else 1 for r in [b1 ,b2 ,b3 ])
                    else :
                        bot_sum =sum (1 if r in allowed else 0 for r in [b1 ,b2 ,b3 ])


                current_game_state =await get_game_by_id (game_id )
                if not current_game_state or current_game_state ["status"]!="ongoing":
                    triple_rolls .pop (game_id ,None )
                    current_round_rolls .pop (game_id ,None )
                    return 

                if user_sum ==bot_sum :
                    await asyncio.sleep (1.45 )
                    await message .reply ("<b>This round was a tie</b>\n\nsend it again")
                    triple_rolls .pop (game_id ,None )
                    current_round_rolls .pop (game_id ,None )
                    await schedule_turn_timeout (game_id ,c_id ,message )
                    return 


                if user_sum >bot_sum :
                    new_c_pts =c_pts +1 
                    new_a_pts =a_pts 
                else :
                    new_c_pts =c_pts 
                    new_a_pts =a_pts +1 


                if new_c_pts <needed and new_a_pts <needed :
                    await update_game (game_id ,creator_points =new_c_pts ,acceptor_points =new_a_pts )
                    triple_rolls .pop (game_id ,None )
                    current_round_rolls .pop (game_id ,None )


                    c_disp =display_name (await get_user (c_id ))
                    await asyncio.sleep (1.22 )
                    await message .reply (f"<b>Score</b>\n{c_disp} • {new_c_pts}\nBot • {new_a_pts}")

                    c_disp =display_name (await get_user (c_id ))
                    await asyncio.sleep (0.44 )
                    await message .answer (f'<b><a href="tg://user?id={c_id}">{c_disp}</a></b>, your turn to send {game["game_emoji"]}!')
                    await schedule_turn_timeout (game_id ,c_id ,message )
                else :

                    await update_game (game_id ,creator_points =new_c_pts ,acceptor_points =new_a_pts )
                    await handle_triple_roll_game_end (game_id ,new_c_pts ,new_a_pts ,needed ,message ,user_id )
                return 
            else :

                if c_id not in triple_rolls [game_id ]or a_id not in triple_rolls [game_id ]:
                    return 
                if len (triple_rolls [game_id ][c_id ])<3 or len (triple_rolls [game_id ][a_id ])<3 :
                    return 


                current_game_state =await get_game_by_id (game_id )
                if not current_game_state or current_game_state ["status"]!="ongoing":
                    triple_rolls .pop (game_id ,None )
                    current_round_rolls .pop (game_id ,None )
                    return 

                await asyncio.sleep (1.22 )
                c_sum =sum (triple_rolls [game_id ][c_id ])
                a_sum =sum (triple_rolls [game_id ][a_id ])
                if game ["game_emoji"]in ("⚽","🏀"):
                    allowed ={3 ,4 ,5 }if game ["game_emoji"]=="⚽"else {4 ,5 }
                    if game_mode =="crazy":
                        c_sum =sum (0 if r in allowed else 1 for r in triple_rolls [game_id ][c_id ])
                        a_sum =sum (0 if r in allowed else 1 for r in triple_rolls [game_id ][a_id ])
                    else :
                        c_sum =sum (1 if r in allowed else 0 for r in triple_rolls [game_id ][c_id ])
                        a_sum =sum (1 if r in allowed else 0 for r in triple_rolls [game_id ][a_id ])

                c_disp =display_name (await get_user (c_id ))
                a_disp =display_name (await get_user (a_id ))


                current_game_state =await get_game_by_id (game_id )
                if not current_game_state or current_game_state ["status"]!="ongoing":
                    triple_rolls .pop (game_id ,None )
                    current_round_rolls .pop (game_id ,None )
                    return 

                if c_sum ==a_sum :
                    await asyncio.sleep (0.44 )
                    await message .answer (
                    f'<b><a href="tg://user?id={c_id}">{c_disp}</a></b>, your turn to send <b>triple</b> {game["game_emoji"]}!'
                    )
                    triple_rolls [game_id ]={}
                    current_round_rolls .pop (game_id ,None )
                    await update_game (game_id ,current_turn =str (c_id ))
                    await schedule_turn_timeout (game_id ,c_id ,message )
                    return 


                if c_sum >a_sum :
                    new_c_pts =c_pts +1 
                    new_a_pts =a_pts 
                else :
                    new_c_pts =c_pts 
                    new_a_pts =a_pts +1 


                if new_c_pts <needed and new_a_pts <needed :
                    await update_game (game_id ,creator_points =new_c_pts ,acceptor_points =new_a_pts ,current_turn =str (c_id ))
                    triple_rolls .pop (game_id ,None )
                    current_round_rolls .pop (game_id ,None )


                    await asyncio.sleep (1.22 )
                    await message .reply (f"<b>Score</b>\n{c_disp} • {new_c_pts}\n{a_disp} • {new_a_pts}\n\n<b><a href=\"tg://user?id={c_id}\">{c_disp}</a></b>, your turn to send <b>triple</b> {game['game_emoji']}!")
                    await schedule_turn_timeout (game_id ,c_id ,message )
                else :

                    await update_game (game_id ,creator_points =new_c_pts ,acceptor_points =new_a_pts ,current_turn =str (c_id ))
                    await handle_triple_roll_game_end (game_id ,new_c_pts ,new_a_pts ,needed ,message ,user_id )
                return 

        if game ["game_emoji"]in ("⚽","🏀"):
            allowed ={3 ,4 ,5 }if game ["game_emoji"]=="⚽"else {4 ,5 }
            if game_mode =="crazy":
                player_score =0 if roll_val in allowed else 1 
            else :
                player_score =1 if roll_val in allowed else 0 

            if game ["is_vs_bot"]:

                current_game_state =await get_game_by_id (game_id )
                if not current_game_state or current_game_state ["status"]!="ongoing":
                    current_round_rolls .pop (game_id ,None )
                    return 
                await asyncio.sleep (1.2 )

                await message .reply ("<b>Bot</b>, your turn!")

                try :
                    bot_msg =await send_dice_with_retry (message .chat .id ,game ["game_emoji"], reply_to_message_id=message.message_id)
                except Exception as e :
                    logging .error (f"Failed to send dice after retries: {e}")
                    await message .reply ("❌ Bot encountered an error. Please try again.")
                    current_round_rolls .pop (game_id ,None )
                    return 
                await asyncio.sleep (2.5 if game ["game_emoji"]=="⚽"else 2.0 )
                bot_val =bot_msg .dice .value 
                if game_mode =="crazy":
                    bot_score =0 if bot_val in allowed else 1 
                else :
                    bot_score =1 if bot_val in allowed else 0 


                current_game_state =await get_game_by_id (game_id )
                if not current_game_state or current_game_state ["status"]!="ongoing":
                    current_round_rolls .pop (game_id ,None )
                    return 

                if player_score ==bot_score :
                    await asyncio.sleep (1.22 )
                    await message .reply ("<b>This round was a tie</b>\n\nsend it <b>again</b>")
                    current_round_rolls .pop (game_id ,None )
                    await schedule_turn_timeout (game_id ,c_id ,message )
                    return 


                if player_score >bot_score :
                    new_c_pts =c_pts +1 
                    new_a_pts =a_pts 
                else :
                    new_c_pts =c_pts 
                    new_a_pts =a_pts +1 


                if new_c_pts <needed and new_a_pts <needed :
                    await update_game (game_id ,creator_points =new_c_pts ,acceptor_points =new_a_pts )
                    current_round_rolls .pop (game_id ,None )


                    c_disp =display_name (await get_user (c_id ))
                    await asyncio.sleep (1.22 )
                    await message .reply (f"<b>Score</b>\n{c_disp} • {new_c_pts}\nBot • {new_a_pts}\n\n<b><a href=\"tg://user?id={c_id}\">{c_disp}</a></b>, your turn to send {game['game_emoji']}!")
                    await schedule_turn_timeout (game_id ,c_id ,message )
                else :

                    await update_game (game_id ,creator_points =new_c_pts ,acceptor_points =new_a_pts )
                    current_round_rolls .pop (game_id ,None )
                    await asyncio.sleep (1.22 )
                    winner ="creator"if new_c_pts >=needed else "acceptor"
                    await finalize_winner (game_id ,winner ,message )
            else :
                if user_id ==c_id :
                    await update_game_with_retry (game_id ,temp_roll =player_score ,current_turn =str (a_id ))
                    if a_id :
                        opponent =await get_user (a_id )
                        await asyncio.sleep (1.22 )

                        current_game_state =await get_game_by_id (game_id )
                        if current_game_state and current_game_state ["status"]=="ongoing":
                            await message .reply (f'<b><a href="tg://user?id={a_id}">{display_name(opponent)}</a></b>, your turn! send {game["game_emoji"]}!')
                            await schedule_turn_timeout (game_id ,a_id ,message )
                else :
                    logging .info (f"Acceptor {user_id} rolled, setting turn to creator {c_id}")
                    if game ["temp_roll"]==-1 :
                        await asyncio.sleep (1.22 )

                        current_game_state =await get_game_by_id (game_id )
                        if current_game_state and current_game_state ["status"]=="ongoing":
                            await message .reply ("<b>This round was a tie</b>\n\nsend it <b>again</b>")
                        return 
                    first_score =game ["temp_roll"]
                    second_score =player_score 
                    await update_game (game_id ,temp_roll =-1 ,current_turn =str (c_id ))


                    current_game_state =await get_game_by_id (game_id )
                    if not current_game_state or current_game_state ["status"]!="ongoing":
                        current_round_rolls .pop (game_id ,None )
                        return 

                    if first_score ==second_score :
                        c_disp =display_name (await get_user (c_id ))
                        await asyncio.sleep (1.22 )
                        await message .reply (f'<b><a href="tg://user?id={c_id}">{c_disp}</a></b>, your turn!')
                        current_round_rolls .pop (game_id ,None )
                        await schedule_turn_timeout (game_id ,c_id ,message )
                        return 
                    else :

                        if first_score >second_score :
                            new_c_pts =c_pts +1 
                            new_a_pts =a_pts 
                        else :
                            new_c_pts =c_pts 
                            new_a_pts =a_pts +1 


                        if new_c_pts <needed and new_a_pts <needed :
                            await update_game (game_id ,creator_points =new_c_pts ,acceptor_points =new_a_pts ,current_turn =str (c_id ))
                            current_round_rolls .pop (game_id ,None )


                            c_disp =display_name (await get_user (c_id ))
                            a_disp =display_name (await get_user (a_id ))
                            await asyncio.sleep (1.22 )
                            await message .reply (f"<b>Score</b>\n{c_disp} • {new_c_pts}\n{a_disp} • {new_a_pts}")

                            c_disp =display_name (await get_user (c_id ))
                            await asyncio.sleep (0.5 )
                            await message .reply (f'<b><a href="tg://user?id={c_id}">{c_disp}</a></b>, your turn!')
                            await schedule_turn_timeout (game_id ,c_id ,message )
                        else :

                            await update_game (game_id ,creator_points =new_c_pts ,acceptor_points =new_a_pts ,current_turn =str (c_id ))
                            current_round_rolls .pop (game_id ,None )
                            await asyncio.sleep (1.77 )
                            winner ="creator"if new_c_pts >=needed else "acceptor"
                            await finalize_winner (game_id ,winner ,message )
            return 

        if game_mode =="crazy":
            roll_val =7 -roll_val 

        if game ["is_vs_bot"]:

            current_game_state =await get_game_by_id (game_id )
            if not current_game_state or current_game_state ["status"]!="ongoing":
                current_round_rolls .pop (game_id ,None )
                return 
            await asyncio.sleep (1.2 )

            await message .reply ("<b>Bot</b>, your turn!")

            bot_msg = await send_dice_with_retry(message.chat.id, game["game_emoji"], reply_to_message_id=message.message_id)
            await asyncio.sleep (1.22 )
            bot_val =bot_msg .dice .value 
            if game_mode =="crazy":
                bot_val =7 -bot_val 


            current_game_state =await get_game_by_id (game_id )
            if not current_game_state or current_game_state ["status"]!="ongoing":
                current_round_rolls .pop (game_id ,None )
                return 

            if roll_val ==bot_val :
                await asyncio.sleep (1.22 )
                await message .reply ("<b>This round was a tie</b>\n\nsend it <b>again</b>")
                current_round_rolls .pop (game_id ,None )
                await schedule_turn_timeout (game_id ,c_id ,message )
                return 


            if roll_val >bot_val :
                new_c_pts =c_pts +1 
                new_a_pts =a_pts 
            else :
                new_c_pts =c_pts 
                new_a_pts =a_pts +1 


            if new_c_pts <needed and new_a_pts <needed :
                await update_game (game_id ,creator_points =new_c_pts ,acceptor_points =new_a_pts )
                current_round_rolls .pop (game_id ,None )


                c_disp =display_name (await get_user (c_id ))
                await asyncio.sleep (1.22 )
                await message .reply (f"<b>Score</b>\n{c_disp} • {new_c_pts}\nBot • {new_a_pts}\n\n<b><a href=\"tg://user?id={c_id}\">{c_disp}</a></b>, your turn to send {game['game_emoji']}!")
                await schedule_turn_timeout (game_id ,c_id ,message )
            else :

                await update_game (game_id ,creator_points =new_c_pts ,acceptor_points =new_a_pts )
                current_round_rolls .pop (game_id ,None )
                await asyncio.sleep (1.77 )
                winner ="creator"if new_c_pts >=needed else "acceptor"
                await finalize_winner (game_id ,winner ,message )
        else :
            if user_id ==c_id :
                await update_game (game_id ,temp_roll =roll_val ,current_turn =str (a_id ))
                if a_id :
                    opponent =await get_user (a_id )
                    await asyncio.sleep (0.7 )

                    current_game_state =await get_game_by_id (game_id )
                    if current_game_state and current_game_state ["status"]=="ongoing":
                        await message .reply (f'<b><a href="tg://user?id={a_id}">{display_name(opponent)}</a></b>, your turn!')
                        await schedule_turn_timeout (game_id ,a_id ,message )
            else :
                if game ["temp_roll"]<0 :
                    await asyncio.sleep (1.22 )

                    current_game_state =await get_game_by_id (game_id )
                    if current_game_state and current_game_state ["status"]=="ongoing":
                        await message .reply ("<b>This round was a tie</b>\n\nsend it <b>again</b>")
                    return 
                first_roll =game ["temp_roll"]
                second_roll =roll_val 
                await update_game (game_id ,temp_roll =-1 ,current_turn =str (c_id ))


                current_game_state =await get_game_by_id (game_id )
                if not current_game_state or current_game_state ["status"]!="ongoing":
                    current_round_rolls .pop (game_id ,None )
                    return 

                if first_roll ==second_roll :
                    c_disp =display_name (await get_user (c_id ))
                    await asyncio.sleep (0.5 )
                    await message .reply (f'<b><a href="tg://user?id={c_id}">{c_disp}</a></b>, your turn!')
                    current_round_rolls .pop (game_id ,None )
                    await schedule_turn_timeout (game_id ,c_id ,message )
                    return 
                else :

                    if first_roll >second_roll :
                        new_c_pts =c_pts +1 
                        new_a_pts =a_pts 
                    else :
                        new_c_pts =c_pts 
                        new_a_pts =a_pts +1 


                    if new_c_pts <needed and new_a_pts <needed :
                        await update_game (game_id ,creator_points =new_c_pts ,acceptor_points =new_a_pts ,current_turn =str (c_id ))
                        current_round_rolls .pop (game_id ,None )


                        c_disp =display_name (await get_user (c_id ))
                        a_disp =display_name (await get_user (a_id ))
                        await asyncio.sleep (1.22 )
                        await message .reply (f"<b>Score</b>\n{c_disp} • {new_c_pts}\n{a_disp} • {new_a_pts}\n\n<b><a href=\"tg://user?id={c_id}\">{c_disp}</a></b>, your turn!")
                        await schedule_turn_timeout (game_id ,c_id ,message )
                    else :

                        await update_game (game_id ,creator_points =new_c_pts ,acceptor_points =new_a_pts ,current_turn =str (c_id ))
                        current_round_rolls .pop (game_id ,None )
                        await asyncio.sleep (1.77 )
                        winner ="creator"if new_c_pts >=needed else "acceptor"
                        await finalize_winner (game_id ,winner ,message )
    except Exception as e :
        logging .debug (f"Error in dice_handler: {e}")


async def errors_handler (update :Update ,exception :Exception ):
    """Global error handler"""
    try :
        logging .error (f"Update {update} caused error {exception}")
    except :
        logging .error (f"Error handling update: {exception}")


    if "dice"in str (exception ).lower ():
        logging .warning ("Dice-related error detected, may need to reset game state")

    return True 
TIP_COOLDOWN =2.0 
TIP_CACHE_EXPIRY =60 
async def cleanup_support_conversations ():
    """Clean up support conversations older than 1 hour"""
    while True :
        await asyncio.sleep (3600 )
        current_time =time .time ()
        expired_users =[
        uid for uid ,data in support_conversations .items ()
        if current_time -data ['timestamp']>3600 
        ]
        for uid in expired_users :
            support_conversations .pop (uid ,None )

def now_est ():
    return datetime .now (pytz .utc ).astimezone (pytz .timezone ('US/Eastern'))
    pass 

async def roulette_command_handler (message :Message ,command :CommandObject ,state :FSMContext ):
    user =await get_or_create_user (
    message .from_user .id ,
    message .from_user .username ,
    message .from_user .full_name 
    )
    if message .chat .type =='private':
        await reply_with_retry(message, "🔮 <b>Play with yourself</b>\n\nIf you want to play with yourself join group")
        return 

    if not command .args :
        await reply_with_retry(message, 
        "🔮 <b>Play Dice Roulette</b>\n\n"
        "Include your bet and prediction in your message"
        )
        return 

    args =command .args .strip ().lower ().split ()
    if len (args )<2 :
        await reply_with_retry(message, "type both bet and prediction")
        return 


    valid_predictions =["even","odd","high","low"]+[f"{i}"for i in range (1 ,7 )]


    potential_bets =[]
    potential_predictions =[]
    number_predictions =[]

    for arg in args :
        if arg in ["all","half"]or re .match (r"^\d+(\.\d+)?$",arg ):
            potential_bets .append (arg )
        if arg in valid_predictions :
            potential_predictions .append (arg )
        if re .match (r"^\d+$",arg ):
            potential_bets .append (arg )
            numbers =list (arg )
            for num in numbers :
                try :
                    n =int (num )
                    if 1 <=n <=6 and n not in number_predictions :
                        number_predictions .append (n )
                except ValueError :
                    continue 
        if re .match (r"^\d(,\d)*$",arg ):
            potential_predictions .append (arg )


    total_available =user ["balance"]
    bet =None 
    prediction =None 

    for potential_bet in potential_bets :
        try :
            bet_amount =float (potential_bet )
            if bet_amount <=total_available and MIN_BET <=bet_amount <=MAX_BET :
                bet =potential_bet 
                remaining_args =[arg for arg in args if arg !=potential_bet ]
                if remaining_args :
                    if remaining_args [0 ]in valid_predictions :
                        prediction =remaining_args [0 ]
                    elif re .match (r"^\d+$",remaining_args [0 ]):
                        numbers =list (remaining_args [0 ])
                        valid_numbers =[int (n )for n in numbers if n .isdigit ()and 1 <=int (n )<=6 ]
                        if valid_numbers :
                            prediction =",".join (str (n )for n in sorted (set (valid_numbers )))
                break 
        except ValueError :
            if potential_bet in ["all","half"]:
                bet =potential_bet 
                remaining_args =[arg for arg in args if arg !=potential_bet ]
                if remaining_args and (remaining_args [0 ]in valid_predictions or re .match (r"^\d(,\d)*$",remaining_args [0 ])):
                    prediction =remaining_args [0 ]
                elif remaining_args and re .match (r"^\d+$",remaining_args [0 ]):
                    numbers =list (remaining_args [0 ])
                    valid_numbers =[int (n )for n in numbers if n .isdigit ()and 1 <=int (n )<=6 ]
                    if valid_numbers :
                        prediction =",".join (str (n )for n in sorted (set (valid_numbers )))
                break 

    if not bet and potential_bets :
        for potential_bet in potential_bets :
            try :
                bet_amount =float (potential_bet )
                if bet_amount >total_available or bet_amount >MAX_BET or bet_amount <MIN_BET :
                    remaining_args =[arg for arg in args if arg !=potential_bet ]
                    for other_arg in remaining_args :
                        try :
                            other_bet =float (other_arg )
                            if MIN_BET <=other_bet <=total_available and MIN_BET <=other_bet <=MAX_BET :
                                bet =other_arg 
                                numbers =list (potential_bet )
                                valid_numbers =[int (n )for n in numbers if n .isdigit ()and 1 <=int (n )<=6 ]
                                if valid_numbers :
                                    prediction =",".join (str (n )for n in sorted (set (valid_numbers )))
                                break 
                        except ValueError :
                            continue 
            except ValueError :
                continue 

    if not bet or not prediction :
        return 

    try :
        if bet =="all":
            bet_amount =total_available 
        elif bet =="half":
            bet_amount =total_available /2 
        else :
            bet_amount =float (bet )
            if bet_amount <MIN_BET :
                raise ValueError 
    except ValueError :
        return 

    if bet_amount <MIN_BET or bet_amount >MAX_BET :
        return 

    if total_available <bet_amount :
        return 

    if re .match (r"^\d(,\d)*$",prediction ):
        predicted_numbers =[int (n )for n in prediction .split (",")]
        if len (predicted_numbers )==6 :
            return 
        if not all (1 <=n <=6 for n in predicted_numbers ):
            return 


    await state .update_data (game_in_progress =True )

    try :
        new_balance =user ["balance"]-bet_amount 
        await update_user (user ["user_id"],balance =new_balance )
        msg =await send_dice_with_retry(message.chat.id, "🎲", reply_to_message_id=message.message_id)
        await asyncio.sleep (2.7 )
        roll =msg .dice .value 
        win =False 
        multiplier =0 

        if prediction =="even":
            win =roll %2 ==0 
            multiplier =1.92 
        elif prediction =="odd":
            win =roll %2 !=0 
            multiplier =1.92 
        elif prediction =="high":
            win =roll >=4 
            multiplier =1.92 
        elif prediction =="low":
            win =roll <=3 
            multiplier =1.92 
        else :
            predicted_numbers =[int (n )for n in prediction .split (",")]
            win =roll in predicted_numbers 
            multiplier ={1 :5.55 ,2 :2.55 ,3 :1.92 ,4 :1.21 ,5 :1.07 }.get (len (predicted_numbers ),0 )

        now_str =now_est ().isoformat ()

        async with aiosqlite .connect (DB_PATH )as db :
            await db .execute ("BEGIN TRANSACTION")
            try :
                if win :
                    payout =round (bet_amount *multiplier ,2 )
                    await db .execute (
                    """
                        UPDATE users 
                        SET balance = balance + ?,
                            wins = wins + 1,
                            games_played = games_played + 1,
                            total_won = total_won + ?,
                            total_wagered = total_wagered + ?,
                            weekly_wagered = weekly_wagered + ?
                        WHERE user_id = ?
                        """,
                    (payout ,payout ,bet_amount ,bet_amount ,user ["user_id"])
                    )
                    await db .execute (
                    "UPDATE users SET balance = balance - ?, losses = losses + 1 WHERE user_id = ?",
                    (payout ,HOUSE_USER_ID )
                    )
                    await db .execute (
                    """
                        INSERT INTO balance_logs (user_id, log_date, amount, note)
                        VALUES (?, ?, ?, ?)
                        """,
                    (user ["user_id"],now_str ,payout ,"dr w")
                    )
                    await db .commit ()
                    await send_win_announcement (user ,payout ,"Dice Roulette")
                    await add_match_history (
                    user ["user_id"],
                    "win",
                    f"🎲 <b>${format_number(payout)}</b>"
                    )
                    win_message =await reply_with_retry(message, 
                    f"🎉 <a href=\"tg://user?id={user['user_id']}\">You</a> won <b>${format_number(payout)}</b>!",
                    parse_mode =ParseMode .HTML 
                    )
                    # Keep win message, no buttons
                else :
                    await db .execute (
                    """
                        UPDATE users 
                        SET games_played = games_played + 1,
                            total_wagered = total_wagered + ?,
                            weekly_wagered = weekly_wagered + ?
                        WHERE user_id = ?
                        """,
                    (bet_amount ,bet_amount ,user ["user_id"])
                    )
                    await db .execute (
                    "UPDATE users SET balance = balance + ?, wins = wins + 1 WHERE user_id = ?",
                    (bet_amount ,HOUSE_USER_ID )
                    )
                    await db .execute (
                    """
                        INSERT INTO balance_logs (user_id, log_date, amount, note)
                        VALUES (?, ?, ?, ?)
                        """,
                    (user ["user_id"],now_str ,-bet_amount ,"dr l")
                    )
                    await db .commit ()
                    await process_referral (user ["user_id"],bet_amount )
                    await add_match_history (
                    user ["user_id"],
                    "lose",
                    f"🎲 <b>${format_number(bet_amount)}</b>"
                    )
                    loss_message =await reply_with_retry(message, 
                    f"❌ <a href=\"tg://user?id={user['user_id']}\">You</a> lost <b>${format_number(bet_amount)}</b>",
                    parse_mode =ParseMode .HTML 
                    )
                    # Keep loss message, no buttons
            except Exception as e :
                logging .warning (f"Failed to delete loss message: {e}")
                await reply_with_retry(message, "An error occurred, and your bet has been refunded.")
                return 
    finally :

        await state .update_data (game_in_progress =False )

async def dice_roulette_callback_handler (callback :CallbackQuery ,state :FSMContext ):
     try :

         state_data =await state .get_data ()
         if state_data .get ("game_in_progress",False ):
             return 


         await state .update_data (game_in_progress =True )

         parts =callback .data .split (":")
         if len (parts )!=4 :
             await state .update_data (game_in_progress =False )
             return 

         action =parts [0 ].replace ("dr_","")
         bet_amount =float (parts [1 ])
         prediction =parts [2 ]
         original_user_id =int (parts [3 ])

         if callback .from_user .id !=original_user_id :
             await state .update_data (game_in_progress =False )
             return 

         user =await get_or_create_user (
         callback .from_user .id ,
         callback .from_user .username ,
         callback .from_user .full_name 
         )

         total_available =user ["balance"]

         if action =="double":
             bet_amount *=2 
         elif action =="allin":
             bet_amount =min (total_available ,MAX_BET )

         if bet_amount <MIN_BET or bet_amount >MAX_BET :
             await state .update_data (game_in_progress =False )
             return 

         if total_available <bet_amount :
             return 

         valid_predictions =["even","odd","high","low"]+[f"{i}"for i in range (1 ,7 )]
         if prediction not in valid_predictions and not re .match (r"^\d(,\d)*$",prediction ):
             await state .update_data (game_in_progress =False )
             return 

         if re .match (r"^\d(,\d)*$",prediction ):
             predicted_numbers =[int (n )for n in prediction .split (",")]
             if len (predicted_numbers )==6 or not all (1 <=n <=6 for n in predicted_numbers ):
                 await callback .answer ("1 thru 6 only",show_alert =True )
                 await state .update_data (game_in_progress =False )
                 return 

         try :
             await callback .message .delete ()
         except TelegramBadRequest as e :
             logging .warning (f"Failed to delete original message: {e}")

         new_balance =user ["balance"]-bet_amount 
         await update_user (user ["user_id"],balance =new_balance )

         msg =await send_dice_with_retry(callback.message.chat.id, "🎲", reply_to_message_id=callback.message.message_id)
         await asyncio.sleep (2.7 )
         roll =msg .dice .value 

         win =False 
         multiplier =0 

         if prediction =="even":
             win =roll %2 ==0 
             multiplier =1.92 
         elif prediction =="odd":
             win =roll %2 !=0 
             multiplier =1.92 
         elif prediction =="high":
             win =roll >=4 
             multiplier =1.92 
         elif prediction =="low":
             win =roll <=3 
             multiplier =1.92 
         else :
             predicted_numbers =[int (n )for n in prediction .split (",")]
             win =roll in predicted_numbers 
             multiplier ={1 :5.55 ,2 :2.55 ,3 :1.92 ,4 :1.21 ,5 :1.07 }.get (len (predicted_numbers ),0 )

         now_str =now_est ().isoformat ()

         async with aiosqlite .connect (DB_PATH )as db :
             await db .execute ("BEGIN TRANSACTION")
             try :
                 if win :
                     payout =round (bet_amount *multiplier ,2 )
                     await db .execute (
                     """
                         UPDATE users 
                         SET balance = balance + ?,
                             wins = wins + 1,
                             games_played = games_played + 1,
                             total_won = total_won + ?,
                             total_wagered = total_wagered + ?,
                             weekly_wagered = weekly_wagered + ?
                         WHERE user_id = ?
                         """,
                     (payout ,payout ,bet_amount ,bet_amount ,user ["user_id"])
                     )
                     await db .execute (
                     "UPDATE users SET balance = balance - ?, losses = losses + 1 WHERE user_id = ?",
                     (payout ,HOUSE_USER_ID )
                     )
                     await db .execute (
                     """
                         INSERT INTO balance_logs (user_id, log_date, amount, note)
                         VALUES (?, ?, ?, ?)
                         """,
                     (user ["user_id"],now_str ,payout ,"dr w")
                     )
                     await db .commit ()
                     await send_win_announcement (user ,payout ,"Dice Roulette")
                     await add_match_history (
                     user ["user_id"],
                     "win",
                     f"🎲 <b>${format_number(payout)}</b>"
                     )
                     win_message =await bot .send_message (
                     chat_id =callback .message .chat .id ,
                     text =f"🎉 <a href=\"tg://user?id={user['user_id']}\">You</a> won <b>${format_number(payout)}</b>!",
                     parse_mode =ParseMode .HTML 
                     )
                     # Keep win message, no buttons
                 else :
                     await db .execute (
                     """
                         UPDATE users 
                         SET games_played = games_played + 1,
                             total_wagered = total_wagered + ?,
                             weekly_wagered = weekly_wagered + ?
                         WHERE user_id = ?
                         """,
                     (bet_amount ,bet_amount ,user ["user_id"])
                     )
                     await db .execute (
                     "UPDATE users SET balance = balance + ?, wins = wins + 1 WHERE user_id = ?",
                     (bet_amount ,HOUSE_USER_ID )
                     )
                     await db .execute (
                     """
                         INSERT INTO balance_logs (user_id, log_date, amount, note)
                         VALUES (?, ?, ?, ?)
                         """,
                     (user ["user_id"],now_str ,-bet_amount ,"dr l")
                     )
                     await db .commit ()
                     await process_referral (user ["user_id"],bet_amount )
                     await add_match_history (
                     user ["user_id"],
                     "lose",
                     f"🎲 <b>${format_number(bet_amount)}</b>"
                     )
                     loss_message =await bot .send_message (
                     chat_id =callback .message .chat .id ,
                     text =f"❌ <a href=\"tg://user?id={user['user_id']}\">You</a> lost <b>${format_number(bet_amount)}</b>",
                     parse_mode =ParseMode .HTML 
                     )
                     # Keep loss message, no buttons
             except Exception as e :
                 logging .warning (f"Failed to delete loss message: {e}")
             finally :
                 await state .update_data (game_in_progress =False )

         await callback .answer ()

     except Exception as e :
         logging .error (f"Error in dice roulette callback handler: {e}")
         await state .update_data (game_in_progress =False )

# Bonus Code Command Handlers

@retry (
retry =retry_if_exception_type (aiosqlite .OperationalError ),
stop =stop_after_attempt (5 ),
wait =wait_fixed (2 )
)
async def safe_balance_update (user_id :int ,amount :float ,note :str =""):
    """Safe balance update with retry logic"""
    async with aiosqlite .connect (DB_PATH )as db :
        await db .execute ("PRAGMA journal_mode=WAL")
        await db .execute ("BEGIN TRANSACTION")
        try :
            await db .execute (
            "UPDATE users SET balance = balance + ? WHERE user_id = ?",
            (amount ,user_id )
            )
            now_str =now_est ().isoformat ()
            await db .execute (
            "INSERT INTO balance_logs (user_id, log_date, amount, note) VALUES (?, ?, ?, ?)",
            (user_id ,now_str ,amount ,note )
            )
            await db .commit ()
            return True 
        except Exception as e :
            await db .execute ("ROLLBACK")
            logging .error (f"Balance update failed for user {user_id}: {e}")
            raise 
async def send_turn_notification (chat_id :int ,message_text :str ):
    """Send turn notification with retry for rate limits"""
    try :
        await safe_send_message (chat_id ,message_text ,parse_mode =ParseMode .HTML )
    except TelegramRetryAfter as e :
        logging .warning (f"Rate limited on turn notification: {e}")
        raise 
    except Exception as e :
        logging .error (f"Error sending turn notification: {e}")
@retry (
retry =retry_if_exception_type (aiosqlite .OperationalError ),
stop =stop_after_attempt (5 ),
wait =wait_fixed (2 )
)
async def update_game_with_retry (game_id :int ,**fields ):
    """Wrapper for update_game with retry logic"""
    return await update_game (game_id ,**fields )


@retry (
retry =retry_if_exception_type (aiosqlite .OperationalError ),
stop =stop_after_attempt (5 ),
wait =wait_fixed (2 )
)
async def update_user_with_retry (user_id :int ,**fields ):
    """Wrapper for update_user with retry logic"""
    return await update_user (user_id ,**fields )

@retry (
retry =retry_if_exception_type (aiosqlite .OperationalError ),
stop =stop_after_attempt (5 ),
wait =wait_fixed (2 )
)
async def finalize_winner (game_id :int ,winner :str ,message :Message ,reason :str ="normal"):

    if game_id not in finalization_locks :
        finalization_locks [game_id ]=asyncio.Lock ()

    async with finalization_locks [game_id ]:

        game =await get_game_by_id (game_id )
        if not game or game ["status"]=="finished":
            return 


        cancel_afk_tasks_for_game (game_id )


        await finish_game (game_id ,"finished")
        updated_game =await get_game_by_id (game_id )
        if not updated_game :
            await message .reply ("db overloaded")
            return 

        bet =updated_game ["bet_amount"]
        c_id =updated_game ["creator_id"]
        a_id =updated_game ["acceptor_id"]
        c_pts =updated_game ["creator_points"]
        a_pts =updated_game ["acceptor_points"]
        emoji =updated_game ["game_emoji"]
        nm ={"🎲":"Dice","🎳":"Bowling","🎯":"Darts","⚽":"Soccer","🏀":"Basketball"}
        gname =nm .get (emoji ,"Game")
        creator_data =await get_user (c_id )
        acceptor_data =await get_user (a_id )if a_id else None 
        house =await get_user (HOUSE_USER_ID )
        now_str =now_est ().isoformat ()

        async def update_dates (u ):
            if not u :
                return 
            chg ={}
            if not u ["first_game_date"]:
                chg ["first_game_date"]=now_str 
            if chg :
                await update_user (u ["user_id"],**chg )

        await update_dates (creator_data )
        if acceptor_data :
            await update_dates (acceptor_data )

        async def log_house_win_rate ():
            total_games =house ["wins"]+house ["losses"]
            win_rate =(house ["wins"]/total_games *100 )if total_games >0 else 0.0 
            async with aiosqlite .connect (DB_PATH )as db :
                await db .execute (
                "INSERT INTO house_stats_logs (user_id, log_date, win_rate, note) VALUES (?, ?, ?, ?)",
                (HOUSE_USER_ID ,now_str ,win_rate ,"gg")
                )
                await db .commit ()

        msg =""

        creator_name =creator_data ['full_name']or f"User {c_id}"
        acceptor_name =acceptor_data ['full_name']if acceptor_data and acceptor_data ['full_name']else "Bot"

        creator_display_name =f"<a href='tg://user?id={c_id}'>{creator_name}</a>"
        acceptor_display_name =f"<a href='tg://user?id={a_id}'>{acceptor_name}</a>"if acceptor_data else "Bot"

        if winner =="creator"and updated_game ["is_vs_bot"]:
            if emoji in ("⚽","🏀"):
                PAYOUT_MULTIPLIER =1.92 
            else :
                PAYOUT_MULTIPLIER =1.92 
            pay =round (bet *PAYOUT_MULTIPLIER ,2 )

            async with aiosqlite .connect (DB_PATH )as db :
                await db .execute ("BEGIN TRANSACTION")
                try :

                    new_cbal =creator_data ["balance"]+pay 
                    await db .execute (
                    "UPDATE users SET balance = ?, total_won = total_won + ?, wins = wins + 1 WHERE user_id = ?",
                    (new_cbal ,pay ,c_id )
                    )

                    new_hbal =max (0 ,house ["balance"]-pay )
                    await db .execute (
                    "UPDATE users SET balance = ?, losses = losses + 1 WHERE user_id = ?",
                    (new_hbal ,HOUSE_USER_ID )
                    )

                    await db .execute (
                    "INSERT INTO balance_logs (user_id, log_date, amount, note) VALUES (?, ?, ?, ?)",
                    (c_id ,now_str ,pay ,f"Bot w {gname}")
                    )
                    await db .commit ()
                except Exception as e :
                    await db .execute ("ROLLBACK")
                    logging .error (f"Database error during payout for game {game_id}: {e}")
                    return 
            game_info =f"{emoji} <b>${pay:.2f}</b>"if reason =="normal"else f"{emoji} <b>${pay:.2f}</b> (opp went too fast)"
            await add_match_history (c_id ,"win",game_info )
            await send_win_announcement (creator_data ,pay ,gname )
            await log_house_win_rate ()
            msg =(
            f"🎉 <b>Game Over!</b>\n\n<b>Score</b>\n{creator_display_name} • {c_pts}\nBot • {a_pts}\n\n"
            f"🏆 Congratulations, <b>{creator_display_name}</b>! You win <b>${pay:,.2f}</b>!"
            )
            if reason !="normal":
                msg +=f"\nopp sent too many emojis"
        elif winner =="acceptor"and updated_game ["is_vs_bot"]:
            async with aiosqlite .connect (DB_PATH )as db :
                await db .execute ("BEGIN TRANSACTION")
                try :

                    await db .execute (
                    "UPDATE users SET losses = losses + 1, total_lost = total_lost + ? WHERE user_id = ?",
                    (bet ,c_id )
                    )

                    new_hbal =house ["balance"]+bet 
                    await db .execute (
                    "UPDATE users SET balance = ?, wins = wins + 1 WHERE user_id = ?",
                    (new_hbal ,HOUSE_USER_ID )
                    )

                    await db .execute (
                    "INSERT INTO balance_logs (user_id, log_date, amount, note) VALUES (?, ?, ?, ?)",
                    (HOUSE_USER_ID ,now_str ,bet ,f"Bot w {gname}")
                    )
                    await db .commit ()
                except Exception as e :
                    await db .execute ("ROLLBACK")
                    logging .error (f"Database error during bot win for game {game_id}: {e}")
                    return 

            game_info =f"{emoji} <b>${bet:.2f}</b>"if reason =="normal"else f"{emoji} <b>${bet:.2f}</b> (went too fast)"
            await add_match_history (c_id ,"lose",game_info )
            await log_house_win_rate ()
            await process_referral (c_id ,bet )
            bot_winnings =bet *(1.92 if emoji in ("⚽","🏀")else 1.92 )
            msg =(
            f"🎉 <b>Game Over!</b>\n\n<b>Score</b>\n{creator_display_name} • {c_pts}\nBot • {a_pts}\n\n"
            f"<b>Bot</b> wins <b>${bot_winnings:,.2f}</b>!"
            )
            if reason !="normal":
                msg +=f"\nerror"
        else :
            if winner =="creator":
                winnings =bet *2 

                async with aiosqlite .connect (DB_PATH )as db :
                    await db .execute ("BEGIN TRANSACTION")
                    try :

                        await db .execute (
                        "UPDATE users SET balance = balance + ?, total_won = total_won + ?, wins = wins + 1 WHERE user_id = ?",
                        (winnings ,bet ,c_id )
                        )


                        if acceptor_data :
                            await db .execute (
                            "UPDATE users SET losses = losses + 1 WHERE user_id = ?",
                            (a_id ,)
                            )

                        await db .commit ()
                    except Exception as e :
                        await db .execute ("ROLLBACK")
                        logging .error (f"Database error during PvP payout: {e}")
                        return 


                await add_match_history (c_id ,"win",f"{emoji} <b>${bet:,.2f}</b>")
                if acceptor_data :
                    await add_match_history (a_id ,"lose",f"{emoji} <b>${bet:,.2f}</b>")

                msg =(
                f"🎉 <b>Game Over!</b>\n\n<b>Score</b>\n{c_pts} • {a_pts}\n\n"
                f"🏆 Congratulations, <b>{creator_display_name}</b>! You win <b>${winnings:,.2f}</b>!"
                )
                await send_win_announcement (creator_data ,winnings ,gname )
            else :
                if not acceptor_data :
                    await message .reply ("db overloaded")
                    return 

                winnings =bet *2 

                async with aiosqlite .connect (DB_PATH )as db :
                    await db .execute ("BEGIN TRANSACTION")
                    try :

                        await db .execute (
                        "UPDATE users SET balance = balance + ?, total_won = total_won + ?, wins = wins + 1 WHERE user_id = ?",
                        (winnings ,bet ,a_id )
                        )


                        await db .execute (
                        "UPDATE users SET losses = losses + 1 WHERE user_id = ?",
                        (c_id ,)
                        )

                        await db .commit ()
                    except Exception as e :
                        await db .execute ("ROLLBACK")
                        logging .error (f"Database error during PvP payout: {e}")
                        return 


                await add_match_history (a_id ,"win",f"{emoji} <b>${bet:,.2f}</b>")
                await add_match_history (c_id ,"lose",f"{emoji} <b>${bet:,.2f}</b>")

                msg =(
                f"🎉 <b>Game Over!</b>\n\n<b>Score</b>\n{c_pts} • {a_pts}\n\n"
                f"🏆 Congratulations, <b>{acceptor_display_name}</b>! You win <b>${winnings:,.2f}</b>!\n"
                )
                await send_win_announcement (acceptor_data ,winnings ,gname )

            if reason !="normal":
                msg +=f"\n{reason.replace('_', ' ')}"


        if updated_game ["is_vs_bot"]:
            cb_again =f"bot_again:{updated_game['mode']}:{updated_game['bet_amount']}:{updated_game['game_emoji']}:{updated_game['creator_id']}:0:{updated_game['game_mode']}"
            cb_double =f"bot_again:{updated_game['mode']}:{updated_game['bet_amount']}:{updated_game['game_emoji']}:{updated_game['creator_id']}:1:{updated_game['game_mode']}"
            cb_allin =f"bot_again:{updated_game['mode']}:{updated_game['bet_amount']}:{updated_game['game_emoji']}:{updated_game['creator_id']}:all:{updated_game['game_mode']}"
            kb =InlineKeyboardMarkup (inline_keyboard =[
            [
            InlineKeyboardButton (text ="🔁 Again",callback_data =cb_again ),
            InlineKeyboardButton (text ="🪢 Double",callback_data =cb_double ),
            InlineKeyboardButton (text ="🌞All in",callback_data =cb_allin )
            ]
            ])
            await message .reply (msg ,reply_markup =kb ,parse_mode =ParseMode .HTML )
        else :
            await message .reply (msg ,parse_mode =ParseMode .HTML )
@retry (
retry =retry_if_exception_type (aiosqlite .OperationalError ),
stop =stop_after_attempt (5 ),
wait =wait_fixed (2 )
)
async def bot_again_callback_handler (callback :CallbackQuery ):
    try :
        parts =callback .data .split (":")
        if len (parts )!=7 :
            logging .error (f"Invalid callback data: {callback.data}")
            await callback .answer ("no",show_alert =True )
            return 


        try :
            old_rounds =int (parts [1 ])
            old_bet =float (parts [2 ])
            old_emoji =parts [3 ]
            old_creator_id =int (parts [4 ])
            flag =parts [5 ]
            old_game_mode =parts [6 ]
        except ValueError as e :
            logging .error (f"Error parsing callback data {callback.data}: {e}")
            await callback .answer ("no",show_alert =True )
            return 


        if old_emoji not in {"🎲","🎳","🎯","⚽","🏀"}:
            await callback .answer ("no",show_alert =True )
            return 
        if old_game_mode not in {"normal","crazy","triple"}:
            await callback .answer ("no",show_alert =True )
            return 
        if old_rounds <=0 :
            await callback .answer ("no",show_alert =True )
            return 

        user_id =callback .from_user .id 
        chat_id =callback .message .chat .id 


        if user_id !=old_creator_id :
            await callback .answer ("no",show_alert =True )
            return 


        active =await get_active_game_for_chat (chat_id )
        if active :
            await callback .answer ("no",show_alert =True )
            return 


        creator =await get_user (old_creator_id )
        if not creator :
            logging .error (f"Creator {old_creator_id} not found")
            await callback .answer ("no",show_alert =True )
            return 


        show_bet_amount =False 
        if flag =="all":
            new_bet =min (creator ["balance"],MAX_BET )
            show_bet_amount =True 
            if new_bet <MIN_BET :
                await callback .answer (f"no",show_alert =True )
                return 
        elif flag =="1":
            new_bet =old_bet *2 
            show_bet_amount =True 
            if new_bet >MAX_BET :
                new_bet =MAX_BET 
            if new_bet <MIN_BET :
                await callback .answer (f"no",show_alert =True )
                return 
        else :
            new_bet =old_bet 

            show_bet_amount =False 
            if new_bet <MIN_BET :
                await callback .answer (f"no",show_alert =True )
                return 


        if creator ["balance"]<new_bet :
            await callback .answer (f"no",show_alert =True )
            return 


        async with aiosqlite .connect (DB_PATH )as db :
            await db .execute ("PRAGMA journal_mode=WAL")
            await db .execute ("BEGIN TRANSACTION")
            try :

                new_cbal =creator ["balance"]-new_bet 
                await db .execute (
                "UPDATE users SET balance = ?, games_played = games_played + 1, total_wagered = total_wagered + ?, weekly_wagered = weekly_wagered + ? WHERE user_id = ?",
                (new_cbal ,new_bet ,new_bet ,creator ["user_id"])
                )


                now_str =now_est ().isoformat ()
                nm ={"🎲":"Dice","🎳":"Bowling","🎯":"Darts","⚽":"Soccer","🏀":"Basketball"}
                gname =nm .get (old_emoji ,"Game")
                await db .execute (
                "INSERT INTO balance_logs (user_id, log_date, amount, note) VALUES (?, ?, ?, ?)",
                (creator ["user_id"],now_str ,-new_bet ,f"bet {gname}")
                )


                await db .execute (
                """
                    INSERT INTO games (
                        chat_id, status, mode, bet_amount, creator_id,
                        acceptor_id, creator_points, acceptor_points,
                        is_vs_bot, temp_roll, date_created, game_emoji, game_mode
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                (
                chat_id ,"ongoing",old_rounds ,new_bet ,creator ["user_id"],
                None ,0 ,0 ,1 ,-1 ,now_str ,old_emoji ,old_game_mode 
                )
                )


                cursor =await db .execute ("SELECT last_insert_rowid()")
                game_id =(await cursor .fetchone ())[0 ]
                await db .commit ()

            except Exception as e :
                await db .execute ("ROLLBACK")
                logging .error (f"Database error in bot_again_callback_handler: {e}")
                await callback .answer ("no",show_alert =True )
                return 


        await schedule_turn_timeout (game_id ,creator ["user_id"],callback .message )


        nm ={"🎲":"Dice","🎳":"Bowling","🎯":"Darts","⚽":"Soccer","🏀":"Basketball"}
        gname =nm .get (old_emoji ,"Game")
        if old_game_mode .lower ()=="triple":
            old_start_instruction =f"<b>To start, send the {old_emoji} emoji 3x</b>"
        else :
            old_start_instruction =f"<b>To start, send the {old_emoji} emoji</b>"


        if show_bet_amount :
            txt =(
            f"<b>{old_emoji} Match Accepted!</b>\n\n"
            f"<b>{old_game_mode.capitalize()}</b> First to <b>{old_rounds}</b>\n"
            f"Bet <b>${new_bet:,.2f}</b>\n\n"
            f"{old_start_instruction}"
            )
        else :
            txt =(
            f"<b>{old_emoji} Match Accepted!</b>\n\n"
            f"<b>{old_game_mode.capitalize()}</b> First to <b>{old_rounds}</b>\n\n"
            f"{old_start_instruction}"
            )

        try :
            await callback .message .edit_text (txt ,parse_mode =ParseMode .HTML )
        except TelegramBadRequest as e :
            if "message is not modified"not in str (e ):
                logging .error (f"Failed to edit message: {e}")
                await callback .message .reply (txt ,parse_mode =ParseMode .HTML )
        await callback .answer ()

    except Exception as e :
        logging .error (f"Unexpected error in bot_again_callback_handler: {e}")
        await callback .answer ("pls",show_alert =True )


def cancel_afk_tasks_for_game (game_id :int ):
    """Cancel all AFK timeout tasks for a specific game"""

    tasks_to_cancel =[]
    for (gid ,uid )in list (turn_timeout_tasks .keys ()):
        if gid ==game_id :
            tasks_to_cancel .append ((gid ,uid ))

    for task_key in tasks_to_cancel :
        turn_timeout_tasks [task_key ].cancel ()
        del turn_timeout_tasks [task_key ]


    if game_id in coinflip_timeout_tasks :
        coinflip_timeout_tasks [game_id ].cancel ()
        del coinflip_timeout_tasks [game_id ]


    tasks_to_cancel =[]
    for (gid ,uid )in list (triple_roll_tasks .keys ()):
        if gid ==game_id :
            tasks_to_cancel .append ((gid ,uid ))

    for task_key in tasks_to_cancel :
        triple_roll_tasks [task_key ].cancel ()
        del triple_roll_tasks [task_key ]
@retry (
retry =retry_if_exception_type (aiosqlite .OperationalError ),
stop =stop_after_attempt (5 ),
wait =wait_fixed (2 )
)
async def handle_support_message (message :Message ,state :FSMContext ):
    user_id =message .from_user .id 


    if user_id not in support_conversations :
        support_conversations [user_id ]={
        'type':'General',
        'messages':[],
        'timestamp':time .time ()
        }

    if message .text =="📤 Send to Support":

        user_data =await state .get_data ()
        support_type =user_data .get ('support_type','General')

        try :
            success =await send_support_request (user_id ,support_type )
            if success :
                await send_and_cleanup (
                message .chat .id ,
                "📰 Support will be with you shortly",
                reply_markup =ReplyKeyboardRemove (),
                parse_mode ="HTML"
                )

                support_conversations .pop (user_id ,None )
            else :
                await send_and_cleanup (
                message .chat .id ,
                "you didnt make any message",
                reply_markup =ReplyKeyboardRemove (),
                parse_mode ="HTML"
                )
        except Exception as e :
            logging .error (f"Error sending support request for user {user_id}: {e}")
            await send_and_cleanup (
            message .chat .id ,
            "error",
            reply_markup =ReplyKeyboardRemove (),
            parse_mode ="HTML"
            )

        await state .clear ()
        await show_typing (message .chat .id ,0.5 ,message .bot )
        return 

    elif message .text =="🗑️ Cancel":

        support_conversations .pop (user_id ,None )
        await state .clear ()
        await send_and_cleanup (
        message .chat .id ,
        "✅",
        reply_markup =ReplyKeyboardRemove (),
        parse_mode ="HTML"
        )
        await show_typing (message .chat .id ,0.5 ,message .bot )
        return 


    if message .text :
        support_conversations [user_id ]['messages'].append ({
        'type':'text',
        'content':message .text ,
        'timestamp':time .time ()
        })
        await send_and_cleanup (
        message .chat .id ,
        "anything else? if no hit\n📤 Send to Support",
        reply_markup =get_support_conversation_keyboard (),
        parse_mode ="HTML"
        )

    elif message .photo :

        largest_photo =message .photo [-1 ]
        caption =message .caption if message .caption else "No caption provided"
        support_conversations [user_id ]['messages'].append ({
        'type':'photo',
        'file_id':largest_photo .file_id ,
        'caption':caption ,
        'timestamp':time .time ()
        })
        await send_and_cleanup (
        message .chat .id ,
        "anything else? if no hit\n📤 Send to Support",
        reply_markup =get_support_conversation_keyboard (),
        parse_mode ="HTML"
        )

    elif message .document :

        caption =message .caption if message .caption else "No caption provided"
        support_conversations [user_id ]['messages'].append ({
        'type':'document',
        'file_id':message .document .file_id ,
        'filename':message .document .file_name ,
        'caption':caption ,
        'timestamp':time .time ()
        })
        await send_and_cleanup (
        message .chat .id ,
        "anything else? if no hit\n📤 Send to Support",
        reply_markup =get_support_conversation_keyboard (),
        parse_mode ="HTML"
        )

    await show_typing (message .chat .id ,0.5 ,message .bot )

async def send_support_request (user_id :int ,support_type :str )->bool :
    if user_id not in support_conversations or not support_conversations [user_id ]['messages']:
        return False 

    try :
        async with aiosqlite .connect (DB_PATH )as db :
            cursor =await db .execute (
            'SELECT username FROM users WHERE user_id = ?',(user_id ,)
            )
            user =await cursor .fetchone ()
            username =user [0 ]if user else f"User_{user_id}"

        header =f"👇@{username} {user_id}👇 REPLY HERE!!!!!!! IMPORTATN"
        messages =support_conversations [user_id ]['messages']


        await safe_send_message (SUPPORT_USER_ID ,header ,parse_mode ="HTML")


        for msg in messages :
            if msg ['type']=='text':
                await safe_send_message (SUPPORT_USER_ID ,msg ['content'],parse_mode ="HTML")
            elif msg ['type']=='photo':
                await bot .send_photo (
                SUPPORT_USER_ID ,
                msg ['file_id'],
                caption =msg ['caption'],
                parse_mode ="HTML"
                )
            elif msg ['type']=='document':
                await bot .send_document (
                SUPPORT_USER_ID ,
                msg ['file_id'],
                caption =msg ['caption'],
                parse_mode ="HTML"
                )

        return True 
    except Exception as e :
        logging .error (f"Error sending support request for user {user_id}: {e}")
        return False 

async def handle_admin_reply (message :Message ):
    try :

        replied_text =message .reply_to_message .text or message .reply_to_message .caption or ""
        user_id_match =re .search (r'👇@[^ ]+\s(\d+)👇',replied_text ,re .IGNORECASE )

        if not user_id_match :
            return 

        user_id =int (user_id_match .group (1 ))


        if message .text :
            await safe_send_message (user_id ,message .text ,parse_mode ="HTML")
        elif message .photo :
            await bot .send_photo (
            user_id ,
            message .photo [-1 ].file_id ,
            caption =message .caption or "Support",
            parse_mode ="HTML"
            )
        elif message .document :
            await bot .send_document (
            user_id ,
            message .document .file_id ,
            caption =message .caption or "Support",
            parse_mode ="HTML"
            )

        await safe_send_message (SUPPORT_USER_ID ,"✅")
    except Exception as e :

        error_msg =f"Error handling admin reply: {e}"
        logging .error (error_msg )
        await safe_send_message (SUPPORT_USER_ID ,f"❌ {error_msg}")


def get_support_conversation_keyboard ()->ReplyKeyboardMarkup :
    keyboard =ReplyKeyboardMarkup (
    keyboard =[
    [KeyboardButton (text ="📤 Send to Support")],
    [KeyboardButton (text ="🗑️ Cancel")]
    ],
    resize_keyboard =True 
    )
    return keyboard 
async def showbal_handler (message :Message ,command :CommandObject ):
    if not is_admin (message .from_user .id ):
        return 
    if not command .args :
        return 
    username =command .args .strip ().lstrip ("@")
    async with aiosqlite .connect (DB_PATH )as db :
        cursor =await db .execute ("SELECT user_id, balance FROM users WHERE LOWER(username) = LOWER(?)",(username ,))
        row =await cursor .fetchone ()
        await cursor .close ()
    if row :
        user_id ,balance =row 
        await message .reply (f"@{username}'s balance ${float(balance):,.2f}")
    else :
        await message .reply ("not foud")


async def setbal_handler (message :Message ,command :CommandObject ):
    if not is_admin (message .from_user .id ):
        return 
    if not command .args :
        return 
    parts =command .args .split ()
    if len (parts )<2 :
        return 
    identifier =parts [0 ].lstrip ("@")
    try :
        amount =float (parts [1 ])
    except ValueError :
        await message .reply ("need numbe")
        return 

    async with aiosqlite .connect (DB_PATH )as db :
        try :
            user_id =int (identifier )
            cursor =await db .execute ("SELECT user_id, username, balance FROM users WHERE user_id = ?",(user_id ,))
        except ValueError :
            cursor =await db .execute ("SELECT user_id, username, balance FROM users WHERE LOWER(username) = LOWER(?)",(identifier ,))

        row =await cursor .fetchone ()
        await cursor .close ()

        if not row :
            await message .reply (f"User with identifier @{identifier} or ID {identifier} not found.")
            return 

        user_id ,username ,old_balance =row 
        await db .execute ("UPDATE users SET balance = ? WHERE user_id = ?",(amount ,user_id ))
        log_date =now_est ().isoformat ()
        await db .execute ("INSERT INTO balance_logs (user_id, log_date, amount, note) VALUES (?, ?, ?, ?)",
        (user_id ,log_date ,amount ,"settedbal"))
        await db .commit ()

    username_display =f"@{username}"if username else f"{user_id}"
    await message .reply (f"now {username_display} has {amount:,.2f}")


async def balancelogs_handler (message :Message ,command :CommandObject ):

    if not is_admin (message .from_user .id ):
        return 

    if not command .args :
        await message .reply ("/balancelogs @usernam")
        return 

    arg =command .args .strip ().lstrip ("@").lower ()
    if not arg :
        await message .reply ("need user or 'house'")
        return 

    try :
        if arg =="house":
            target_id =HOUSE_USER_ID 
            target_username ="house"
        else :
            try :
                target_id =int (arg )
                async with aiosqlite .connect (DB_PATH ,timeout =30 )as db :
                    await db .execute ("PRAGMA journal_mode=WAL")
                    cursor =await db .execute ("SELECT user_id, username FROM users WHERE user_id = ?",(target_id ,))
                    row =await cursor .fetchone ()
                    await cursor .close ()
                if not row :
                    raise ValueError 
                target_id ,target_username =row 
            except ValueError :
                username =arg 
                async with aiosqlite .connect (DB_PATH ,timeout =30 )as db :
                    await db .execute ("PRAGMA journal_mode=WAL")
                    cursor =await db .execute ("SELECT user_id, username FROM users WHERE lower(username) = ?",(username ,))
                    row =await cursor .fetchone ()
                    await cursor .close ()
                if not row :
                    await message .reply (f"nothign found")
                    return 
                target_id ,target_username =row [0 ],row [1 ]or username 

        # Get total count of logs
        async with aiosqlite .connect (DB_PATH ,timeout =30 )as db :
            await db .execute ("PRAGMA journal_mode=WAL")
            cursor =await db .execute ("SELECT COUNT(*) FROM balance_logs WHERE user_id = ?",(target_id ,))
            total_logs = (await cursor .fetchone ())[0 ]
            await cursor .close ()
        
        if total_logs == 0 :
            await message .reply ("nun")
            return 
        
        # Show first page with pagination
        await show_logs_page (message ,target_id ,target_username ,0 ,total_logs )

    except aiosqlite .Error as e :
        logging .error (f"{e}")
    except Exception as e :
        logging .error (f"{e}")

async def show_logs_page (message :Message ,target_id :int ,target_username :str ,page :int ,total_logs :int ):
    """Show a page of logs with pagination buttons"""
    LOGS_PER_PAGE = 10
    total_pages = (total_logs + LOGS_PER_PAGE - 1 ) // LOGS_PER_PAGE
    offset = page * LOGS_PER_PAGE
    
    try :
        async with aiosqlite .connect (DB_PATH ,timeout =30 )as db :
            await db .execute ("PRAGMA journal_mode=WAL")
            cursor =await db .execute (
            "SELECT log_date, amount, note FROM balance_logs WHERE user_id = ? ORDER BY id DESC LIMIT ? OFFSET ?",
            (target_id ,LOGS_PER_PAGE ,offset )
            )
            logs =await cursor .fetchall ()
            await cursor .close ()
        
        if not logs :
            await message .reply ("nun")
            return 
        
        log_text =f"@{target_username} (Page {page + 1}/{total_pages})\n\n"
        for log in logs :
            log_date ,amount ,note =log 
            dt =datetime .fromisoformat (log_date ).astimezone (eastern ).strftime ("%H:%M")
            log_text +=f"{dt} {note} <b>${amount:.2f}</b>\n"
        
        # Create pagination buttons
        keyboard = []
        if total_pages > 1 :
            row = []
            if page > 0 :
                row .append (InlineKeyboardButton (text ="⬅️ Previous",callback_data =f"log_prev:{target_id}:{page - 1 }"))
            if page < total_pages - 1 :
                row .append (InlineKeyboardButton (text ="Next ➡️",callback_data =f"log_next:{target_id}:{page + 1 }"))
            if row :
                keyboard .append (row )
        
        reply_markup = InlineKeyboardMarkup (inline_keyboard =keyboard )if keyboard else None
        
        try :
            if len (log_text )>4096 :
                parts =[log_text [i :i +4000 ]for i in range (0 ,len (log_text ),4000 )]
                for i ,part in enumerate (parts ):
                    if i == 0 and reply_markup :
                        await safe_send_message (message .from_user .id ,part ,reply_markup =reply_markup )
                    else :
                        await safe_send_message (message .from_user .id ,part )
            else :
                await safe_send_message (message .from_user .id ,log_text ,reply_markup =reply_markup )
        except TelegramBadRequest as e :
            logging .error (f"eroro")
            
    except Exception as e :
        logging .error (f"Error in show_logs_page: {e}")

async def show_logs_page_edit (callback :CallbackQuery ,target_id :int ,target_username :str ,page :int ,total_logs :int ):
    """Edit the current message to show a page of logs with pagination buttons"""
    LOGS_PER_PAGE = 10
    total_pages = (total_logs + LOGS_PER_PAGE - 1 ) // LOGS_PER_PAGE
    offset = page * LOGS_PER_PAGE
    
    try :
        async with aiosqlite .connect (DB_PATH ,timeout =30 )as db :
            await db .execute ("PRAGMA journal_mode=WAL")
            cursor =await db .execute (
            "SELECT log_date, amount, note FROM balance_logs WHERE user_id = ? ORDER BY id DESC LIMIT ? OFFSET ?",
            (target_id ,LOGS_PER_PAGE ,offset )
            )
            logs =await cursor .fetchall ()
            await cursor .close ()
        
        if not logs :
            await callback .message .edit_text ("nun")
            return 
        
        log_text =f"@{target_username} (Page {page + 1}/{total_pages})\n\n"
        for log in logs :
            log_date ,amount ,note =log 
            dt =datetime .fromisoformat (log_date ).astimezone (eastern ).strftime ("%H:%M")
            log_text +=f"{dt} {note} <b>${amount:.2f}</b>\n"
        
        # Create pagination buttons
        keyboard = []
        if total_pages > 1 :
            row = []
            if page > 0 :
                row .append (InlineKeyboardButton (text ="⬅️ Previous",callback_data =f"log_prev:{target_id}:{page - 1 }"))
            if page < total_pages - 1 :
                row .append (InlineKeyboardButton (text ="Next ➡️",callback_data =f"log_next:{target_id}:{page + 1 }"))
            if row :
                keyboard .append (row )
        
        reply_markup = InlineKeyboardMarkup (inline_keyboard =keyboard )if keyboard else None
        
        try :
            if len (log_text )>4096 :
                # Split long messages
                parts =[log_text [i :i +4000 ]for i in range (0 ,len (log_text ),4000 )]
                # Edit with first part and buttons
                await callback .message .edit_text (parts [0 ],reply_markup =reply_markup )
                # Send remaining parts as new messages
                for part in parts [1 :]:
                    await safe_send_message (callback .from_user .id ,part )
            else :
                await callback .message .edit_text (log_text ,reply_markup =reply_markup )
        except TelegramBadRequest as e :
            logging .error (f"Error editing message: {e}")
            # Fallback: send new message
            await safe_send_message (callback .from_user .id ,log_text ,reply_markup =reply_markup )
            
    except Exception as e :
        logging .error (f"Error in show_logs_page_edit: {e}")

async def log_pagination_callback (callback :CallbackQuery ):
    """Handle log pagination callbacks"""
    if not is_admin (callback .from_user .id ):
        await callback .answer ("You can't use this",show_alert =True )
        return 
    
    try :
        parts = callback .data .split (":")
        action = parts [0 ].split ("_")[1 ]  # "prev" or "next"
        target_id = int (parts [1 ])
        page = int (parts [2 ])
        
        # Get total count of logs
        async with aiosqlite .connect (DB_PATH ,timeout =30 )as db :
            await db .execute ("PRAGMA journal_mode=WAL")
            cursor =await db .execute ("SELECT COUNT(*) FROM balance_logs WHERE user_id = ?",(target_id ,))
            total_logs = (await cursor .fetchone ())[0 ]
            await cursor .close ()
        
        # Get target username
        if target_id == HOUSE_USER_ID :
            target_username = "house"
        else :
            async with aiosqlite .connect (DB_PATH ,timeout =30 )as db :
                await db .execute ("PRAGMA journal_mode=WAL")
                cursor =await db .execute ("SELECT username FROM users WHERE user_id = ?",(target_id ,))
                row =await cursor .fetchone ()
                await cursor .close ()
            target_username = row [0 ]if row else "unknown"
        
        # Show logs page by editing the current message
        await show_logs_page_edit (callback ,target_id ,target_username ,page ,total_logs )
        await callback .answer ()
        
    except Exception as e :
        logging .error (f"Error in log_pagination_callback: {e}")
        await callback .answer ("Error loading page",show_alert =True )

async def add_handler (message :Message ,command :CommandObject ):
    if not is_admin (message .from_user .id ):
        return 
    if not command .args :
        return 
    parts =command .args .split ()
    if len (parts )<2 :
        return 
    try :
        amount =float (parts [0 ])
    except ValueError :
        await message .reply ("need vlaue")
        return 
    username =parts [1 ].lstrip ("@")
    if username .lower ()=="me":
        target_id =message .from_user .id 
        target_username =message .from_user .username or message .from_user .full_name 
    else :
        async with aiosqlite .connect (DB_PATH )as db :
            cursor =await db .execute ("SELECT user_id, username FROM users WHERE LOWER(username) = LOWER(?)",(username ,))
            row =await cursor .fetchone ()
            await cursor .close ()
            if not row :
                await message .reply ("nothgn found")
                return 
            target_id ,target_username =row 
    user =await get_user (target_id )
    new_balance =user ["balance"]+amount 
    await update_user (target_id ,balance =new_balance )

    log_date =now_est ().isoformat ()
    async with aiosqlite .connect (DB_PATH )as db :
        await db .execute ("INSERT INTO balance_logs (user_id, log_date, amount, note) VALUES (?, ?, ?, ?)",
        (target_id ,log_date ,amount ,"aded"))
        await db .commit ()
    await message .reply (f"new bal for @{target_username} is ${new_balance:,.2f}")

class BotActiveMiddleware (BaseMiddleware ):
    async def __call__ (self ,handler ,event :Update ,data ):
        user =None 
        is_command =False 
        is_callback =False 


        if event .message :
            user =event .message .from_user 
            if event .message .text and event .message .text .startswith ('/'):
                is_command =True 
        elif event .callback_query :
            user =event .callback_query .from_user 
            is_callback =True 


        if not BOT_ACTIVE :
            if user and not is_admin (user .id ):

                if is_command or is_callback :
                    if event .message :
                        await event .message .answer ("❌ maintenance mode")
                    elif event .callback_query :
                        await event .callback_query .answer ("Bot unavailable",show_alert =True )
                    return 
            elif not user :

                return 


        if user :
            db_user =await get_user (user .id )
            if not db_user :

                db_user =await get_or_create_user (user .id ,user .username ,user .full_name )


            if db_user ["blocked"]==1 and not is_admin (user .id ):
                return 


            if db_user ["demo"]==1 and not is_admin (user .id ):

                if is_command and event .message :
                    txt_lower =event .message .text .lower ()
                    restricted_commands =[
                    "/withdraw","/cashout","/cash","/wd",
                    "/deposit","/depo","/tip"
                    ]
                    if any (txt_lower .startswith (cmd )for cmd in restricted_commands ):
                        return 


                if event .message and not is_command :
                    current_state =await data ["state"].get_state ()
                    if current_state in [WithdrawStates .WAITING_AMOUNT .state ,WithdrawStates .WAITING_ADDRESS .state ]:
                        return 


                if is_callback and event .callback_query :
                    callback_data =event .callback_query .data .lower ()
                    restricted_callbacks =[
                    "balance_deposit",
                    "deposit_coin:",
                    "balance_withdraw",
                    "tip:"
                    ]
                    if any (callback_data .startswith (cb )for cb in restricted_callbacks ):
                        return 


        return await handler (event ,data )
async def demo_user (message :Message ,command :CommandObject ):

    if not is_admin (message .from_user .id ):
        return 


    if not command .args :
        await message .reply ("/demo @username or /demo user_id")
        return 


    identifier =command .args .strip ().lstrip ("@")

    try :
        async with aiosqlite .connect (DB_PATH )as db :

            try :
                user_id =int (identifier )
                cursor =await db .execute ("SELECT user_id, username, demo FROM users WHERE user_id = ?",(user_id ,))
            except ValueError :
                cursor =await db .execute ("SELECT user_id, username, demo FROM users WHERE username = ?",(identifier ,))

            row =await cursor .fetchone ()
            await cursor .close ()

            if not row :
                await message .reply (f"User not found")
                return 

            target_id ,username ,current_demo =row 


            new_demo =1 if current_demo ==0 else 0 


            await db .execute ("UPDATE users SET demo = ? WHERE user_id = ?",(new_demo ,target_id ))


            log_date =now_est ().isoformat ()
            note ="set to demo"if new_demo ==1 else "removed from demo"
            await db .execute (
            "INSERT INTO balance_logs (user_id, log_date, amount, note) VALUES (?, ?, ?, ?)",
            (target_id ,log_date ,0.0 ,note )
            )

            await db .commit ()

            status ="put in demo mode"if new_demo ==1 else "removed from demo mode"
            username_display =f"@{username}"if username else f"{target_id}"
            await message .reply (f"✅ {username_display} has been {status}.")

    except aiosqlite .Error as e :
        logging .error (f"Database error in demo_user: {e}")
        await message .reply ("Database error. Please Try again later")
    except Exception as e :
        logging .error (f"Unexpected error in demo_user: {e}")
        await message .reply ("An error occurred. Please Try again later")

async def botstart_handler (message :Message ):
    global BOT_ACTIVE 
    if not is_admin (message .from_user .id ):
        return 
    BOT_ACTIVE =True 
    await message .reply ("✅ Bot has been started. Resuming message processing.")

async def botstop_handler (message :Message ):
    global BOT_ACTIVE 
    if not is_admin (message .from_user .id ):
        return 
    BOT_ACTIVE =False 
    await message .reply ("🛑 Bot has been stopped. No new messages will be processed.")
async def cleanup_button_cooldowns ():
    """Clean up expired button cooldown entries"""
    while True :
        try :
            await asyncio.sleep (3600 )
            async with aiosqlite .connect (DB_PATH )as db :
                await db .execute (
                "DELETE FROM button_cooldowns WHERE last_click < ?",
                (time .time ()-86400 ,)
                )
                await db .commit ()
                logging .info ("Cleaned up expired button cooldowns")
        except Exception as e :
            logging .error (f"Error cleaning button cooldowns: {e}")
async def cleanup_bet_cache ():
    while True :
        try :
            await asyncio.sleep (3600 )
            current_time =time .time ()
            expired_keys =[
            bet_id for bet_id ,details in bet_details_cache .items ()
            if current_time -details .get ("timestamp",0 )>86400 
            ]
            for key in expired_keys :
                bet_details_cache .pop (key ,None )
            if expired_keys :
                logging .info (f"Cleaned up {len(expired_keys)} old bet cache entries")
        except Exception as e :
            logging .error (f"Error in cache cleanup: {e}")

async def show_typing (chat_id :int ,delay :float ,bot :Bot )->None :
    await bot .send_chat_action (chat_id =chat_id ,action ="typing")
    await asyncio.sleep (delay )

async def support_command (message :Message ,state :FSMContext ):
    if message.chat.type != 'private':
        await message.reply(
            "dm bot"
        )
        return
    user_id =message .from_user .id 
    support_conversations [user_id ]={
    'type':'General',
    'messages':[],
    'timestamp':time .time ()
    }
    await state .set_state (UserState .waiting_for_support_message )
    await message .answer (
    "❗️Please send your 💬 message or 🖼 image to support",
    parse_mode ="HTML",
    reply_markup =get_support_conversation_keyboard ()
    )


async def block_user (message :Message ,command :CommandObject ):

    if not is_admin (message .from_user .id ):
        return 


    if not command .args :
        await message .reply ("/block @username")
        return 


    username =command .args .strip ().lstrip ("@")

    async with aiosqlite .connect (DB_PATH )as db :
        cursor =await db .execute ("SELECT user_id FROM users WHERE username = ?",(username ,))
        row =await cursor .fetchone ()
        await cursor .close ()

    if not row :
        await message .reply (f"User @{username} not found in the database.")
        return 

    target_id =row [0 ]

    await update_user (target_id ,blocked =1 )
    await message .reply (f"LOL BLOCKED")

async def send_and_cleanup (chat_id :int ,text :str ,reply_markup =None ,cleanup_previous =True ,parse_mode =None ):
    """Send message and cleanup previous ones"""

    sent_message =await safe_send_message (chat_id ,text ,reply_markup =reply_markup ,parse_mode =parse_mode )


    return sent_message 

async def unblock_user (message :Message ,command :CommandObject ):

    if not is_admin (message .from_user .id ):
        return 

    if not command .args :
        await message .reply ("/unblock @username")
        return 

    username =command .args .strip ().lstrip ("@")

    async with aiosqlite .connect (DB_PATH )as db :
        cursor =await db .execute ("SELECT user_id FROM users WHERE username = ?",(username ,))
        row =await cursor .fetchone ()
        await cursor .close ()

    if not row :
        await message .reply (f"User @{username} not found.")
        return 

    target_id =row [0 ]

    await update_user (target_id ,blocked =0 )
    await message .reply (f"✅ Unblocked @{username}.")

async def cancel_support_handler (message :Message ,state :FSMContext ):

    current_state =await state .get_state ()

    if current_state ==UserState .support_conversation .state :

        await state .clear ()


        remove_keyboard =ReplyKeyboardRemove ()
        await message .answer (
        "k",
        reply_markup =remove_keyboard 
        )


        try :
            await message .delete ()
        except Exception :
            pass 
    else :

        remove_keyboard =ReplyKeyboardRemove ()
        await message .answer (
        "k",
        reply_markup =remove_keyboard 
        )

async def balance_deposit_callback (callback :CallbackQuery ):
    try :
        await deposit_command (callback .message )
        await callback .answer ()
    except Exception as e :
        await callback .answer ("use in private chat",show_alert =True )

@leaderboard_cooldown 
async def leaderboard_handler_callback (callback :CallbackQuery ):
    try :
        await leaderboard_handler (callback .message )
        await callback .answer ()
    except Exception as e :
        await callback .answer ("error",show_alert =True )
@house_stats_cooldown 
async def housebal_handler_callback (callback :CallbackQuery ):
    try :
        await housebal_handler (callback .message )
        await callback .answer ()
    except Exception as e :
        await callback .answer ("error",show_alert =True )

async def balance_withdraw_callback (callback :CallbackQuery ,state :FSMContext ):
    try :
        await withdraw_command (callback .message ,state )
        await callback .answer ()
    except Exception as e :
        await callback .answer ("use in private chat!",show_alert =True )

async def reset_ref_handler (message :Message ,command :CommandObject ):
    if not is_admin (message .from_user .id ):
        return 

    if not command .args :
        await message .reply ("do /resetref @username or /resetref userid")
        return 

    identifier =command .args .strip ().lstrip ("@")
    start_time =time .time ()

    try :
        async with aiosqlite .connect (DB_PATH ,timeout =30 )as db :
            await db .execute ("PRAGMA journal_mode=WAL")
            await db .execute ("PRAGMA busy_timeout=10000")
            await db .execute ("BEGIN TRANSACTION")

            try :
                user_id =int (identifier )
                cursor =await db .execute ("SELECT user_id, username FROM users WHERE user_id = ?",(user_id ,))
            except ValueError :
                cursor =await db .execute ("SELECT user_id, username FROM users WHERE username = ?",(identifier ,))

            row =await cursor .fetchone ()
            await cursor .close ()

            if not row :
                await db .execute ("ROLLBACK")
                return 

            target_id ,username =row 


            await db .execute (
            "UPDATE users SET referred_by = NULL, weekly_bonus_claimed = 1 WHERE user_id = ?",
            (target_id ,)
            )


            log_date =now_est ().isoformat ()
            await db .execute (
            "INSERT INTO balance_logs (user_id, log_date, amount, note) VALUES (?, ?, ?, ?)",
            (target_id ,log_date ,0.0 ,"ref reset")
            )

            await db .commit ()

        username_display =f"@{username}"if username else f"{target_id}"
        await message .reply (f"done for {username_display}")

    except aiosqlite .OperationalError as e :
        logging .error (f"Database error in reset_ref_handler: {e}, duration: {time.time() - start_time:.2f}s")
        await message .reply ("db overloaded")
    except Exception as e :
        logging .error (f"Unexpected error in reset_ref_handler: {e}, duration: {time.time() - start_time:.2f}s")
        await message .reply ("db overloaded")

async def used_button_handler (callback :CallbackQuery ):
    await callback .answer ("no",show_alert =False )
def main ():
    logging .basicConfig (
    level =logging .INFO ,
    format ='%(asctime)s - %(levelname)s - %(message)s',
    filename ='bot_errors.log',
    filemode ='a'
    )
    console =logging .StreamHandler ()
    console .setLevel (logging .INFO )
    formatter =logging .Formatter ('%(asctime)s - %(levelname)s - %(message)s')
    console .setFormatter (formatter )
    logging .getLogger ('').addHandler (console )


    global bot ,dp ,bot_instance
    bot_instance =Bot (token =BOT_TOKEN ,default =DefaultBotProperties (parse_mode ="HTML"))
    bot =bot_instance 
    storage =MemoryStorage ()
    dp =Dispatcher (storage =storage )
    dp.update .middleware (BotActiveMiddleware ())


    dp.message .register (start_handler ,Command ("start","strat","menu","help","game","games","play"))
    dp.message .register (delete_failed_command ,Command ("deletefailed"))
    dp.message .register (referral_command ,Command ("referral","ref","refer","rakeback","dailybonus"))
    dp.message .register (balance_handler ,Command ("balance","bal","Bal","Balance","BAL","bap","bam","bak","bao"))
    dp.message .register (stats_handler ,Command ("stats","stat","statistic","statistics","st"))
    dp.message .register (leaderboard_handler ,Command ("leaderboard","l","lb"))
    dp.message .register (weekly_bonus_handler ,Command ("weekly","weeklybonus","wb","bonus"))
    dp.message .register (history_handler ,Command ("history","matches","match","plays"))
    dp.message .register (housebal_handler ,Command ("housebal","housebalance","hb","house","housestat","housestats","hs"))
    dp.message .register (tip_handler ,Command ("tip"))
    dp.callback_query .register (dice_roulette_callback_handler ,F.data .startswith ("dr_"))
    dp.message .register (deposit_command ,Command ("deposit","depo","topup","dep","de"))
    dp.message .register (withdraw_command ,Command ("withdraw","cashout","cash","wd"))
    dp.message .register (support_command ,Command ("support"))
    dp.message .register (roulette_command_handler ,Command ("predict","dr","diceroll","diceroulette"))
    dp.message .register (reset_ref_handler ,Command ("resetref"))
    dp.message .register (handle_support_message ,UserState .waiting_for_support_message )
    dp.message .register (withdraw_amount_handler ,WithdrawStates .WAITING_AMOUNT )
    dp.message .register (withdraw_address_handler ,WithdrawStates .WAITING_ADDRESS )
    dp.message .register (cancel_command_handler ,Command ("cancel"))
    dp.message .register (reset_weekly_leaderboard ,Command ("resetweekly"))


    dp.message .register (set_min_bet ,Command ("min"))
    dp.message .register (set_max_bet ,Command ("max"))
    dp.callback_query .register (used_button_handler ,F.data .startswith ("used_button:"))
    dp.message .register (dice_command_handler ,Command ("dice","die","dices","d","Dice"))
    dp.message .register (bowl_command_handler ,Command ("bowl","bowling","b","Bowl","Bowling"))
    dp.message .register (darts_command_handler ,Command ("darts","dart","targ","t","Dart","Darts"))
    dp.message .register (soccer_command_handler ,Command ("football","soccer","ball","ba","Ball"))
    dp.message .register (basketball_command_handler ,Command ("bask","basketball"))
    dp.message .register (showbal_handler ,Command ("showbal"))
    dp.message .register (setbal_handler ,Command ("setbal"))
    dp.message .register (add_handler ,Command ("add"))
    dp.callback_query .register (levels_page_callback ,F.data .startswith ("levels_page:"))
    dp.message .register (balancelogs_handler ,Command ("balancelogs","log"))
    dp.message .register (botstop_handler ,Command ("botstop"))
    dp.message .register (botstart_handler ,Command ("botstart"))
    dp.message .register (cancel_support_handler ,F.text =="🗑️ Cancel")
    dp.message .register (block_user ,Command ("block"))
    dp.message .register (unblock_user ,Command ("unblock"))
    dp.message .register (check_state ,Command ("checkstate"))
    dp.message .register (demo_user ,Command ("demo"))
    dp.message .register (levels_command ,Command ("levels","rank","ranks","level","Level"))



    dp.message .register (handle_admin_reply ,F.from_user .id ==SUPPORT_USER_ID ,F.reply_to_message )



    dp.message .register (view_all_balances ,Command ("allbal"))
    dp.callback_query .register (check_deposit_callback ,F.data .startswith ("check_deposit:"))
    dp.callback_query .register (balance_deposit_callback ,F.data =="balance_deposit")
    dp.callback_query .register (leaderboard_handler_callback ,F.data =="leaderboard_handler")
    dp.callback_query .register (housebal_handler_callback ,F.data =="housebal_handler")
    dp.callback_query .register (menu_callback_handler ,F.data .in_ (["show_games_menu","show_more_content_menu","back_to_main"]))
    dp.callback_query .register (balance_withdraw_callback ,F.data =="balance_withdraw")
    dp.callback_query .register (deposit_coin_callback ,F.data .startswith ("deposit_coin:"))
    dp.callback_query .register (history_handler ,F.data .startswith ("history:"))
    dp.callback_query .register (game_mode_callback ,F.data .startswith ("mode:"))
    dp.callback_query .register (claim_weekly_callback ,F.data .startswith ("claim_weekly:"))
    dp.message .register (coinflip_command_handler ,Command ("c","coinflip","toss","coin","cf","flip","heads","tails","head","tail"))
    dp.callback_query .register (verify_coinflip_callback ,F.data .startswith ("verify_coinflip:"))
    #dp.callback_query .register (play_bot_callback ,F.data .startswith ("coinflip_play_bot:"))
    #dp.callback_query .register (coin_choice_callback ,F.data .startswith ("coinflip_coin_choice:"))
    #dp.callback_query .register (cancel_game_callback ,F.data .startswith ("coinflip_cancel_game:"))
    #dp.callback_query .register (handle_fairness_verification ,F.data .startswith ("verify_"))
    #dp.callback_query .register (hide_fairness_details ,F.data .startswith ("hide_"))

    dp.callback_query .register (tip_confirm_callback ,F.data .startswith ("tip_confirm:"))
    dp.callback_query .register (tip_cancel_callback ,F.data .startswith ("tip_cancel:"))
    dp.callback_query .register (leaderboard_callback ,F.data .startswith ("leaderboard:"))
    dp.callback_query .register (approve_withdrawal_callback ,F.data .startswith ("approve_withdrawal:"))
    dp.callback_query .register (reject_withdrawal_callback ,F.data .startswith ("reject_withdrawal:"))
    dp.callback_query .register (log_pagination_callback ,F.data .startswith ("log_prev:")|F.data .startswith ("log_next:"))
    dp.callback_query .register (generic_game_callback_handler ,
    F.data .startswith ("choose_mode_")|
    F.data .startswith ("cancel_game:")|
    F.data .startswith ("play_bot:")|
    F.data .startswith ("accept_game:"))
    dp.callback_query .register (bot_again_callback_handler ,F.data .startswith ("bot_again:"))

    dp.errors .register (errors_handler )

    dp.message .register (dice_handler ,F.dice )

    # Start the bot after all handlers are registered
    asyncio.run(run_bot())

async def run_bot ():
    logging.info("Starting bot initialization...")
    await init_db ()
    logging.info("Database initialized")
    await verify_database_schema ()
    logging.info("Database schema verified")
    logging.info("Creating check_deposits task...")
    asyncio.create_task (check_deposits (bot_instance ))
    logging.info("check_deposits task created successfully")
    asyncio.create_task (cleanup_bet_cache ())
    asyncio.create_task (cleanup_tip_cache ())
    asyncio.create_task (cleanup_expired_coinflip_games ())
    asyncio.create_task (cleanup_expired_emoji_games ())
    asyncio.create_task (cleanup_support_conversations ())
    asyncio.create_task (cleanup_tip_cooldowns ())
    asyncio.create_task (cleanup_button_cooldowns ())
    await dp.start_polling (bot_instance )

if __name__ =="__main__":
    main()
